# Operational Runbooks

## Pause a conversation
1 IO selects Pause. 2 Backend atomically sets `PAUSED`. 3 Dispatch rejects all pending AI outbound. 4 Check in-flight dispatch. 5 Audit actor/time/reason. 6 UI shows PAUSED.

## Manual takeover
1 IO selects Take Over. 2 Lock AI dispatch. 3 Invalidate pending AI drafts. 4 UI → human mode. 5 Human messages labelled + audited. 6 AI resumes only after IO ends takeover and engagement still valid.

## Stop engagement
1 IO/Supervisor selects Stop. 2 State `STOPPED`/`REVOKED`. 3 All outbound blocked. 4 Intake follows evidence-retention procedure. 5 Audit event. 6 Resume needs new approval where policy requires.

## Connector failure
1 Mark `ERROR`/`RESTRICTED`. 2 Stop unsupported outbound. 3 Preserve inbound received. 4 Record provider error + time. 5 Alert Admin + IO. 6 Reconnect only after credential + capability checks. 7 No silent retry of any action that could duplicate or exceed scope.

## Kill switch
Admin/IO global or per-engagement stop; outbound halted < 5 s; verified by test.

## Credential compromise
Revoke in vault → rotate → mark connector `DISABLED` → audit review → re-validate before `CONNECTED`.

## Harmful content received
Quarantine → no auto-open → incident process (OD-10) → preserve hash.
