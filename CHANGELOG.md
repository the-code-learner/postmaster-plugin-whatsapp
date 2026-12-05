# Changelog

## 0.1.0-beta.1 — source extraction work in progress (2026-12-05)
- Initialized standalone WhatsApp plugin repository, provisional API v1 manifest and documentation.
- Preserved 52 historical files from Postmaster core PR #48 under `legacy_v990/`, with exact source SHA and Git blob provenance validation.
- Added original release gate and controlled-interoperability test infrastructure as **archived references**, never auto-run with real credentials.
- Added proposed mapping of eight old MCP commands to namespaced v10 tools.
- No actual v10 WhatsApp runtime adapter, sandboxed installation, pairing, send or stable release.

### Release blockers
- Isolated plugin runner, WebSocket/network broker, credential/file API mediation, SSRF defenses, explicit permission approval and full controlled-account interoperability.
