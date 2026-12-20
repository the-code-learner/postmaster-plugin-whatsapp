# Postmaster WhatsApp Plugin

Independent development repository for extracting WhatsApp integration from [Postmaster MCP PR #48](https://github.com/the-code-learner/mail-task-mcp-server/pull/48) into an independently versioned extension for Postmaster 10.

**Status: migration in progress — NOT INSTALLABLE, NOT PAIRED AND NOT RELEASED.** The previous WhatsApp v9.9 proof-of-implementation has not completed controlled-account interoperability acceptance. Do not treat copied legacy source as a working v10 plugin.

### Where to start

Follow the source provenance first. Review the migration checklist before evaluating compatibility. Pairing and production installation are outside this preview.
[Selected changes](./docs/project-tour/changes.md)

## Source and provenance
The original work lives in branch `feat/v9.9.0-r4` of [mail-task-mcp-server](https://github.com/the-code-learner/mail-task-mcp-server). We preserve a source snapshot in `legacy_v990/` with the original relative paths, rather than silently refactoring protocol/crypto code or claiming API compatibility.

**Moving the source is only phase 1.** The v9 code assumes direct access to Postmaster runtime, `/data/whatsapp-*` databases/keys, stored FileStore and MCP registration. Those assumptions are not permitted in the v10 plugin sandbox. A separate adapter must use Plugin API v1, host-owned credential/file brokers and scoped network access.

## Intended extension features
- Dynamic, namespaced WhatsApp MCP tools (status, pairing, reconnect, list messages/groups/receipts, send text/media).
- Dedicated isolated WhatsApp tab and local-only QR display.
- Encrypted plugin-private authentication state; never expose keys/QR refs in logs or GitHub.
- Brokered selected Stored File access for media (no raw Postmaster `/data`).
- Explicit, user-authorized messaging; no unsolicited messages or automatic pairing.
- Existing asymmetric read receipt policy: reading does not emit a remote read receipt, explicit reply actions may.
- Security defenses for incoming media URLs and redirects (see [plugin security #2](https://github.com/the-code-learner/postmaster-plugin-whatsapp/issues/2)).

## Current repository layout
- `legacy_v990/src/postmaster/whatsapp_v990/`: archived protocol implementation copied from PR #48.
- `legacy_v990/src/postmaster/whatsapp_runtime_v990.py`: historical direct-core MCP adapter (NOT usable as a v10 plugin).
- `legacy_v990/src/postmaster/webgui_whatsapp_v990.py`: historical direct-core WebGUI integration.
- `legacy_v990/tests/`, `legacy_v990/scripts/`, `legacy_v990/docs/`: original tests/probes and acceptance design.
- `plugin.yaml`: **provisional** metadata-only v10 manifest.
- `docs/extraction-status.md`: migration inventory and blockers.
- `docs/release-gates.md`: required tests before stable release.

## How to develop / test
The archived code is reference source and will keep legacy import assumptions. It is not automatically executed by `pip install`, the CI, or a ZIP installer. The initial CI validates source presence and Python syntax **without pairing an account or running network probes**. When the v10 runner exists, the integration and controlled-account tests must be ported and run in an isolated environment.

## Related work
[Plugin API SDK](https://github.com/the-code-learner/postmaster-plugin-sdk) · [Plugin template](https://github.com/the-code-learner/postmaster-plugin-template) · [Marketplace](https://github.com/the-code-learner/postmaster-plugin-marketplace) · [Plugin extraction issue #3](https://github.com/the-code-learner/postmaster-plugin-whatsapp/issues/3) · [Permission Broker PR #135](https://github.com/the-code-learner/mail-task-mcp-server/pull/135) · [Runner isolation #136](https://github.com/the-code-learner/mail-task-mcp-server/issues/136).

## License and caution
Apache-2.0, subject to original repository notices. This is a separate, unofficial WhatsApp Web companion integration under development, not an integration endorsed by WhatsApp/Meta. Do not test with a personal identity; controlled acceptance requires dedicated accounts.
