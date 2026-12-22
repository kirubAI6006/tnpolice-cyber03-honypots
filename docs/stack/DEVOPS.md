# DevOps / Infra

- Monorepo; Docker Compose dev; approved container platform for pilot.
- CI gates: lint, types, unit, contract, integration (ephemeral PG + Redis), Guard suite, import-ban lint, dependency + image scan, SBOM.
- Zones + network policies per [DEPLOYMENT_GUIDE](../DEPLOYMENT_GUIDE.md); egress allowlists.
- Secrets via vault/keyring; CI uses no real platform tokens (test tokens only, masked).
- Observability: metrics, traces per conversation turn, connector health probes, alerts.
- Backups encrypted; quarterly restore test.
- Never co-host with P2 air-gapped environment.
