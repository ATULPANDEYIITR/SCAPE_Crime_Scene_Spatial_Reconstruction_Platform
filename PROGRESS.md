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
- Latest feature/performance commits:
  - 4945a61b5054e6cb20a472ceb493ed108db01a8d - feat: add survey CSV import and SVG plan views
  - d5ce5f5600493c194b4f0c1c32dc627378e18e58 - style: clarify SVG string assembly
  - 4d904774b16f746c94761d14806991dacf383b1d - style: simplify SVG string call arguments
  - b31295744751850af663c65e724b22afe082670f - perf: build scene batches and audit replay in linear time

## Verification state

- The 0.1.0 baseline was previously verified: 22 tests passed locally, compile passed, wheel build/isolated install passed, and GitHub Actions run 51228072806 passed Python 3.11, 3.12 and 3.13, Ruff, compilation and package build.
- 0.2.0 CI attempts exposed strict Ruff findings in SVG string construction. Those reported findings were corrected without disabling lint rules.
- CI run 51230883976 is for the latest feature/performance head b31295744751850af663c65e724b22afe082670f. It was queued at the last check; the package build and expanded test matrix have not yet been reported. Do not claim 0.2.0 CI passes until that run completes.
- The 0.2.0 expanded suite includes CSV, SVG, overwrite protection, malformed JSON, atomic batch, symbolic file and 1,000-point replay coverage.

## Previous completed baseline

- Verified GitHub access: admin and push permissions on public repository and default branch main.
- Original main commit: 12f5a4446498f6fa9d3b4b900d871dd0bf3e3122.
- Created and verified backup-before-agent branch at the original commit.
- Inspected original README, code, tests, requirements, tree, history, issues and pull requests. The project was a scaffold with print-only entry point, placeholder test, no dependencies, no CI and no substantive documentation.
- Implemented local CLI, validated 3D scene/evidence models, JSON persistence, atomic scene writes, SHA-256-linked event history, event replay/snapshot verification and geometric summaries.
- Previous source commits: 8b0aeeb1be498b1bdae71ae050a726cf4b495fc7 (core implementation), 42a02d40020946090531da362561c685777c864b (CI/docs), 7277ee16e3dea5052c8debe95041b0feaa03d374 (lint/type fixes), 4deae0651c62979e40f9eeaf6e2c6f2a030d4565 (import), f3fa6d136d8a52c90b111ea06afa209bca584658 (import order), d3505a45337a3034a6fbf27bb6299c3b192492d5 (progress).

## Decisions and boundaries

- Keep the application local-first and CLI-based because spatial evidence data can be sensitive and no approved hosted environment is configured.
- Use the Python standard library at runtime, metres and a local Cartesian frame.
- The hash-linked audit history is tamper-evident, not signed, immutable, trusted-time stamped or a legal chain-of-custody system.
- The SVG is an XY plan-view projection, not an authenticated scene drawing or 3D reconstruction.
- Scene files are designed for a single writer process. Atomic replacement does not prevent concurrent update conflicts.
- No real case data was added. No public API, external database or cloud upload service was introduced.

## Remaining blockers

- Await CI run 51230883976, inspect every job and fix genuine failures without weakening tests.
- GitHub connector actions do not expose tag creation. The backup branch exists and points to the original commit, but the requested backup-before-agent tag and release tag are not created.
- No approved hosting target or deployment credential is configured. No public deployment was attempted and no live URL is claimed.
- Operational or evidentiary use still requires independent agency validation, calibrated survey procedures, access/backup controls and legal/procedural review.
