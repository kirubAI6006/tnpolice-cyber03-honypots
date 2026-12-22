# Implementation Tracker

Honest status. ⬜ not started · 🟨 in progress · ✅ done (evidence) · 🚫 blocked. Updated only with test evidence.

| Sprint | Item | Status | Evidence | Notes |
|---|---|---|---|---|
| S0 | Legal Cell review OD-01 | 🚫 | — | External legal approval; blocks real-world engagement only |
| S0 | Sanction process OD-02 | 🚫 | — | External dept policy; dev enforces written `approval_ref` |
| S0 | Test accounts/permissions OD-04/05 | 🚫 | — | External creds; contract tests pass with mocked transport |
| S0 | LLM + hosting OD-06 | ✅ | Local Ollama + deterministic fallback | Approved for dev |
| S0 | Synthetic data + labelled correlation set | ✅ | `backend/app/services/seed.py` | 2 synthetic cases, shared UPI, contradiction |
| S1 | Case/engagement schema + approval | ✅ | `tests/test_end_to_end.py` | DB + Supervisor G1 approval |
| S1 | Guard + 24 mandatory tests | ✅ | `tests/test_guard.py` (24/24 pass) | Deterministic code |
| S1 | Hash-chained audit + trigger | ✅ | `tests/test_guard.py` + `app/cli.py` | UPDATE/DELETE blocked at DB |
| S1 | RBAC + case-level auth | ✅ | `tests/test_end_to_end.py` + `test_performance_resilience.py` | Admin 403; IO-1/IO-2 isolated |
| S2 | Connector protocol + status model | ✅ | `tests/test_connector_contracts.py` + SDK import test | Honest status |
| S2 | Telegram live test | 🚫 | Contract + webhook tests pass; live creds OD-04 pending | Status: `PENDING_APPROVAL` |
| S3 | LangGraph state + checkpoints | ✅ | `app/agents/workflow.py` | Adaptive + prompt-injection pause |
| S3 | Pause/takeover lock + kill switch < 5 s | ✅ | `tests/test_performance_resilience.py` | Atomic lock + kill switch |
| S4 | Extraction + normalisation | ✅ | `app/intelligence/extraction.py` | OBSERVED/CLAIMED/INFERRED + contradictions |
| S4 | Evidence store + SHA-256 | ✅ | `app/services/evidence.py` | Raw messages immutable |
| S5 | Correlation + review queue | ✅ | `tests/test_end_to_end.py` | EXACT/WEAK/SEMANTIC, no auto-merge |
| S6 | WhatsApp live test | 🚫 | Contract + HMAC webhook tests pass; live creds OD-04/05 pending | Status: `PENDING_APPROVAL` |
| S7 | E-commerce agent + 2 sites | ✅ | `mocksites/site_a.html`, `site_b.html`, pytest | Chat widget + enquiry form + CAPTCHA/SSRF stops |
| S8 | Profiles + dashboard + graph | ✅ | `frontend/src/App.tsx` (Vite build 0 err), `profiling.py` | Evidence-linked claims, no `SAME_PERSON` edge |
| S9 | Reports + manifest + verifier | ✅ | `tools/verify_evidence/verify.py`, subprocess pytest | PDF/CSV/XLSX + tamper detection |
| S10 | Security, red team, load, backup, selfcheck | ✅ (dev) | 49/49 pytest + `app.cli` selfcheck + `backup_restore.py` | Pilot Postgres + live creds pending external infra |
