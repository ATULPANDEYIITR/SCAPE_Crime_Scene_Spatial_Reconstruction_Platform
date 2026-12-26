# SCAPE implementation plan

## Definition of done

- [x] Project purpose is constrained to local spatial documentation of crime-scene evidence locations.
- [x] Python package and CLI support Python 3.11 or newer with reproducible installation metadata.
- [x] Evidence metadata is normalized, bounded, deeply frozen and returned as detached copies.
- [x] CLI, CSV and stored-scene JSON parsing reject duplicate object keys.
- [x] Scene and evidence inputs validate identifiers, timezone-aware timestamps, finite coordinates, units and metadata.
- [x] Scene creation and evidence recording persist locally without silently overwriting an existing scene.
- [x] Spatial summaries calculate 3D centroid, bounds, extents and bounded pairwise distances.
- [x] Audit history is hash-linked and its reconstruction is checked against the persisted scene snapshot.
- [x] JSON parsing rejects duplicate keys; audit records require valid structure, timestamps, sequences, event types and hashes.
- [x] Scene file reads are bounded and reject symbolic/non-regular files.
- [x] Scene file size, evidence count, CSV input and coordinate numeric ranges are bounded.
- [x] CSV import validates the complete file before one atomic update and rejects duplicate item IDs.
- [x] CSV export writes all evidence-row fields with stable columns and round-trip-safe coordinate formatting.
- [x] Native scene backup validates the source and preserves the complete scene document and event history.
- [x] Native restore validates a backup and refuses to overwrite an existing scene.
- [x] Batch persistence and audit replay construct the final scene once rather than copying a growing tuple for every point.
- [x] SVG plan views escape untrusted text, remove XML-illegal control characters, include coordinate ticks and retain Z values in marker tooltips.
- [x] JSON, CSV, native backup and SVG exports are atomic and refuse to overwrite existing paths.
- [x] Tests cover geometry, CSV parsing and round trips, backup/restore integrity, all-or-nothing imports, SVG escaping, persistence integrity, symbolic files, no-overwrite exports and a 1,000-point survey batch.
- [x] README, architecture, evidence-handling, deployment, backup/restore, changelog and progress documents describe the implemented workflows and limitations.
- [x] Version 0.2.2 CI passed Python 3.11 through 3.15, Ruff, tests, bytecode compilation, isolated wheel installation and CLI smoke test.
- [x] Version 0.3.0 CI run 51912012701 passed all seven jobs: five Python matrix jobs, isolated wheel build/recovery smoke test and Windows PowerShell install/recovery smoke test.
- [x] Windows PowerShell install and synthetic backup/restore scripts executed successfully on a GitHub-hosted Windows runner.
- [ ] Backup and release tags have not been created; the connected GitHub actions do not expose tag creation.
- [ ] Production deployment has not been performed. No approved hosting or operational evidence environment is configured, and public hosting is inappropriate for sensitive scene data.

## Milestones

1. **Inspect and preserve**: verify repository access, record the starting commit and preserve existing branches.
2. **Core implementation**: build validated models, deterministic geometry, local persistence and the CLI.
3. **Operations and governance**: add CI, configuration examples, security guidance, architecture and evidence-handling documentation.
4. **Workflow refinement**: add bulk CSV ingestion, plan-view exports, safer file handling and scalable batch processing.
5. **Data-integrity refinement**: make metadata immutable, reject duplicate JSON keys consistently and bound scene-file reads.
6. **Data interchange refinement**: export evidence rows to the documented CSV import format and verify round-trip behaviour.
7. **Recovery and deployment refinement**: add native backup/restore, local installation scripts, workstation deployment guidance and recovery smoke tests.
8. **Release readiness**: verify CI, clean-checkout installation, Windows script execution and approved operational controls before tagging a release.

## Design decisions

- Keep SCAPE CLI-first and local-first. Do not add a public API, remote database or cloud upload path without an explicit security and hosting requirement.
- Use metres and a local Cartesian frame; conversions, survey registration and instrument calibration remain the operator's responsibility.
- Use the Python standard library at runtime to reduce supply-chain and installation risk.
- Treat the event hash chain and native backup as tamper-evident consistency mechanisms only, not signed or legally authoritative records.
- Cap all-pairs output at 200 points to avoid unbounded quadratic output growth.
- CSV import is all-or-nothing. Unknown columns and invalid metadata are rejected.
- CSV export contains evidence-row fields only; keep the original scene JSON or native backup for scene metadata and audit events.
- Native restore preserves original event history and only creates a new scene ID in an empty store.
- SVG is a plan-view projection, not a 3D mesh or forensic reconstruction.
- The local repository supports one writer process at a time; it does not claim multi-writer coordination.
