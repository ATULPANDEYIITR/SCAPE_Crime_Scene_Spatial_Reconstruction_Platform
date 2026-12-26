# SCAPE progress

Updated: 2026-12-26

## Current refinement: version 0.2.2

- Added evidence-row CSV export with a stable column order that matches the existing importer.
- Export preserves coordinates with round-trip-safe float strings, recorded timestamps, descriptions and JSON metadata.
- Added a shared 20 MiB byte bound to CSV imports and exports so generated files remain eligible for re-import.
- Added CLI export-csv, using the existing atomic no-overwrite file output path.
- Added CSV unit tests for quoted labels, embedded newlines, Unicode and nested metadata, preserved timestamps, header-only empty scenes, byte limits and import/export round trips.
- Added CLI integration coverage for exporting a scene and importing its CSV into a second scene, including refusal to overwrite an existing export.
- Fixed the 0.2.1 Ruff blocker by using TypeError for JSON values whose top-level type is not an object; the CSV import layer wraps this in CsvImportError.
- Updated package metadata and user, architecture and data-handling documentation for version 0.2.2.

## CI findings and refinement

- The first PR workflow passed Ruff on all Python matrix jobs and passed the wheel build plus isolated CLI smoke test.
- Pytest exposed an existing error-message regression in metadata validation: the generic wrapper hid the more specific metadata-nesting limit message, causing the existing depth-boundary test to fail.
- Updated the metadata validation error to preserve the underlying validation reason while keeping a clear high-level message. The same existing test now checks the actionable nesting detail.
- The follow-up CI run must confirm the complete matrix after this refinement.

## Previous completed version 0.2.1

- Added recursive metadata normalization and freezing. Evidence-item metadata no longer retains mutable references to caller-owned nested dictionaries or lists; to_dict returns detached JSON-compatible copies.
- Added a 32-level metadata nesting bound, string-only object keys and strict duplicate-key rejection shared by CLI metadata, CSV metadata and saved scene files.
- Changed scene-file loading to open a regular file, use no-follow/non-blocking flags where supported and read at most the configured size limit plus one byte before parsing.
- Added regression tests for nested metadata mutation, duplicate JSON keys through CLI and CSV, metadata depth, bounded reads and FIFO rejection.
- Updated CI to Python 3.11-3.15, pinned actions/checkout v7.0.1 and actions/setup-python v7.1.0 to verified immutable commit SHAs, and added an isolated built-wheel end-to-end smoke test.

## Verification status

- The latest 0.2.1 workflow for commit caa542ee8a867af16b670938399f381fe3d40a8c built the package and passed the isolated wheel-install and CLI smoke-test job.
- All five Python matrix jobs stopped at Ruff with TRY004 in strictjson.py before pytest or bytecode compilation ran.
- The first 0.2.2 workflow resolved that Ruff failure, but exposed the metadata error-message regression described above. The follow-up run is pending.
- Local test execution was not available through the GitHub repository connection used for these changes.

## Decisions and boundaries

- Keep the application local-first and CLI-based because spatial evidence data can be sensitive and no approved hosted environment is configured.
- Use the Python standard library at runtime, metres and a local Cartesian frame.
- The hash-linked audit history is tamper-evident, not signed, immutable, trusted-time stamped or a legal chain-of-custody system.
- The SVG is an XY plan-view projection, not an authenticated scene drawing or 3D reconstruction.
- Scene files are designed for a single writer process. Atomic replacement does not prevent concurrent update conflicts.
- No real case data was added. No public API, external database or cloud upload service was introduced.

## Remaining blockers

- GitHub connector actions do not expose tag creation. The backup branch exists and points to the older initialization commit; the backup branch is not an exact snapshot of the current main revision.
- No approved hosting target or deployment credential is configured. No public deployment was attempted and no live URL is claimed.
- Operational or evidentiary use still requires independent agency validation, calibrated survey procedures, access/backup controls and legal/procedural review.
