# SCAPE progress

Updated: 2026-12-26

## Current refinement: version 0.3.0

- Added verified native scene backup that preserves the complete JSON scene document and original event history.
- Added native backup restore that rejects malformed schemas, duplicate JSON keys, symbolic/non-regular files, oversized files, broken audit chains and scene snapshot mismatches.
- Restore creates only a new scene ID and refuses to overwrite existing scene records.
- Added repository unit tests for audit-history preservation, tampered-backup rejection, symlink rejection, no-overwrite behaviour and scene restore conflicts.
- Added CLI integration coverage for backup, restore and comparison of the restored event-chain head hash.
- Added PowerShell installation, runtime wrapper, synthetic smoke-test and developer-verification scripts.
- Added deployment and backup/restore guides; updated local data and backup folder ignore rules.
- Extended the built-wheel CI smoke test to exercise native backup and restore.
- Updated package metadata to version 0.3.0.

## Previous completed version 0.2.2

- Added evidence-row CSV export with stable columns, round-trip-safe coordinates, metadata and timestamps.
- Added a shared 20 MiB byte bound to CSV imports and exports.
- Fixed Ruff TRY004 and retained actionable metadata validation details.
- The completed follow-up GitHub Actions run 51908746533 passed the wheel build, isolated install and smoke test, Ruff, pytest and bytecode compilation on Python 3.11, 3.12, 3.13, 3.14 and 3.15.

## Current verification

- Version 0.3.0 source and documentation updates have been pushed to the feature branch.
- GitHub Actions must confirm the new backup/restore tests and expanded package smoke test before this refinement can be considered validated.
- Windows PowerShell scripts have not been executed on a Windows runner in this environment. Run scripts/smoke-test.ps1 on the target Windows workstation before operational installation.
- The prior 0.2.2 workflow is green; it does not validate the new 0.3.0 code.

## Decisions and boundaries

- Keep the application local-first and CLI-based because spatial evidence data can be sensitive and no approved hosted environment is configured.
- Use the Python standard library at runtime, metres and a local Cartesian frame.
- The hash-linked audit history and native backup are tamper-evident consistency mechanisms, not signed, immutable, trusted-time stamped or legal chain-of-custody systems.
- The SVG is an XY plan-view projection, not an authenticated scene drawing or 3D reconstruction.
- Scene files are designed for one writer process. Atomic replacement does not prevent concurrent update conflicts.
- No real case data was added. No public API, external database or cloud upload service was introduced.

## Remaining blockers

- No approved hosting target, identity provider or operational evidence environment is configured. No public deployment was attempted.
- The connected GitHub actions do not expose tag creation. The backup-before-agent branch is an older initialization snapshot, not an exact snapshot of current main.
- Operational or evidentiary use still requires independent agency validation, calibrated survey procedures, access/backup controls and legal/procedural review.
