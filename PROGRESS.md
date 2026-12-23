# SCAPE progress

Updated: 2026-12-23

## Current refinement: version 0.2.0

- Added strict CSV survey import with UTF-8/BOM support, a documented schema, 20 MiB and 10,000-row limits, duplicate-ID checks and complete-file validation before persistence.
- Added atomic batch evidence persistence. A duplicate or invalid record rejects the batch without partially changing the scene.
- Added a self-contained SVG top-down XY plan view with numeric coordinate ticks, escaped labels, accessible title/description, XML control-character filtering and Z-coordinate marker tooltips.
- Added atomic JSON/SVG export creation that refuses to overwrite an existing path.
- Strengthened models with a plus/minus 1,000,000,000 metre numeric bound and a 10,000-evidence-item scene limit.
- Hardened storage against duplicate JSON keys, symbolic scene files, oversized scene documents and malformed event records.
- Reworked batch persistence and audit replay to construct the final scene once, avoiding repeated tuple copies as the survey grows.
- Added a 1,000-point batch import and integrity-replay test.
- Updated package version to 0.2.0 and refreshed README, architecture, evidence-handling, changelog and implementation plan.

## Latest commits

- 4945a61b5054e6cb20a472ceb493ed108db01a8d - feat: add survey CSV import and SVG plan views
- d5ce5f5600493c194b4f0c1c32dc627378e18e58 - style: clarify SVG string assembly
- 4d904774b16f746c94761d14806991dacf383b1d - style: simplify SVG string call arguments
- b31295744751850af663c65e724b22afe082670f - perf: build scene batches and audit replay in linear time
- 969de1243f45be200ee65abe918f28edebf87006 - style: remove unused scene-limit import
- c934ae21198b5187a90892aba60788df81a7b05d - fix: handle malformed CSV headers and duplicate batch IDs

## Final verification status

- GitHub Actions run 51231323880 for source commit c934ae21198b5187a90892aba60788df81a7b05d completed successfully.
- Python 3.11: Ruff passed, 46 tests passed, bytecode compilation passed.
- Python 3.12: Ruff passed, 46 tests passed, bytecode compilation passed.
- Python 3.13: Ruff passed, 46 tests passed, bytecode compilation passed.
- Package build: wheel and source distribution build passed.
- GitHub Actions checked out the repository and installed the package from the clean checkout.
- Previous 0.1.0 baseline run 51228072806 also passed all four jobs.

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
