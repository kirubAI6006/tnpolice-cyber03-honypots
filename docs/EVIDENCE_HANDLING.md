# Evidence Handling

1. Capture each inbound/outbound message verbatim with platform IDs, timestamps, delivery status, attachment refs, AI-generated marker.
2. SHA-256 computed at ingestion/capture; stored with immutable record.
3. Record types kept separate: original message · platform metadata · AI summary · AI indicator · investigator annotation · correlation decision · export package. No overwrite of originals; corrections = new events.
4. Website interaction: URL, screenshot, authorised DOM excerpt, action log, each hashed.
5. AI decisions (model/prompt version, Guard result) and investigator interventions preserved.
6. Export: re-verify hashes → files + manifest (name, size, SHA-256, timestamp) → hash the manifest → record actor, case, time, purpose.
7. Verification utility: pass/fail per file; fails on modified evidence.
8. Reports include unverified items + recommended follow-up; AI claims marked pending verification.
9. Attachments quarantined; stored encrypted; separate permission.
10. Caveat: hash proves unchanged vs hashed copy; not authorship or truth.

Retention/deletion/export-signing per OD-07, OD-11.
