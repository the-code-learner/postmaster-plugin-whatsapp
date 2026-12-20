# WhatsApp extraction from legacy v9.9 RC

**Source:** [core PR #48](https://github.com/the-code-learner/mail-task-mcp-server/pull/48), branch `feat/v9.9.0-r4`. Track standalone development in [plugin issue #3](https://github.com/the-code-learner/postmaster-plugin-whatsapp/issues/3); historical Core issue #132 is closed as relocated. This repo contains archived source and a draft manifest only.

## Historical implementation
The v9.9 RC's WhatsApp protocol modules include transport/Noise handshake, certificate verification, pairing, Signal/session ratchets, groups, media, receipts and encrypted authentication state. The original runtime directly registers eight WhatsApp MCP tools and uses default paths under `/data`. The original WebGUI module produces local QR SVG.

Original PR #48 also contains **provider-neutral** changes to calendar, email-search, tracking and runtime composition. Those do NOT belong in this WhatsApp plugin and must be reviewed independently against the latest core. Do not copy the whole PR into the plugin and do not merge it into core.

## Required extraction work (not yet done)
1. Replace `postmaster.whatsapp_v990` imports and remove direct dependence on `postmaster.runtime` and `core.mcp.add_tool`. Implement namespaced Tool API registration using the actual v10 Plugin Runner.
2. Relocate auth/event SQLite + key to plugin-owned private storage and use the core's authenticated secret broker. Prevent other plugins from reading these files.
3. Replace direct Stored File/remote file access with core-brokered selected `file_id` handles, per-operation permission checks and quotas.
4. Implement host-enforced network allowlist, private/LAN/localhost denial, redirect and media SSRF restrictions ([plugin security issue #2](https://github.com/the-code-learner/postmaster-plugin-whatsapp/issues/2)); basic HTTP permission metadata is not sufficient for the WebSocket protocol itself.
5. Sandboxed WebGUI: namespaced sidebar entry and authenticated page/QR flow with appropriate CSP, no external QR services, no main WebGUI cookie/DOM access.
6. Implement explicit approval for pairing, sending, file exports, scheduled actions and any new Postmaster internal permission.
7. Port historical unit tests and controlled-account acceptance CI into the plugin's independent pipeline; do not generate or log credential/QR content in CI.
8. Build and verify signed versioned ZIP only after the actual v10 manifest/install spec and runner exist. No release without complete controlled interoperability gate.

## Known release blockers
Controlled-account send/receive, group SenderKey and media interop, receipt-policy observation, real artifact sandboxing and update permission reapproval. Original v9.9 implementation claim does **not** close these.
