# SCAPE progress

Updated: 2026-12-26

## Current refinement: version 0.4.0

- Added an optional Tkinter desktop workspace using the existing validated SCAPE repository and domain functions.
- Desktop supports scene creation/selection, evidence entry, an evidence table, scene summary, centroid/bounds and a top-down XY projection.
- Desktop provides CSV import/export, integrity verification, JSON summary export, SVG export and native backup/restore actions.
- Added the scape-desktop package entry point and Windows run-desktop.ps1 wrapper.
- Added a hidden-window desktop functional self-test that creates a synthetic scene, adds a marker, checks the evidence table and verifies a backup/restore event-chain hash.
- CLI remains usable without Tkinter. Desktop support requires a Python build that includes Tcl/Tk.
- Updated README, deployment and architecture documentation for the optional desktop workspace.
- Version 0.4.0 CI validation is pending for the current branch head. The Windows job runs the desktop self-test in addition to the CLI recovery smoke test.

## Previous completed version 0.3.0

- Added verified native scene backup and restore, preserving the original scene snapshot and event history.
- Added PowerShell installation, CLI wrapper, synthetic backup/restore smoke test and development verification scripts.
- Added local deployment and backup/restore guides.
- GitHub Actions run 51912012701 passed all seven jobs on commit 33a6505be3d24da0fc04f08d275adbdedfe90606.
- Python 3.11, 3.12, 3.13, 3.14 and 3.15 each passed Ruff, all 63 tests and bytecode compilation.
- The 0.3.0 wheel build/install/recovery smoke test and Windows PowerShell install/recovery smoke test passed.

## Earlier completed version 0.2.2

- Added evidence-row CSV export with stable columns, round-trip-safe coordinates, metadata and timestamps.
- Added a shared 20 MiB byte bound to CSV imports and exports.
- Fixed Ruff TRY004 and retained actionable metadata validation details.
- GitHub Actions run 51908746533 passed the full Python 3.11-3.15 matrix and isolated package smoke test.

## Decisions and boundaries

- Keep the application local-first. The desktop interface runs in-process and does not start a network server.
- Use the Python standard library at runtime. The optional desktop experience requires Tkinter/Tcl-Tk.
- Use metres and a local Cartesian frame.
- The hash-linked audit history and native backup are tamper-evident consistency mechanisms, not signed, immutable, trusted-time stamped or legal chain-of-custody systems.
- The SVG and desktop canvas are XY plan-view projections, not authenticated 3D reconstructions.
- Scene files are designed for one writer process. Atomic replacement does not prevent concurrent update conflicts.
- No real case data was added. No remote database or cloud upload service was introduced.

## Remaining blockers

- The 0.4.0 workflow must pass before this version can be considered validated.
- No approved hosting target, identity provider or operational evidence environment is configured. No public deployment was attempted.
- No release tag has been created; the connected GitHub actions do not expose tag creation.
- Operational or evidentiary use still requires independent agency validation, calibrated survey procedures, access/backup controls and legal/procedural review.
