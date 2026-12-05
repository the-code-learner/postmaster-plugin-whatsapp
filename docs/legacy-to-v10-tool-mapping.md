# Legacy v9.9 tools → proposed v10 namespaced tools

**This is a mapping plan, not a loaded runtime registry.** The source is `legacy_v990/src/postmaster/whatsapp_runtime_v990.py` at frozen PR #48 head `114408d2f0fa6d3f96735e7e64712218eec1ed10`.

| Original v9.9 core tool | Proposed v10 plugin tool | Security requirements |
|---|---|---|
| `whatsapp_status` | `com_postmaster_whatsapp__status` | Plugin-private status only; no secrets |
| `whatsapp_start_pairing` | `com_postmaster_whatsapp__start_pairing` | Explicit user request; QR private and short-lived |
| `whatsapp_reconnect` | `com_postmaster_whatsapp__reconnect` | Brokered credentials and explicit reconnect |
| `whatsapp_list_messages` | `com_postmaster_whatsapp__list_messages` | Plugin-managed message store, scoped; no core mailbox reads |
| `whatsapp_send_text` | `com_postmaster_whatsapp__send_text` | External side-effect approval/recipient restrictions |
| `whatsapp_send_media` | `com_postmaster_whatsapp__send_media` | Selected FileStore file IDs, network and send approval |
| `whatsapp_list_groups` | `com_postmaster_whatsapp__list_groups` | Plugin-owned group metadata |
| `whatsapp_list_receipts` | `com_postmaster_whatsapp__list_receipts` | Read-only receipt events; preserve asymmetric policy |

## Migration boundaries

The old wrapper registers tools directly using `core.mcp.add_tool`, injects a runtime-status override and accesses `base.file_store`. **None of these bindings may be reused** in a sandboxed v10 plugin. All operations must go through authenticated host/plugin RPC, with explicit tool lifecycle and permission checks.

The original v9.9 implementation contains WhatsApp WebSocket/Noise connections and HTTP media transfer. The current draft SDK only models `network.http` and **does not model WebSocket**. Therefore the draft `plugin.yaml` intentionally does not claim sufficient network permissions to run. Add a dedicated mediated WebSocket+media capability to the stable API and enforce network restrictions at OS/proxy level before enabling this plugin.

For media: use brokered handles/permissions, no direct `/data/whatsapp*`, `files.db` or source FileStore. For account identity: WhatsApp connection state is plugin-private; email account identity permission is **not** implied. Validate external credentials and WhatsApp account authorization separately.

## Release status

Original unit/protocol code and controlled test infrastructure are archived under `legacy_v990`; this does not imply live controlled-account acceptance. No pairing or sending with production/personal accounts.
