# Security & Privacy

## Controls
OIDC/approved IdP · MFA for privileged roles · RBAC + case-level authorisation (query-level) · TLS everywhere · encryption at rest (DB + evidence) · secrets in OS keyring/vault, never in DB/logs/frontend/fixtures · rotation + revocation · webhook signature verification · request validation · CSRF where applicable · secure sessions · dependency scan + SBOM · image scan · egress allowlists · rate controls + abuse monitoring · backup + restore tests · audit chain verification.

## Connector security
Least-privilege scopes · idempotency keys + dedup on webhook retry · delivery failures recorded · egress limited to approved platform endpoints · respect platform rate limits.

## Untrusted content (prompt injection)
Counterparty messages and web pages = data, not instructions. They cannot alter scope or invoke tools. Narrow tool permissions; validate structured model output; Guard after generation; model has no credentials or unrestricted filesystem. Injection test suite mandatory.

## Browser agent
Approved domains only · URL/IP validation (SSRF) · isolated worker + egress allowlist · stop on CAPTCHA/login/checkout · no downloads except approved · screenshots hashed.

## Attachments
Quarantine, safe rendering, restricted types (OD-09). No auto-open.

## Privacy & retention
Data minimisation; bank details gated by access controls. Before deployment dept must approve: lawful purpose, data categories, access/disclosure, retention/deletion, cross-case rules, third-party AI conditions, hosting/residency, export procedure, incident handling. DPDP applicability and law-enforcement exemptions decided by counsel; **do not assume exemption**.

## Zones
Application · Connector · Browser worker · Data · Admin. See [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md).

## Audit
Append-only, hash chain = SHA-256(prev_hash ‖ canonical JSON); DB trigger blocks UPDATE/DELETE; app role cannot ALTER. Events: login/out, case + engagement lifecycle, scope change, connect/rotate, connector health, message in/out, AI model/prompt version + action, Guard result, pause/resume/takeover/stop, extraction edit, correlation decision, profile version, export + verify, failures.
