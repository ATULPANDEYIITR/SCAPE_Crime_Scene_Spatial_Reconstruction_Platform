# SCAPE implementation plan

## Definition of done

- [x] Project purpose is constrained to local spatial documentation of crime-scene evidence locations.
- [x] Python package and CLI support Python 3.11 or newer with reproducible installation metadata.
- [x] Scene and evidence inputs validate identifiers, timezone-aware timestamps, finite coordinates, units and metadata.
- [x] Scene creation and evidence recording persist locally without silently overwriting an existing scene.
- [x] Spatial summaries calculate 3D centroid, bounds, extents and bounded pairwise distances.
- [x] Audit history is hash-linked and its reconstruction is checked against the persisted scene snapshot.
- [x] JSON parsing rejects duplicate keys; audit records require valid structure, timestamps, sequences, event types and hashes.
- [x] Scene file size, evidence count, CSV input and coordinate numeric ranges are bounded.
- [x] CSV import validates the complete file before one atomic update.
- [x] SVG plan views escape user text, include coordinate ticks and retain Z values in marker tooltips.
- [x] JSON and SVG exports are atomic and refuse to overwrite existing paths.
- [x] Unit and CLI tests cover geometry, CSV, SVG escaping, invalid input, batch atomicity, persistence, integrity and export safety.
- [x] README, architecture, evidence-handling and changelog documents describe the implemented workflows and limitations.
- [x] Previous CI run 51228072806 passed Python 3.11, 3.12 and 3.13, Ruff, tests, compilation and package build for the 0.1.0 application.
- [ ] CI for the 0.2.0 refinement commit has completed successfully.
- [ ] Backup and release tags have been pushed; the connected GitHub actions do not expose tag creation. The backup branch exists and points to the original commit.
- [ ] Production deployment has been performed; no approved hosting or operational evidence environment is configured, and public hosting is inappropriate for sensitive scene data.

## Milestones

1. **Inspect and preserve**: verify repository access, record the starting commit and create a backup checkpoint.
2. **Core implementation**: build validated models, deterministic geometry, local persistence and the CLI.
3. **Operations and governance**: add CI, configuration examples, security guidance, architecture and evidence-handling documentation.
4. **Workflow refinement**: add bulk CSV ingestion, plan-view exports, safer file handling and stronger storage validation.
5. **Release readiness**: verify CI, clean-checkout setup and approved deployment controls before tagging a release.

## Design decisions

- Keep SCAPE CLI-first and local-first. Do not add a public API, remote database or cloud upload path without an explicit security and hosting requirement.
- Use metres and a local Cartesian frame; conversions, survey registration and instrument calibration remain the operator's responsibility.
- Use the Python standard library at runtime to reduce supply-chain and installation risk.
- Treat the event hash chain as tamper-evident only, not signed or legally authoritative.
- Cap all-pairs output at 200 points to avoid unbounded quadratic output growth.
- CSV import is all-or-nothing. Unknown columns and invalid metadata are rejected.
- SVG is a plan-view projection, not a 3D mesh or forensic reconstruction.
- The local repository supports one writer process at a time; it does not claim multi-writer coordination.
