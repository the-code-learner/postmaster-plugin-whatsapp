# WhatsApp v10: independent opaque media source-handle contract

**Status: source-only draft. Not installable or executable in the v10 Runner. No network, QR pairing, actual media download, real identity, production plugin release or Postmaster 9 integration.**

This repository contains the fully pinned legacy v9.9 RC reference in legacy_v990/, with an immutable Git-blob SHA-1 manifest. Do not edit that archive: it contains historical protocol source and is the byte-for-byte evidence needed for a controlled extraction. The new source in src/postmaster_plugin_whatsapp/media_intent.py is an independent, inert stdlib-only prototype.

## Trust boundary

Future WhatsApp media transport must not hand the Core a guest-chosen URL and ask Core to fetch it. Such a guest-selected URL becomes an SSRF vector even if the Core has a general network permission. The immutable MediaProviderDescriptor validates bounded Meta/WhatsApp CDN HTTPS host, no literal IP, credentials, explicit ports, fragments, controls, backslashes, traversal or noncanonical authority, plus exactly typed media length, encrypted/plaintext SHA-256, media key and media category.

The descriptor fingerprint uses a domain-separated deterministic SHA-256 over canonical metadata. It is **not a signature, authority or evidence of provider authenticity**. Its purpose is only to detect mismatches when the trusted Core independently retrieves a previously authenticated provider message.

The future Wasmtime/host Core WIT request produced by request_by_opaque_source contains **exactly** three fields: a fixed ABI identifier, a host-issued opaque original source handle with format wme_ plus 32 hexadecimal characters, and the descriptor fingerprint. It never contains URL, CDN bearer token, recipient, contact identity, media key, account secret, plugin-private path, tenant selection or network permission.

The Core is REQUIRED to independently authenticate the calling plugin/user/tenant session, resolve the host-issued handle, re-read the authenticated source descriptor from private Core-owned storage, compare the fingerprint, verify the host-approved destination policy and Core Permission Broker grant, and then invoke the development Core binary media broker (#388) through its own pinned-IP HTTPS process. The guest cannot mint a broker lease or bypass resource grants. A hash, handle or plugin manifest alone is never authorization.

## Tests and limitations

Fourteen offline Python 3.12 tests verify strict host URL parsing, invalid digest/key/size/type rejection, canonical fingerprint determinism and field binding, exact opaque ABI output and lack of sensitive fields, parallel stateless behavior, no network/host imports, and a byte-for-byte manifest check proving the legacy media source remains unchanged. Independent GitHub Actions uses only a source checkout and standard-library test runner.

**The actual v10 signed Wasmtime Component Model plugin entrypoint and Core host WIT registration are not implemented here.** Neither are QR, Noise, Signal sessions, key vault, group messaging, external WebSocket broker, selected Stored File upload or controlled-account interoperability. The provisional plugin.yaml still lacks finalized network capability declarations and is intentionally not an executable artifact. Do not list this source as an installable marketplace release.

Related core #118 (WhatsApp media SSRF), #132 (extraction), #136 (runtime sandbox), #385 (historical CDN source hardening) and #388 (Core host signed binary HTTPS broker).