# SCAPE implementation plan

## Definition of done

- [x] Project purpose inferred and constrained to local spatial documentation of crime-scene evidence locations.
- [x] Python package and CLI have a supported Python version and reproducible installation metadata.
- [x] Scene and evidence inputs validate identifiers, timestamps, finite coordinates, units and metadata size.
- [x] Scene creation and evidence recording persist locally without silently overwriting an existing scene.
- [x] Spatial summaries calculate 3D centroid, bounds, extents and bounded pairwise distances.
- [x] Audit history is hash-linked and its reconstruction is checked against the persisted scene snapshot.
- [x] Unit and CLI tests cover normal flows, invalid input, duplicate data, integrity failures and large-scene limits.
- [x] README documents features, setup, usage, configuration, architecture, deployment and troubleshooting.
- [x] CI checks supported Python versions, style, tests, bytecode compilation and package build.
- [x] Security and data-handling limitations are documented; no operational data is added.
- [ ] CI has completed successfully on GitHub after the final push.
- [ ] Fresh clone validation from GitHub is complete; unavailable in this execution because the runtime cannot resolve github.com.
- [ ] A backup tag and release tag have been pushed; the connected GitHub actions do not expose tag creation.
- [ ] Production deployment has been performed; no approved hosting or operational evidence environment is configured, and public hosting is inappropriate for sensitive scene data.

## Milestones

1. **Inspect and preserve**: verify repository access, record the starting commit and create a backup checkpoint.
2. **Core implementation**: build validated models, deterministic geometry, local persistence and the CLI.
3. **Verification**: add tests for normal flows, invalid input, persistence integrity and scaling boundaries; build a package.
4. **Operations and governance**: add CI, configuration examples, security guidance, architecture and evidence-handling documentation.
5. **Release readiness**: verify GitHub CI, fresh-clone setup and approved deployment controls before tagging a release.

## Design decisions

- Keep SCAPE CLI-first and local-first. Do not add a public API, remote database or cloud upload path without an explicit security and hosting requirement.
- Use metres and a local Cartesian frame to avoid ambiguous units; conversions and survey registration remain the operator's responsibility.
- Use the Python standard library at runtime to reduce supply-chain and installation risk.
- Treat the event hash chain as tamper-evident only, not signed or legally authoritative.
- Cap all-pairs output at 200 points to avoid unbounded quadratic output growth.
