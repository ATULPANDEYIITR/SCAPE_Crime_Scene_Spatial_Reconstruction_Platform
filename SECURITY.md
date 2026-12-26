# Security policy

## Scope

SCAPE is a local-first desktop and command-line tool. The optional Tkinter desktop interface runs in-process and does not open a network listener. SCAPE has no authentication service, cloud storage integration or external runtime dependency. Its local scene files, exports and backups may still contain sensitive investigative information.

## Handling sensitive data

- Use only synthetic data in public issues, pull requests, demonstrations and CI.
- Do not commit case records, evidence photographs, personal information, access tokens or agency-sensitive details.
- Store operational data only on an agency-approved encrypted and access-controlled volume.
- Keep scene files and exports outside the repository. The default data/, exports/ and backups/ paths are ignored by Git.
- Restrict access, retention, backup and transfer according to the applicable agency procedure.
- Treat CSV exports and native JSON backups as plaintext sensitive records. Store and transmit them only through approved channels.
- Restore native backups into an empty test or recovery directory first. Do not overwrite an existing scene.

## Reporting a vulnerability

Do not publish a vulnerability report that includes real case data, credentials or exploitable details. Use GitHub's private vulnerability reporting facility for this repository when enabled. Otherwise, contact the repository owner through an appropriate private channel. Include the affected version, reproduction steps using synthetic data, expected impact and a suggested mitigation.

## Security boundaries and limitations

The SHA-256 event history detects edits that do not preserve the chain and verifies the saved scene snapshot against that history. The native backup and restore workflow checks consistency and refuses to overwrite existing scene IDs. Neither is signed, anchored in a trusted external system, write-once storage, a secure timestamping system or legal chain-of-custody evidence. A person able to rewrite the whole local file can replace the events and recompute the hashes. SCAPE does not encrypt scene files or backups itself; rely on operating-system permissions and approved encrypted storage. Validate access controls and forensic procedures independently before operational use.
