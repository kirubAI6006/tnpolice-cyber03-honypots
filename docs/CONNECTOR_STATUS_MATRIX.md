# Connector Status Matrix

**Populate only from test evidence. Never fill with assumed success.** Mock connectors are never listed as live.

| Platform | Mechanism | Planned delivery | Code | Creds | Live test | Status | Evidence ref |
|---|---|---|---|---|---|---|---|
| Mock (Dev) | Local synthetic simulator | Dev/Demo | ✅ | n/a | ✅ (mock only) | `CONNECTED (MOCK)` | `tests/test_end_to_end.py` |
| Telegram | Bot API (webhook) | Live (S2) | ✅ | 🚫 OD-04 | ⬜ | `PENDING_APPROVAL` | `app/connectors/platforms.py` |
| WhatsApp | Business Cloud API (test number) | Live (S6) | ✅ | 🚫 OD-04/05 | ⬜ | `PENDING_APPROVAL` | `app/connectors/platforms.py` |
| Messenger | Meta Graph API | Interface + capability assessment | ✅ stub | 🚫 OD-05 | ⬜ | `PENDING_APPROVAL` | `app/connectors/registry.py` |
| Instagram | Meta Graph API | Interface + capability assessment | ✅ stub | 🚫 OD-05 | ⬜ | `PENDING_APPROVAL` | `app/connectors/registry.py` |
| X | X API v2 (tier-dependent) | Interface + capability assessment | ✅ stub | 🚫 OD-12 | ⬜ | `RESTRICTED` | `app/connectors/registry.py` |
| E-commerce Site A | Adaptive DOM agent (`site_a.html`) | Live (S7) | ✅ | n/a | ✅ | `INTERACTED` | `tests/test_end_to_end.py` |
| E-commerce Site B | Adaptive DOM agent (`site_b.html`) | Live (S7) | ✅ | n/a | ✅ | `INTERACTED` | `tests/test_end_to_end.py` |
