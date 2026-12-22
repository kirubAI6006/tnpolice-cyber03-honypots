# Interactive Honeypots & Suspect Profiling (P3)

Governance-first, investigator-supervised multi-agent platform for TN Police Cyber Crime Wing. Manages **authorised** conversations on supported messaging platforms and approved e-commerce test sites, extracts disclosed indicators, correlates them across platforms/cases, builds evidence-linked account profiles.
**Status: DOCUMENTATION ONLY. No code yet. Awaiting review before implementation.**
**Intelligence support only. Does not determine guilt, identify a person conclusively, merge identities, or take enforcement action. Real-world engagement needs Legal Cell review, written sanction, platform permission (BRD §30).**

## Core rule
AI = assistant inside a deterministic **Guard**. Truth = immutable raw messages in PostgreSQL with hashes. Every outbound message passes Guard at dispatch time. Every indicator cites a source message. Correlation = candidate link, human decides. Connector status = real health check, never assumed.

## Doc index

| Area | File |
|---|---|
| **Master implementation plan (sprint-gated)** | [IMPLEMENTATION.md](IMPLEMENTATION.md) |
| Consolidated BRD | [honeypots-brd.md](honeypots-brd.md) |
| System overview | [docs/SYSTEM_OVERVIEW.md](docs/SYSTEM_OVERVIEW.md) |
| Architecture | [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) |
| Governance & Guard | [docs/GOVERNANCE_AND_GUARD.md](docs/GOVERNANCE_AND_GUARD.md) |
| Design system | [docs/DESIGN_SYSTEM.md](docs/DESIGN_SYSTEM.md) |
| Security & privacy | [docs/SECURITY_AND_PRIVACY.md](docs/SECURITY_AND_PRIVACY.md) |
| Evidence handling | [docs/EVIDENCE_HANDLING.md](docs/EVIDENCE_HANDLING.md) |
| Correlation & profiling methodology | [docs/ANALYSIS_METHODOLOGY.md](docs/ANALYSIS_METHODOLOGY.md) |
| Connector status matrix | [docs/CONNECTOR_STATUS_MATRIX.md](docs/CONNECTOR_STATUS_MATRIX.md) |
| AI model card (template) | [docs/AI_MODEL_CARD.md](docs/AI_MODEL_CARD.md) |
| Decisions & assumptions | [docs/DECISIONS_AND_ASSUMPTIONS.md](docs/DECISIONS_AND_ASSUMPTIONS.md) |
| Deployment (zoned) | [docs/DEPLOYMENT_GUIDE.md](docs/DEPLOYMENT_GUIDE.md) |
| Operational runbooks | [docs/RUNBOOKS.md](docs/RUNBOOKS.md) |
| IO / Admin guides | [docs/USER_GUIDE_IO.md](docs/USER_GUIDE_IO.md), [docs/USER_GUIDE_ADMIN.md](docs/USER_GUIDE_ADMIN.md) |
| Public purpose & limits | [docs/PUBLIC_PURPOSE_AND_LIMITATIONS.md](docs/PUBLIC_PURPOSE_AND_LIMITATIONS.md) |
| Test & acceptance report | [docs/TEST_AND_ACCEPTANCE_REPORT.md](docs/TEST_AND_ACCEPTANCE_REPORT.md) |
| Project plan & phases | [docs/sdlc/PROJECT_PLAN.md](docs/sdlc/PROJECT_PLAN.md) |
| AI SDLC | [docs/sdlc/AI_SDLC.md](docs/sdlc/AI_SDLC.md) |
| Implementation tracker | [docs/sdlc/IMPLEMENTATION_PLAN.md](docs/sdlc/IMPLEMENTATION_PLAN.md) |
| Requirements traceability | [docs/sdlc/REQUIREMENTS_TRACEABILITY.md](docs/sdlc/REQUIREMENTS_TRACEABILITY.md) |
| Test strategy | [docs/sdlc/TEST_STRATEGY.md](docs/sdlc/TEST_STRATEGY.md) |
| Tech stack (all) | [docs/stack/TECH_STACK.md](docs/stack/TECH_STACK.md) |
| Frontend / Backend / AI-ML / DevOps | [FRONTEND](docs/stack/FRONTEND.md), [BACKEND](docs/stack/BACKEND.md), [AI_ML](docs/stack/AI_ML.md), [DEVOPS](docs/stack/DEVOPS.md) |
| Services | [docs/catalog/SERVICES.md](docs/catalog/SERVICES.md) |
| Database & tables | [docs/catalog/DATABASES_AND_TABLES.md](docs/catalog/DATABASES_AND_TABLES.md) |
| API endpoints | [docs/catalog/API_ENDPOINTS.md](docs/catalog/API_ENDPOINTS.md) |
| Frontend modules & screens | [docs/catalog/FRONTEND_MODULES.md](docs/catalog/FRONTEND_MODULES.md) |
| Folder structure (planned) | [docs/catalog/FOLDER_STRUCTURE.md](docs/catalog/FOLDER_STRUCTURE.md) |

## Source files (authoritative)
- Full BRD + plan (FR-001…FR-092): [Project_3_Interactive_Honeypots_BRD_and_Implementation_Plan.md](Project_3_Interactive_Honeypots_BRD_and_Implementation_Plan.md)
- Requirement summary: [03-agentic-ai-interactive-honeypots-suspect-profiling.md](03-agentic-ai-interactive-honeypots-suspect-profiling.md)
- Blueprint: [project_3_blueprint_agentic_ai_powered_interactive_honeypots_suspect_profiling.md](project_3_blueprint_agentic_ai_powered_interactive_honeypots_suspect_profiling.md), [P3-interactive-honeypots.md](P3-interactive-honeypots.md)

## Separation from P2
P3 is internet-connected (connector zone). P2 is air-gapped. **Never co-host.** Data moves only by explicit, approved, audited export/import.
