# Native scene backup and restore

## What the backup contains

A SCAPE native backup is a copy of one validated scene JSON document. It preserves:

- Scene ID, title, creation timestamp, units and coordinate-frame identifier.
- Every evidence record, including coordinates, descriptions, metadata and recorded timestamps.
- The existing SHA-256-linked application event history.

CSV export is not a substitute for a native backup. CSV contains evidence-row fields only and does not preserve scene-level properties or the event history.

## Create a backup

Use a new output path:

~~~powershell
scape --data-dir "$env:LOCALAPPDATA\SCAPE\data\scenes" backup-scene --scene-id scene-001 --output "D:\ApprovedBackup\scene-001.scape-backup.json"
~~~

The command validates the stored scene and audit history before writing the backup. It creates a new file, uses restrictive file permissions where supported and refuses to overwrite an existing destination. The backup file is limited to the same 64 MiB maximum as a scene file.

## Restore a backup

Restore into a separate, empty data directory:

~~~powershell
scape --data-dir "D:\SCAPE-Restore-Test" restore-scene --input "D:\ApprovedBackup\scene-001.scape-backup.json"
~~~

The restore process rejects symbolic links and non-regular files where the platform exposes those checks, reads no more than the configured file-size limit, rejects duplicate JSON keys, validates the schema and audit event chain, and refuses to replace a scene with the same ID.

After restoration:

~~~powershell
scape --data-dir "D:\SCAPE-Restore-Test" verify --scene-id scene-001
scape --data-dir "D:\SCAPE-Restore-Test" inspect --scene-id scene-001
~~~

The restored scene and event history are preserved. Restore does not create a new scene-creation event or silently reset the event chain.

## Recovery procedure

1. Stop other writers and preserve the original data directory.
2. Make a separate copy of the backup file before testing restoration.
3. Restore into an empty directory, not over an existing scene store.
4. Verify every restored scene and compare event counts and head hashes with the backup command output or independently retained records.
5. Have the responsible operator review scene metadata and evidence records against the approved source record.
6. Only then follow the agency's process to designate a recovered data directory for use.

## Important integrity limitation

The event chain and backup validation detect corruption or edits that do not preserve the stored hash relationships. They do not prove who created the backup, when it was created by a trusted authority, or whether the backup was changed together with its hashes. There is no digital signature, external timestamp authority, immutable object store, write-once medium or legal chain-of-custody guarantee. Store independent copies under the agency's approved backup controls.
