# Deployment Guide

## Stages
1 Local dev (mock connectors) → 2 Isolated integration (test accounts) → 3 Security + legal review env → 4 Controlled pilot → 5 Production (only on written approval + readiness).

## Zones
| Zone | Purpose | Network |
|---|---|---|
| Application | Dashboard, API, orchestration | Restricted internal |
| Connector | Official platform APIs, webhooks | Controlled outbound |
| Browser worker | Approved test-site interaction | Strongly isolated egress |
| Data | PostgreSQL, evidence store | No public access |
| Admin | Secrets, privileged admin | Restricted privileged |

Never combine with P2 air-gapped environment. Transfers only via approved, audited export/import.

## Dev
Docker Compose: api, worker, postgres(+pgvector), redis, ollama, frontend, mock connector. Secrets via local keyring/`.env` excluded from git.

## Pilot install checklist
1. TLS certs; IdP + MFA configured.
2. Encrypted DB + evidence volumes.
3. DB roles: app (no ALTER on `audit_event`), read-only analytics.
4. Migrations; first Admin.
5. Secrets vault; connector creds via vault only.
6. Webhook endpoints + signature secrets.
7. Egress allowlist per zone.
8. `p3 selfcheck`: audit trigger, Guard test suite, connector health, hash verify.
9. Backup schedule + restore test.

## Operations
Connector health monitoring · dependency/image scan · SBOM · credential rotation · runbooks: [RUNBOOKS.md](RUNBOOKS.md).
