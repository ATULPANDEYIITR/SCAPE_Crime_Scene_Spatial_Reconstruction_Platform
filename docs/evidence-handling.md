# Data handling and forensic-use boundaries

## Before entering coordinates

Establish the measurement origin, axis direction, units, survey method and applicable reference frame through the responsible agency procedure. Record instrument identification, calibration status, operator, date/time, uncertainty and measurement method in the approved case record. SCAPE currently stores the entered coordinates and optional notes; it does not verify those external facts.

## Data protection

Scene IDs, labels, descriptions and metadata can reveal case details or sensitive locations. Use synthetic data in development and CI. Keep real records out of the repository and public exports. Select a storage volume approved for the applicable data classification, with access restrictions, encryption, backup and retention controls.

## Integrity history

SCAPE records creation and evidence-entry events and links their canonical JSON representations with SHA-256 hashes. On verification, it checks the chain and confirms that the scene snapshot can be rebuilt from those events. This can expose common accidental edits, but it is not proof of authorship or authenticity. An administrator with full file access can replace the events and recompute the chain. Preserve originals and use an independently controlled evidence-management system when a legal chain of custody or stronger immutability is required.

## Review before operational use

Use a controlled validation dataset with known coordinates and expected outputs. Have calculations, units, edge cases, backup/restore, access controls and operating procedures independently reviewed. Do not treat SCAPE output as a finding about a person, event, evidence authenticity or legal fact.
