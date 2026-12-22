# API Endpoints (planned, `/api/v1`)

| Method | Endpoint | Role | Purpose |
|---|---|---|---|
| POST | `/cases` | IO/Supervisor | Create case |
| GET | `/cases`, `/cases/{id}` | scoped | List/detail |
| POST | `/cases/{id}/engagements` | IO/Supervisor | Draft engagement |
| POST | `/engagements/{id}/approve` | Supervisor | Approve |
| POST | `/engagements/{id}/revoke` | Supervisor/Admin(emergency) | Revoke |
| GET | `/connectors` | Admin/IO | Status + reasons |
| POST | `/connectors/{name}/connect` | Admin | Connect authorised account |
| GET | `/conversations`, `/conversations/{id}` | scoped | List/detail |
| POST | `/conversations/{id}/approve-first-message` | IO | Approve first msg |
| POST | `/conversations/{id}/pause` `/resume` `/takeover` `/stop` | IO/Supervisor | Controls |
| GET | `/indicators` | scoped | Search |
| PATCH | `/indicators/{id}` | IO/Analyst | Correct (new event) |
| GET | `/correlations` | scoped | Candidates |
| POST | `/correlations/{id}/decision` | IO/Supervisor/Analyst | Accept/reject |
| GET | `/profiles/{id}` | scoped | Profile |
| POST | `/reports` | IO/Supervisor | Generate |
| GET | `/evidence/exports/{id}` | scoped | Export metadata |
| POST | `/evidence/verify` | scoped | Verify manifest |
| GET | `/audit` | Admin/Auditor/scoped | View |
| POST | `/webhooks/{platform}` | signature | Inbound events |
| WS | `/ws` | any | Live updates |

All: authN, authZ, validation, audit, rate control. Webhooks: platform signature check + dedup. Admin cannot read case content; Analyst cannot send/pause by default. Enforced server-side, tested.
