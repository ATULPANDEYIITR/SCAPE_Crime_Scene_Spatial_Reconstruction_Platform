# SCAPE progress

Updated: 2026-12-23

## Current refinement: version 0.2.1

- Added recursive metadata normalization and freezing. Evidence-item metadata no longer retains mutable references to caller-owned nested dictionaries or lists; to_dict returns detached JSON-compatible copies.
- Added a 32-level metadata nesting bound, string-only object keys and strict duplicate-key rejection shared by CLI metadata, CSV metadata and saved scene files.
- Changed scene-file loading to open a regular file, use no-follow/non-blocking flags where supported and read at most the configured size limit plus one byte before parsing.
- Added regression tests for nested metadata mutation, duplicate JSON keys through CLI and CSV, metadata depth, bounded reads and FIFO rejection.
- Updated CI to Python 3.11-3.15, pinned actions/checkout v7.0.1 and actions/setup-python v7.1.0 to verified immutable commit SHAs, and added an isolated built-wheel end-to-end smoke test.
- Updated the package version to 0.2.1 and refreshed README, architecture, evidence-handling, changelog and plan documentation.

## Previous completed version 0.2.0

- Added strict CSV survey import, atomic batch evidence persistence, SVG plan views and no-overwrite exports.
- Added scene-file size, evidence-count, coordinate and CSV limits.
- CI run 51231323880 passed the Python 3.11-3.13 matrix and package build for version 0.2.0.

## Current verification

- Source changes are committed in this refinement; the new CI matrix and wheel smoke test have not completed yet.
- Previous 0.2.0 CI run 51231323880 passed all four jobs.
- Previous 0.1.0 CI run 51228072806 passed all four jobs.
- Awaiting the new 0.2.1 CI result for Python 3.11-3.15 and the isolated package install/export smoke test.

## Decisions and boundaries

- Keep the application local-first and CLI-based because spatial evidence data can be sensitive and no approved hosted environment is configured.
- Use the Python standard library at runtime, metres and a local Cartesian frame.
- The hash-linked audit history is tamper-evident, not signed, immutable, trusted-time stamped or a legal chain-of-custody system.
- The SVG is an XY plan-view projection, not an authenticated scene drawing or 3D reconstruction.
- Scene files are designed for a single writer process. Atomic replacement does not prevent concurrent update conflicts.
- No real case data was added. No public API, external database or cloud upload service was introduced.

## Remaining blockers

- GitHub connector actions do not expose tag creation. The backup branch exists and points to the original commit, but the requested backup-before-agent tag and release tag are not created.
- No approved hosting target or deployment credential is configured. No public deployment was attempted and no live URL is claimed.
- Operational or evidentiary use still requires independent agency validation, calibrated survey procedures, access/backup controls and legal/procedural review.
