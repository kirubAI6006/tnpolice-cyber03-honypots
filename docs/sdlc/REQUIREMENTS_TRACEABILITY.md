# Requirements Traceability

| FR range | Requirement area | Sprint | Test | Status |
|---|---|---|---|---|
| FR-001–010 | Case & engagement (approval, expiry, leads) | S1 | `test_guard.py`, `test_end_to_end.py` | ✅ |
| FR-011–020 | Connector mgmt, truthful status, SDK isolation | S2/S6 | `test_connector_contracts.py`, `test_architecture_sdk_isolation` | ✅ (live creds OD-04/05 🚫) |
| FR-021–033 | Conversation state, adaptive, pause on risk | S3 | `test_end_to_end.py` | ✅ |
| FR-034–047 | Extraction, classification, corrections | S4 | `test_end_to_end.py` | ✅ |
| FR-048–056 | Correlation, review, case scope | S5 | `test_end_to_end.py`, `test_cross_case_isolation_between_ios` | ✅ |
| FR-057–061 | MO analysis | S8 | `app/intelligence/profiling.py` | ✅ |
| FR-062–070 | Profiling | S8 | `app/intelligence/profiling.py`, UI banner | ✅ |
| FR-071–081 | Dashboard + controls | S8 | `frontend/src/App.tsx`, Vite build | ✅ |
| FR-082–092 | Evidence + reporting | S4/S9 | `test_evidence_export_and_tamper_detection`, CLI verifier | ✅ |
| Guard 24 | Mandatory Guard tests | S1 | `test_guard.py` (24/24) | ✅ |
| NFR | Latency, kill switch, 50 concurrent, backup/restore | S10 | `test_performance_resilience.py`, `backup_restore.py`, `app.cli` | ✅ (dev baseline) |

Full requirement text: source BRD §7.
