# Contributing to the WhatsApp plugin

This is an isolated migration project. Review [extraction status](docs/extraction-status.md), [tool mapping](docs/legacy-to-v10-tool-mapping.md), and [release gates](docs/release-gates.md) before proposing changes.

Do not rewrite historical files in `legacy_v990/`: the CI asserts original Git blob parity against PR #48, preserving a reproducible snapshot. New adapter and protocol changes belong in a **new plugin package tree** and dedicated tests. File or behavior changes require explicit review and a change record.

Do not share WhatsApp QR pairing data, JIDs, access tokens, auth keys, signal sessions or private messages in issues, logs, Actions artifacts or test fixtures. CI may run offline protocol tests only; authenticated tests require controlled dedicated identities and protected environment handling.

All new network hosts, scoped file access and side effects need manifest permission review. Postmaster runtime and credential dependencies must be replaced with host-mediated RPC. No direct writes to the original Postmaster core storage.
