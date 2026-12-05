# Security policy (development)

**No stable installable plugin has been released.** Please avoid posting secrets or proof-of-exploit details in public issues. Use private security reporting where GitHub security advisories are enabled, or contact the maintainer privately.

Major risks: media URL SSRF and redirects (core issue #118), WebSocket egress not yet brokered in v10, trust in account identifiers and QR flow, leakage of encrypted authentication material, sender-key and Signal session state, and accidental read receipts or unintended message sending.

The archived legacy v9.9 source is **not a secure execution sandbox**. Do not mount Postmaster `/data`, keys, SQLite files, Docker socket or other plugin directories into it. No arbitrary community ZIPs may run until core security gate #136 is complete.

Avoid personal WhatsApp accounts for acceptance testing; use dedicated controlled test identities. Report unexpected sends, receipts, token disclosure or file exposure immediately.
