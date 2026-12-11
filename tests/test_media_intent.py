"""Independent plugin-side WhatsApp media intent tests; no provider/network.

The future Wasmtime/host broker must resolve an original, authenticated
source handle independently. These tests never connect to Meta or Postmaster.
"""
from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path
import threading
import unittest

from postmaster_plugin_whatsapp.media_intent import (
    MediaIntentDenied,MediaProviderDescriptor,OriginalMediaBrokerIntent,
)

SOURCE="wme_"+"a"*32
URL="https://mmg.whatsapp.net/v/test-media?token=private-unique-Meta-token"
HASH=b"E"*32
MEDIA_KEY=b"K"*32
PLAIN=b"P"*32
ROOT=Path(__file__).resolve().parents[1]


def desc(**overrides):
    data={
        "media_type":"image",
        "url":URL,
        "encrypted_sha256":HASH,
        "plaintext_sha256":PLAIN,
        "plaintext_length":123,
        "media_key":MEDIA_KEY,
    }
    data.update(overrides)
    return MediaProviderDescriptor(**data)


class IndependentMediaSourceIntentTests(unittest.TestCase):
    def test_exact_opaque_wit_request_has_no_url_auth_media_key_or_mail_data(self):
        descriptor=desc()
        fields=descriptor.request_by_opaque_source(SOURCE).to_untrusted_wit_fields()
        self.assertEqual(set(fields),{"abi","source_handle","descriptor_sha256"})
        self.assertEqual(fields["source_handle"],SOURCE)
        self.assertEqual(len(fields["descriptor_sha256"]),64)
        exposed=json.dumps(fields)
        for forbidden in (
            "mmg.whatsapp.net","private-unique-Meta-token","media_key",
            "plaintext_length","tenant_id","user_id","email","provider",
        ):
            self.assertNotIn(forbidden,exposed)

    def test_allowed_real_meta_cdn_hosts_but_no_network(self):
        for host in (
            "mmg.whatsapp.net","mmg-fra2-2.whatsapp.net",
            "media-cdg4-1.cdn.whatsapp.net","scontent.xx.fbcdn.net",
        ):
            with self.subTest(host=host):
                result=desc(url="https://"+host+"/media/path?opaque=signed")
                self.assertEqual(len(result.descriptor_sha256),64)

    def test_host_authority_and_https_ssrf_malice_rejected_before_broker(self):
        for url in (
            "http://mmg.whatsapp.net/path",
            "https://127.0.0.1/media",
            "https://[::1]/media",
            "https://169.254.169.254/latest/meta-data",
            "https://localhost/media",
            "https://10.1.2.3/private",
            "https://mmg.whatsapp.net.evil.example.com/media",
            "https://user:pass@mmg.whatsapp.net/media",
            "https://mmg.whatsapp.net:443/media",
            "https://mmg.whatsapp.net:8443/media",
            "https://mmg.whatsapp.net@127.0.0.1/file",
            "https://-bad.whatsapp.net/media",
            "https://mmg.whatsapp.net./media",
            "https://mmg.whatsapp.net//localhost",
            "https://mmg.whatsapp.net/../private",
            "https://mmg.whatsapp.net/path#fragment",
            "https://mmg.whatsapp.net\\@127.0.0.1/media",
            "https://mmg.whatsapp.net/\nprivate",
            "https://mmg.whatsapp.net/\x00secret",
        ):
            with self.subTest(url=url),self.assertRaises(MediaIntentDenied):
                desc(url=url)

    def test_non_ascii_or_percent_encoded_authority_never_accepted(self):
        for url in (
            "https://m\u043cg.whatsapp.net/file",
            "https://mmg.whatsapp%2enet/file",
            "https://xn--bad.invalid/file",
            "https://mmg.whatsapp.net:abc/file",
            "https://user@mmg.whatsapp.net/file",
        ):
            with self.subTest(url=url),self.assertRaises(MediaIntentDenied):
                desc(url=url)

    def test_invalid_key_or_digest_or_media_type_rejected(self):
        samples=(
            {"encrypted_sha256":b"E"*31},
            {"encrypted_sha256":"E"*64},
            {"plaintext_sha256":b"P"*33},
            {"media_key":b""},
            {"media_key":bytearray(b"K"*32)},
            {"media_type":"location"},
            {"media_type":"Image"},
            {"media_type":None},
        )
        for params in samples:
            with self.subTest(keys=tuple(params)),self.assertRaises(MediaIntentDenied):
                desc(**params)

    def test_plaintext_length_and_url_are_strictly_bounded(self):
        for length in (-1,True,64*1024*1024,10**18,0.5):
            with self.subTest(length=length),self.assertRaises(MediaIntentDenied):
                desc(plaintext_length=length)
        with self.assertRaises(MediaIntentDenied):
            desc(url="https://mmg.whatsapp.net/"+("A"*10000))
        self.assertEqual(desc(plaintext_length=0).plaintext_length,0)

    def test_source_handle_must_be_exact_opaque_original_grant_not_raw_url(self):
        descriptor=desc()
        for source in (
            "job_123","wme_abcd","wme_"+"g"*32,
            "WME_"+"a"*32,"wme_"+"a"*31,
            "https://mmg.whatsapp.net/file","/data/whatsapp.sqlite3",
            "",None,
        ):
            with self.subTest(handle=source),self.assertRaises(MediaIntentDenied):
                descriptor.request_by_opaque_source(source)

    def test_forged_broker_intent_schema_or_fingerprint_is_rejected(self):
        for abi,handle,digest in (
            ("v9.9",SOURCE,"e"*64),
            ("postmaster.whatsapp.media.source-handle.v1","wme_bad","e"*64),
            ("postmaster.whatsapp.media.source-handle.v1",SOURCE,"e"*63),
            ("postmaster.whatsapp.media.source-handle.v1",SOURCE,True),
        ):
            with self.subTest(abi=abi),self.assertRaises(MediaIntentDenied):
                OriginalMediaBrokerIntent(abi,handle,digest)

    def test_canonical_fingerprint_is_stable_and_bound_to_all_provider_fields(self):
        original=desc()
        self.assertEqual(original.descriptor_sha256,desc().descriptor_sha256)
        changes=(
            {"media_type":"video"},
            {"url":"https://mmg.whatsapp.net/v/other?token=secret"},
            {"encrypted_sha256":b"F"*32},
            {"plaintext_sha256":b"Q"*32},
            {"plaintext_length":124},
            {"media_key":b"L"*32},
        )
        for modification in changes:
            with self.subTest(field=tuple(modification)):
                candidate=desc(**modification)
                self.assertNotEqual(candidate.descriptor_sha256,
                                    original.descriptor_sha256)
                self.assertFalse(MediaProviderDescriptor.same_source(
                    original,candidate,
                ))
        self.assertTrue(MediaProviderDescriptor.same_source(original,desc()))

    def test_media_keys_or_provider_tokens_are_never_in_repr(self):
        descriptor=desc()
        intent=descriptor.request_by_opaque_source(SOURCE)
        for representation in (repr(descriptor),repr(intent),
                               repr(intent.to_untrusted_wit_fields())):
            self.assertNotIn("private-unique-Meta-token",representation)
            self.assertNotIn("KKKKKKKK",representation)
            self.assertNotIn("mmg.whatsapp.net",representation)

    def test_no_direct_network_filesystem_or_postmaster_core_imports(self):
        code=(ROOT/"src/postmaster_plugin_whatsapp/media_intent.py").read_text()
        tree=ast.parse(code)
        imports=set()
        for node in ast.walk(tree):
            if isinstance(node,ast.Import):
                imports.update(item.name.split(".")[0] for item in node.names)
            elif isinstance(node,ast.ImportFrom):
                imports.add((node.module or "").split(".")[0])
        for forbidden in (
            "httpx","requests","socket","ssl","subprocess","os",
            "postmaster","pathlib","sqlite3","websocket","websockets",
        ):
            self.assertNotIn(forbidden,imports)
        for forbidden in ("open(", "connect(", "send_email(", "read_bytes("):
            self.assertNotIn(forbidden,code)

    def test_legacy_archived_media_is_preserved_byte_for_byte(self):
        archive=ROOT/"legacy_v990/src/postmaster/whatsapp_v990/media.py"
        manifest=json.loads((ROOT/"legacy_v990/SOURCE_MANIFEST.json").read_text())
        entry=next(x for x in manifest["files"]
                   if x["path"]=="src/postmaster/whatsapp_v990/media.py")
        data=archive.read_bytes()
        object_bytes=b"blob "+str(len(data)).encode()+b"\0"+data
        self.assertEqual(hashlib.sha1(object_bytes).hexdigest(),
                         entry["git_blob_sha1"])
        self.assertEqual(len(data),entry["bytes"])

    def test_source_parser_is_deterministic_in_parallel_without_state_or_network(self):
        results=[]
        errors=[]
        def run():
            try:
                results.append(desc().descriptor_sha256)
            except Exception as e:
                errors.append(type(e).__name__)
        threads=[threading.Thread(target=run) for _ in range(12)]
        for t in threads:t.start()
        for t in threads:t.join()
        self.assertEqual(errors,[])
        self.assertEqual(len(results),12)
        self.assertEqual(len(set(results)),1)

    def test_descriptor_digest_is_not_a_signed_provider_authorization(self):
        # The digest is useful only as a binding in the trusted Core's
        # independent source repository. No field says 'authorized'.
        fields=desc().request_by_opaque_source(SOURCE).to_untrusted_wit_fields()
        self.assertFalse(set(fields)&{
            "authorized","grant","capability","tenant_id",
            "host_integrity_key","network_permission","smtp_ticket",
        })
        self.assertEqual(fields["abi"],
                         "postmaster.whatsapp.media.source-handle.v1")


if __name__=="__main__":
    unittest.main()
