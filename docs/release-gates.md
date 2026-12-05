# WhatsApp plugin release gates

1. **Offline tests:** syntax/import isolation; protocol binary/crypto/session test parity with source PR #48; no network on import or status inspection.
2. **Sandbox tests:** deny raw core `/data`, keys, SQLite, other plugin storage, outbound network beyond broker and unrelated MCP tools.
3. **Controlled acceptance:** two dedicated WhatsApp test identities + shared test group, paired companion, reconnect, direct text/media, group text/media, SenderKey fan-out, receipts and inbound Stored File media handoff.
4. **Asymmetric read receipts:** simply reading messages never sends remote read receipt; explicit reply may follow the approved policy.
5. **Inbound SSRF:** require strict allowlisted media/CDN hosts, reject attacker-controlled redirect and private-network targets. See core [#118](https://github.com/the-code-learner/mail-task-mcp-server/issues/118).
6. **User approvals:** no automatic send, pair or new permission enabled by update.
7. **Packaging:** independent manifest/schema, ZIP provenance, SHA-256/signature, stable/beta channels, code/release hash, rollback and health check.
8. **Publication:** no stable GitHub Release until these are evidenced and reviewed. Do not use a personal WhatsApp account.

The initial source-only archive is **not** a v10 executable plugin or a pre-approved stable release.
