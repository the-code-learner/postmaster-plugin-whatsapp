"""WhatsApp v10 pre-extraction media metadata and opaque Core broker intent.

No network, files, credentials, tenant/User identity, tool calls, or imports
of v9 Postmaster internals. The old v9.9 crypto/protocol snapshot is kept
untouched under legacy_v990/ with an independently checked Git blob manifest.

All untrusted media metadata is strictly bounded. The output sent toward a
future WIT/Core broker MUST NOT contain the URL, provider CDN token, message,
sender, original media key, SHA of plaintext, or Core authority token.

IMPORTANT: This is only an untrusted request fingerprint. It NEVER grants
network/file permissions. A provider-neutral Core broker must authenticate
the caller, independently validate the host-issued capability and enforce
signed scoped egress. Provider-specific message and media source validation
belongs only to the independently installed WhatsApp plugin.
"""
from __future__ import annotations

from dataclasses import dataclass,field
import hashlib
import hmac
import ipaddress
import json
import re
from typing import Final
from urllib.parse import urlsplit

_ABI: Final = "postmaster.whatsapp.media.source-handle.v1"
_PLUGIN: Final = "postmaster.whatsapp"
_CDN_SUFFIXES: Final = (".whatsapp.net",".fbcdn.net")
_HOST_LABEL = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\Z")
_SOURCE_HANDLE = re.compile(r"wme_[0-9a-f]{32}\Z")
_SHA = re.compile(r"[0-9a-f]{64}\Z")
_MAX_URL: Final = 8192
_MAX_MEDIA: Final = 64*1024*1024 - 1024
_TYPES: Final = frozenset(("image","video","audio","document","sticker"))
_REF_KEYS: Final = frozenset(("abi","source_handle","descriptor_sha256"))


class MediaIntentDenied(ValueError):
    """Fixed redacted deny: do not expose bearer URL or key in error text."""


def _deny() -> None:
    raise MediaIntentDenied("untrusted WhatsApp media source cannot be requested")


def _safe_host(host:object)->str:
    if (
        type(host) is not str
        or not 1<=len(host)<=253
        or not host.isascii()
        or host.lower()!=host
        or not any(host.endswith(zone) for zone in _CDN_SUFFIXES)
        or any(_HOST_LABEL.fullmatch(label) is None
               for label in host.split("."))
    ):
        _deny()
    try:
        ipaddress.ip_address(host)
    except ValueError:
        pass
    else:
        _deny()
    return host


def _safe_url(url:object)->str:
    if (
        type(url) is not str
        or not 1<=len(url)<=_MAX_URL
        or not url.startswith("https://")
        or "\\" in url
        or any(ord(char)<=32 or ord(char)==127 for char in url)
    ):
        _deny()
    try:
        parsed=urlsplit(url)
        if (
            parsed.scheme!="https"
            or parsed.fragment
            or parsed.port is not None
            or parsed.username is not None
            or parsed.password is not None
            or not parsed.hostname
            or parsed.netloc!=parsed.hostname
            or not parsed.path.startswith("/")
            or parsed.path.startswith("//")
            or any(bit in (".","..") for bit in parsed.path.split("/"))
        ):
            _deny()
        _safe_host(parsed.hostname)
    except ValueError:
        _deny()
    return url


def _safe_original_hash(value:object)->bytes:
    if type(value) is not bytes or len(value)!=32:
        _deny()
    return value


@dataclass(frozen=True,repr=False)
class OriginalMediaBrokerIntent:
    """Opaque WIT boundary request, NEVER trusted network authorization."""

    abi:str
    source_handle:str
    descriptor_sha256:str

    def __post_init__(self)->None:
        if (
            type(self.abi) is not str or self.abi!=_ABI
            or type(self.source_handle) is not str
            or _SOURCE_HANDLE.fullmatch(self.source_handle) is None
            or type(self.descriptor_sha256) is not str
            or _SHA.fullmatch(self.descriptor_sha256) is None
        ):
            _deny()

    def to_untrusted_wit_fields(self)->dict[str,str]:
        # Only short opaque identifiers leave the isolated plugin. The
        # Core checks generic host-issued capability authority; the plugin
        # alone owns provider-specific source/message verification.
        result={
            "abi":self.abi,
            "source_handle":self.source_handle,
            "descriptor_sha256":self.descriptor_sha256,
        }
        if set(result)!=_REF_KEYS:
            _deny()
        return result


@dataclass(frozen=True,repr=False)
class MediaProviderDescriptor:
    """Untrusted Meta media metadata; validated without network I/O."""

    media_type:str
    url:str=field(repr=False)
    encrypted_sha256:bytes=field(repr=False)
    plaintext_sha256:bytes=field(repr=False)
    plaintext_length:int
    media_key:bytes=field(repr=False)

    def __post_init__(self)->None:
        if (
            type(self.media_type) is not str
            or self.media_type not in _TYPES
            or type(self.plaintext_length) is not int
            or not 0<=self.plaintext_length<=_MAX_MEDIA
        ):
            _deny()
        _safe_url(self.url)
        _safe_original_hash(self.encrypted_sha256)
        _safe_original_hash(self.plaintext_sha256)
        _safe_original_hash(self.media_key)

    @property
    def descriptor_sha256(self)->str:
        # Metadata digest is stable, domain separated and canonical. This
        # fingerprint is NOT proof that the provider message is authentic.
        record={
            "media_type":self.media_type,
            "url":self.url,
            "encrypted_sha256":self.encrypted_sha256.hex(),
            "plaintext_sha256":self.plaintext_sha256.hex(),
            "plaintext_length":self.plaintext_length,
            "media_key_sha256":hashlib.sha256(self.media_key).hexdigest(),
        }
        blob=json.dumps(
            record,sort_keys=True,separators=(",",":"),ensure_ascii=True,
            allow_nan=False,
        ).encode("ascii")
        return hashlib.sha256(
            (_ABI+"\0"+_PLUGIN+"\0").encode("ascii")+blob,
        ).hexdigest()

    def request_by_opaque_source(self,source_handle:str)->OriginalMediaBrokerIntent:
        if type(source_handle) is not str:
            _deny()
        return OriginalMediaBrokerIntent(
            abi=_ABI,
            source_handle=source_handle,
            descriptor_sha256=self.descriptor_sha256,
        )

    @staticmethod
    def same_source(a:"MediaProviderDescriptor",b:"MediaProviderDescriptor")->bool:
        if not isinstance(a,MediaProviderDescriptor) or not isinstance(b,MediaProviderDescriptor):
            _deny()
        return hmac.compare_digest(a.descriptor_sha256,b.descriptor_sha256)


__all__=("MediaIntentDenied","MediaProviderDescriptor","OriginalMediaBrokerIntent")
