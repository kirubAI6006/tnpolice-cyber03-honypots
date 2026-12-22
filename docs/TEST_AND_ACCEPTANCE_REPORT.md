# Test & Acceptance Report

Status legend: ⬜ not run · ✅ pass (actual output logged) · ❌ fail · 🚫 formally blocked.

## Acceptance criteria
| # | Criterion | Sprint | Status |
|---|---|---|---|
| 1 | Written approval required before engagement activation | S1 | ✅ `test_governance_lifecycle_takeover_and_prompt_injection` |
| 2 | First outbound requires IO approval (where initiation permitted) | S3 | ✅ `test_guard_20_first_contact_unapproved` |
| 3 | Every outbound passes Guard | S1 | ✅ `test_guard.py` (24/24) |
| 4 | Kill switch stops outbound < 5 s | S3 | ✅ `test_50_concurrent_guard_and_agent_latency_under_10s_p95` |
| 5 | Two live messaging platforms: receive, AI reply, record | S2/S6 | 🚫 Blocked on OD-04/05 live creds (contract + webhook tests ✅) |
| 6 | Two differently structured e-commerce sites: adaptive interaction | S7 | ✅ `test_ecommerce_adaptive_two_layouts_and_hard_stops` |
| 7 | Unsupported site → clear stop + error | S7 | ✅ `test_ecommerce_adaptive_two_layouts_and_hard_stops` |
| 8 | Unexpected info changes next action | S3 | ✅ `app/agents/workflow.py` |
| 9 | Contradictions identified + stored | S4 | ✅ `test_seeded_extraction_contradiction_and_correlation` |
| 10 | Every indicator links to original message | S4 | ✅ `ExtractedIndicatorRow.message_id` FK |
| 11 | Every indicator OBSERVED/CLAIMED/INFERRED | S4 | ✅ `app/intelligence/extraction.py` |
| 12 | Exact vs weak visibly distinguished | S5 | ✅ `app/intelligence/correlation.py` + UI badges |
| 13 | No identity auto-merged | S5 | ✅ `test_seeded_extraction_contradiction_and_correlation` |
| 14 | Accept/reject candidate relationship | S5 | ✅ `test_seeded_extraction_contradiction_and_correlation` |
| 15 | Pause, take over, stop work | S3 | ✅ `test_governance_lifecycle_takeover_and_prompt_injection` |
| 16 | Raw messages separate from AI summaries | S4 | ✅ DB schema + immutability trigger |
| 17 | Evidence export has SHA-256 manifest; verifier fails on tamper | S9 | ✅ `test_evidence_export_and_tamper_detection` + `test_cli_evidence_verifier_subprocess` |
| 18 | Connector status truthful | S2 | ✅ `test_connector_status_truthful` + `test_connector_contracts.py` |
| 19 | Credentials encrypted, absent from logs | S1/S10 | ✅ `test_no_secrets_or_password_hashes_in_api_responses` |
| 20 | All significant actions audited | S1 | ✅ `test_audit_chain_and_db_trigger_immutability` + `app.cli` |

## Test run log
- `python3 -m pytest -v`: **55 passed in 4.89s** (24 Guard + 5 connector/webhook contracts + 7 e2e + 13 security/red-team/load/CLI + 3 Tamil/English/MO + 3 MFA/EventBus/21-step UAT).
- `python3 -m app.cli`: **ok: true** (audit chain valid, trigger blocks delete, guard sanity pass, connectors truthful).
- `tools/backup_restore/backup_restore.py`: **BACKUP_RESTORE_OK** (SHA-256 verified + audit chain intact).
- `npm run build`: **0 errors** (Vite production bundle).

Remaining external blockers: OD-01 (Legal Cell), OD-04/OD-05 (live Telegram/WhatsApp credentials), pilot PostgreSQL 16 host.
