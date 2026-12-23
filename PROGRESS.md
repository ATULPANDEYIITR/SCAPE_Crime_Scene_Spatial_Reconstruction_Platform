# SCAPE progress

Updated: 2026-12-23

## Current refinement

- Added strict CSV survey import with UTF-8 validation, a documented schema, 20 MiB and 10,000-row limits, duplicate-ID checks and complete-file validation before persistence.
- Added atomic batch evidence persistence. A duplicate or invalid record rejects the batch without partially changing the scene.
- Added self-contained SVG top-down XY plan views with numeric coordinate ticks, escaped labels, accessible title/description and Z-coordinate marker tooltips.
- Added atomic JSON/SVG export creation that refuses to overwrite an existing path.
- Strengthened models with a ±1,000,000,000 metre numeric bound and a 10,000-evidence-item scene limit.
- Hardened storage against duplicate JSON keys, symbolic scene files, oversized scene documents and malformed event records.
- Improved geometry output consistency for empty scenes.
- Expanded tests for CSV schema and encoding, import atomicity, SVG escaping and dimensions, storage integrity and no-overwrite exports.
- Updated package version to 0.2.0 and refreshed README, architecture, evidence-handling, changelog and implementation plan.
- CI for this refinement commit is pending. Do not claim the new features pass until the GitHub Actions run completes.

## Previous completed baseline

- Verified GitHub access: admin and push permissions on public repository and default branch main.
- Original main commit: 12f5a4446498f6fa9d3b4b900d871dd0bf3e3122.
- Created and verified backup-before-agent branch at the original commit.
- Inspected original README, code, tests, requirements, tree, history, issues and pull requests. The project was a scaffold with print-only entry point, placeholder test, no dependencies, no CI and no substantive documentation.
- Implemented the local CLI, validated 3D scene/evidence models, JSON persistence, atomic scene writes, SHA-256-linked event history, event replay/snapshot verification and geometric summaries.
- Previous local verification: 22 tests passed, compilation passed, wheel build and isolated install passed, and create/record/verify/export CLI smoke tests passed.
- Previous GitHub CI run 51228072806 passed Python 3.11, 3.12 and 3.13 matrix jobs, Ruff, compilation and package build for the 0.1.0 baseline.

## Important previous commits

- 8b0aeeb1be498b1bdae71ae050a726cf4b495fc7 - feat: implement local crime-scene spatial reconstruction
- 42a02d40020946090531da362561c685777c864b - ci: add verification pipeline and operational safeguards
- 7277ee16e3dea5052c8debe95041b0feaa03d374 - fix: resolve strict lint findings and clarify model type errors
- 4deae0651c62979e40f9eeaf6e2c6f2a030d4565 - style: modernize mapping import
- f3fa6d136d8a52c90b111ea06afa209bca584658 - style: align imports with Ruff ordering
- d3505a45337a3034a6fbf27bb6299c3b192492d5 - docs: record successful CI verification and release blockers

## Decisions and boundaries

- Keep the application local-first and CLI-based because spatial evidence data can be sensitive and no approved hosted environment is configured.
- Use the Python standard library at runtime, metres and a local Cartesian frame.
- The hash-linked audit history is tamper-evident, not signed, immutable, trusted-time stamped or a legal chain-of-custody system.
- The SVG is an XY plan-view projection, not an authenticated scene drawing or 3D reconstruction.
- Scene files are designed for a single writer process. Atomic replacement does not prevent concurrent update conflicts.
- No real case data was added. No public API, external database or cloud upload service was introduced.

## Remaining blockers

- Await GitHub Actions for the 0.2.0 refinement commit and fix any genuine failures without weakening tests.
- GitHub connector actions do not expose tag creation. The backup branch exists and points to the original commit, but the requested backup-before-agent tag and release tag are not created.
- No approved hosting target or deployment credential is configured. No public deployment was attempted and no live URL is claimed.
- Operational or evidentiary use still requires independent agency validation, calibrated survey procedures, access/backup controls and legal/procedural review.
