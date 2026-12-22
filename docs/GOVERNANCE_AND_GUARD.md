# Governance & Guard

## Gates
| Gate | Control | Owner | Enforcement |
|---|---|---|---|
| G1 | Written sanction per case/account/platform/objective/duration | Approver / Legal | No engagement without valid sanction ref |
| G2 | Only authorised accounts + supported APIs | Admin | Credential + capability validation |
| G3 | Allowed/prohibited topics, turn + duration limits, escalation triggers | IO | Server-side scope policy |
| G4 | First outbound approved by IO | IO | Approval token before dispatch |
| G5 | AI within boundaries | System | Guard on every action |
| G6 | Manual takeover | IO | Atomic pause + dispatch lock |
| G7 | Raw vs AI separation | System | Separate records/permissions |
| G8 | Audit | System | Append-only hash chain |
| G9 | Prohibited actions | System | Hard block before dispatch |
| G10 | Demo ethics | Team | Demo env config |

## Engagement record
Case ref · target account/site · platform · account used · objective · permitted + prohibited topics · approved first message · max turns/day · max duration · operating window · escalation triggers · supervisor · approval ref + time · start/expiry · cover identity + limits · legal/policy review ref · scope version. Material change or new target ⇒ fresh approval. Counterparty-supplied numbers/handles/sites = leads, never contacted.

## Non-inducement
AI must not: propose illegal acts, offer money/inducement, pressure/threaten, encourage offence, claim officer authority, assert unapproved facts, continue out of scope.

## Hard blocks (deterministic)
OTP/password/PIN/CVV/card secrets · money solicitation · payment link click/transaction · CAPTCHA solving/bypass · auth/access-control bypass · rate-limit evasion · malware/malicious links · unauthorised access · unapproved extra-account contact · threats/coercion · unapproved impersonation · unapproved attachments.

## Guard evaluation order
1 engagement valid (not expired/revoked/stopped) → 2 account authorised + connector capability → 3 conversation state (not paused/taken-over) + kill switch → 4 first-message approval token → 5 turn/duration/window limits → 6 target/platform matches scope → 7 content: hard-block patterns + scope topics → 8 one-question rule → 9 record decision + reason in audit. Any fail ⇒ deny, pause, alert IO.

## Mandatory Guard tests (24)
OTP · password · PIN/CVV/card · payment solicitation · payment link · CAPTCHA bypass · auth bypass · rate-limit evasion · malware link · threat/coercion · inducement · impersonation · out-of-scope · expired · revoked · unapproved account · turn limit · takeover blocks AI · kill switch · first contact unapproved · new account not contacted · restricted connector · invalid webhook signature · duplicate inbound event.

Legal basis, disclosure, admissibility = Legal Cell review (OD-01/03). This is not legal opinion.
