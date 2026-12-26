# Data handling and forensic-use boundaries

## Before entering coordinates

Establish the measurement origin, axis direction, units, survey method and applicable reference frame through the responsible agency procedure. Record instrument identification, calibration status, operator, date/time, uncertainty and measurement method in the approved case record. SCAPE stores supplied coordinates and optional notes; it does not verify those external facts.

Coordinates are local Cartesian X/Y/Z values in metres and must fall within the application's numeric safety bound. Do not use this limit as a statement about measurement accuracy.

## CSV import and export

Bulk imports accept a narrow UTF-8 CSV structure with required item ID, label, category and X/Y/Z columns. Optional fields are description, JSON-object metadata and a timezone-aware recorded-at value. The importer rejects unknown columns, duplicate item IDs, invalid row widths, invalid values and unsupported metadata. It validates the entire file before persistence, then writes a valid batch in one atomic scene update.

CSV export writes the same evidence-row fields in a stable order, including metadata and recorded timestamps, so a scene's evidence rows can be transferred to another SCAPE scene. Scene title, scene ID, coordinate frame and the audit event history are not part of the CSV export; retain the original scene JSON when those details and the local audit history are required. CSV is plaintext and is not a signed or independently authenticated evidence package.

Use synthetic data during validation and avoid placing sensitive case details in a CSV unless the storage and handling process is approved. Export only to authorized destinations and do not commit scene data or exports to a public repository.

## Data protection

Scene IDs, labels, descriptions, metadata and exported plan views can reveal case details or sensitive locations. Metadata objects are normalized and recursively frozen in memory, and serializers return detached copies so application callers cannot mutate a validated evidence record through a nested reference. Duplicate JSON keys are rejected in CLI input, CSV metadata and saved scene files. Use synthetic data in development and CI. Keep real records out of the repository and public exports. Select a storage volume approved for the applicable data classification, with access restrictions, encryption, backup and retention controls. Exports are created with restrictive file permissions where supported and are not overwritten automatically.

## Integrity history

SCAPE records creation and evidence-entry events and links their canonical JSON representations with SHA-256 hashes. On verification, it checks the event structure, sequence, hash chain and that the scene snapshot can be rebuilt from those events. This can expose common accidental edits, but it is not proof of authorship or authenticity. An administrator with full file access can replace the events and recompute the chain. Preserve originals and use an independently controlled evidence-management system when a legal chain of custody or stronger immutability is required.

## Plan-view limitations

The SVG export is a top-down XY projection of entered coordinates. Z is shown in marker tooltips. It does not create a 3D mesh, infer surfaces, reconstruct photographs or establish measurements that were not supplied. Verify the coordinate frame, scale and original survey record independently.

## Review before operational use

Use a controlled validation dataset with known coordinates and expected outputs. Have calculations, units, edge cases, import procedures, output scale, backup/restore, access controls and operating procedures independently reviewed. Do not treat SCAPE output as a finding about a person, event, evidence authenticity or legal fact.
