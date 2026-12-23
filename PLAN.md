# SCAPE implementation plan

## Definition of done

- [x] Project purpose inferred and constrained to local spatial documentation of crime-scene evidence locations.
- [x] Python package and CLI have a supported Python version and reproducible installation metadata.
- [x] Scene and evidence inputs validate identifiers, timestamps, finite coordinates, units and metadata size.
- [x] Scene creation and evidence recording persist locally without silently overwriting an existing scene.
- [x] Spatial summaries calculate 3D centroid, bounds, extents and bounded pairwise distances.
- [x] Audit history is hash-linked and its reconstruction is checked against the persisted scene snapshot.
- [x] Unit and CLI tests cover normal flows, invalid input, duplicate data, integrity failures and large-scene limits (22 tests passed locally).
- [x] README documents features, setup, usage, configuration, architecture, deployment and troubleshooting.
- [x] CI checks Python 3.11, 3.12 and 3.13, Ruff, tests, bytecode compilation and package build.
- [x] CI completed successfully on GitHub for source commit f3fa6d136d8a52c90b111ea06afa209bca584658 (run 51228072806; all four jobs passed).
- [x] A clean GitHub Actions checkout installed the package, ran the test matrix and built the distribution. A fresh isolated wheel installation and CLI workflow smoke test also passed locally.
- [x] Security and data-handling limitations are documented; no operational data is added.
- [ ] A backup tag and release tag have been pushed; the connected GitHub actions do not expose tag creation. The backup branch exists and points to the original commit.
- [ ] Production deployment has been performed; no approved hosting or operational evidence environment is configured, and public hosting is inappropriate for sensitive scene data.

## Milestones

1. **Inspect and preserve**: verify repository access, record the starting commit and create a backup checkpoint.
2. **Core implementation**: build validated models, deterministic geometry, local persistence and the CLI.
3. **Verification**: add tests for normal flows, invalid input, persistence integrity and scaling boundaries; build a package.
4. **Operations and governance**: add CI, configuration examples, security guidance, architecture and evidence-handling documentation.
5. **Release readiness**: verify GitHub CI, fresh-checkout setup and approved deployment controls before tagging a release.

## Design decisions

- Keep SCAPE CLI-first and local-first. Do not add a public API, remote database or cloud upload path without an explicit security and hosting requirement.
- Use metres and a local Cartesian frame to avoid ambiguous units; conversions and survey registration remain the operator's responsibility.
- Use the Python standard library at runtime to reduce supply-chain and installation risk.
- Treat the event hash chain as tamper-evident only, not signed or legally authoritative.
- Cap all-pairs output at 200 points to avoid unbounded quadratic output growth.
