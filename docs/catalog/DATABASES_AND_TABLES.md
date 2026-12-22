# Database & Tables (PostgreSQL 16, planned)

| Table | Key columns | Notes |
|---|---|---|
| `app_user` | id, username, role, mfa, active | roles IO/SUPERVISOR/ANALYST/ADMIN/AUDITOR |
| `case_ref` | id, complaint_ref, category, target_ident, background, owner_id, status | |
| `case_access` | case_id, user_id | case-level authorisation |
| `engagement` | id, case_id, platform, account_id, objective, allowed_topics, prohibited_topics, max_turns_day, max_duration, window, escalation, supervisor_id, approval_ref, approved_at, starts_at, expires_at, scope_version, state | state DRAFT/APPROVED/REVOKED/STOPPED/EXPIRED |
| `connected_account` | id, platform, label, vault_ref, status, capabilities_json, last_health_at, status_reason | no raw token |
| `conversation` | id, case_id, engagement_id, account_id, external_id, state, dispatch_lock | |
| `message` | id, conversation_id, direction, platform_msg_id, body, sent_at, delivery_status, is_ai, sha256 | immutable |
| `message_attachment` | id, message_id, meta, object_ref, sha256, quarantine | |
| `extracted_indicator` | id, case_id, message_id, type, raw_value, norm_value, class(OBSERVED/CLAIMED/INFERRED), status | corrections = new rows |
| `indicator_review` | id, indicator_id, user_id, action, note, ts | |
| `contradiction` | id, conversation_id, msg_a, msg_b, note | |
| `correlation` | id, ind_a, ind_b, match_type, score, explanation, state, reviewer_id, reviewed_at, note | never merge |
| `profile` | id, case_id, account_ref, version, verification_status | |
| `profile_claim` | id, profile_id, statement, class, evidence_refs | evidence required |
| `ai_action` | id, conversation_id, kind, model, prompt_version, input_ref, output_json, guard_result | |
| `investigator_action` | id, conversation_id, user_id, action, reason, ts | |
| `guard_decision` | id, ai_action_id, allowed, rule, reason, ts | |
| `evidence_object` | id, kind, object_ref, sha256, captured_at | immutable |
| `evidence_export` | id, case_id, actor, purpose, manifest_sha256, ts | |
| `webhook_event` | id, platform, event_key UNIQUE, received_at | dedup |
| `audit_event` | id, prev_hash, hash, actor, role, action, target_json, model_version, ts | **trigger blocks UPDATE/DELETE** |

Rules: FKs to `case_ref`; query-level case scoping; app role cannot alter `audit_event`; raw `message` never updated; tokens only in vault.
