# Frontend

- React 19 + TS, Vite, Tailwind tokens ([DESIGN_SYSTEM](../DESIGN_SYSTEM.md)), shadcn/ui primitives.
- State: TanStack Query (server), Zustand (UI). WebSocket hook for live conversation/status.
- Routing: React Router; role + case guards; Admin routes separate.
- Graph: React Flow/Cytoscape; no `SAME_PERSON` edge.
- Always-visible Pause / Take Over / Stop; AI vs HUMAN labels.
- Strict CSP; no secrets in bundle; OIDC login.
- Tamil font bundled; dual-language labels where needed.
- Tests: Vitest + Testing Library; Playwright e2e vs local backend; keyboard + a11y checks.
