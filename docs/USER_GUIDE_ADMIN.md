# Admin Guide (draft)

Admin can: connect/rotate/revoke connector credentials, manage users and roles, view connector health, emergency stop, technical export, system audit.
Admin cannot: approve engagements, send messages, read case content beyond limited support view, edit/delete audit.

- **Connectors**: connect via vault ref; status only `CONNECTED` after credential + capability check; show restriction reason.
- **Users**: create, assign role, MFA enforced for privileged roles, disable.
- **Audit**: filter by user/case/action; export; verify hash chain.
- **Emergency stop**: per engagement or global; verify outbound halted.
- **Backup/restore**: encrypted; quarterly restore test.
- **Incidents**: follow [RUNBOOKS.md](RUNBOOKS.md).
