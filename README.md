# SCAPE: Crime Scene Spatial Reconstruction Platform

SCAPE is a local-first Python application for recording surveyed evidence locations and producing reproducible geometric summaries. It includes a command-line interface and an optional Tkinter desktop workspace, stores scene records as local JSON files and uses only the Python standard library at runtime.

> **Forensic-use limitation:** SCAPE is a documentation and geometry aid, not a validated forensic instrument. It does not identify evidence, infer missing scene geometry, authenticate measurements, establish legal chain of custody, or determine admissibility. Results are only as reliable as the coordinates and procedures supplied by the operator. Follow applicable agency procedures and have outputs independently reviewed before operational or legal use.

## Features

- Create named scenes in a local Cartesian coordinate frame measured in metres.
- Record uniquely identified evidence-location points with descriptions and bounded JSON metadata.
- Normalize and deeply freeze metadata; reject duplicate JSON object keys in scene, CLI and CSV inputs.
- Bound scene-file reads and reject non-regular or symbolic scene files.
- Import multiple surveyed locations from a strict CSV format. All rows are validated before one atomic scene update.
- Export evidence rows to the same documented CSV format, preserving coordinates, descriptions, metadata and recorded timestamps for re-import.
- Generate a self-contained SVG top-down XY plan view, with numeric axes and Z-coordinate tooltips.
- Calculate a 3D centroid, axis-aligned bounds, extents and pairwise distances for manageable scenes.
- Export machine-readable reconstruction summaries as JSON.
- Maintain a SHA-256-linked application event history and verify its structure, chain and reconstructed scene snapshot.
- Back up complete native scene documents and restore them only after validating the schema and original audit history.
- Provide an optional Tkinter desktop workspace with scene management, evidence entry, XY plan preview, CSV exchange, integrity verification, summary export and native backup/restore.
- Provide Windows PowerShell installation, CLI and desktop launchers, and synthetic backup/restore smoke-test scripts.
- Refuse to overwrite existing export, backup or scene files.
- Run offline after installation. No API key, cloud service, database server or external network connection is required.

## Requirements

- Python 3.11 or newer. CI tests Python 3.11, 3.12, 3.13, 3.14 and 3.15.
- Windows, macOS or Linux.
- Optional desktop UI: a Python build that includes Tkinter/Tcl-Tk. The CLI does not require Tkinter.
- Optional development tools: pytest and Ruff (see requirements-dev.txt).

## Installation

From the repository root:

~~~bash
python -m pip install .
~~~

For editable development installation:

~~~bash
python -m pip install -e .
python -m pip install -r requirements-dev.txt
~~~

### Windows PowerShell

The repository includes a workstation installer and command wrapper:

~~~powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\scripts\install.ps1
.\scripts\run-scape.ps1 --help
~~~

The installer creates a project-local virtual environment and a default data directory under %LOCALAPPDATA%\SCAPE\data\scenes. Run the synthetic backup/restore smoke test after installation:

~~~powershell
.\scripts\smoke-test.ps1
~~~

See [Local deployment and operations](docs/deployment.md) for Windows, Linux and macOS instructions.

## Desktop workspace

Launch the optional local desktop application after installation:

~~~powershell
.\\scripts\\run-desktop.ps1
~~~

Or, from an activated Python environment:

~~~bash
scape-desktop
~~~

The desktop workspace provides scene creation and selection, evidence-point entry, an evidence table, centroid/bounds summary, a top-down XY preview, CSV import/export, JSON summary export, SVG export, integrity verification and native backup/restore. The desktop app calls the same validated local repository and file-writing functions as the CLI. It does not start a network listener or upload scene data.

The XY preview is a two-dimensional projection; it does not represent a true 3D reconstruction. The table retains X/Y/Z values. Use the native scene JSON or backup for the complete local event history.

Tkinter is part of Python's standard library but may be omitted from some Python distributions. The command-line interface remains available when Tkinter is unavailable. Check runtime support without opening a window using `scape-desktop --check`. Exercise the desktop widgets and a temporary synthetic scene/backup workflow using `scape-desktop --self-test`.

## Quick start

The global --data-dir option goes before the subcommand. The default storage location is ./data/scenes.

~~~bash
scape --data-dir ./data/scenes create-scene --scene-id scene-001 --title "Example scene"

scape --data-dir ./data/scenes add-evidence --scene-id scene-001 --item-id marker-001 --label "Evidence marker 1" --category marker --x 1.25 --y 2.50 --z 0.10 --description "Training example only"

scape --data-dir ./data/scenes inspect --scene-id scene-001
scape --data-dir ./data/scenes reconstruct --scene-id scene-001 --output ./exports/scene-001.json
scape --data-dir ./data/scenes render-svg --scene-id scene-001 --output ./exports/scene-001.svg
scape --data-dir ./data/scenes export-csv --scene-id scene-001 --output ./exports/scene-001.csv
scape --data-dir ./data/scenes verify --scene-id scene-001
scape --data-dir ./data/scenes list-scenes
~~~

Coordinates are local X, Y and Z values in metres. Establish and document the origin, axis orientation, measurement equipment, calibration, measurement uncertainty and operator procedure outside the application. SCAPE does not perform coordinate registration or convert coordinate systems. Coordinates are limited to ±1,000,000,000 metres for numeric stability; this is a software safety limit, not a survey accuracy statement.

The --metadata argument accepts a JSON object, for example --metadata '{"source":"training","confidence_note":"not assessed"}'. Metadata is limited to 16 KiB and 32 nested levels, requires string object keys and is immutable after validation. Duplicate keys are rejected. Do not put names, addresses, case identifiers or other sensitive information in metadata unless your agency has approved the storage location and handling process.

## CSV survey import and export

Use import-csv to add a batch of surveyed evidence locations:

~~~bash
scape --data-dir ./data/scenes import-csv --scene-id scene-001 --input ./survey/scene-001.csv
~~~

Use export-csv to create a new CSV containing all evidence rows in that scene:

~~~bash
scape --data-dir ./data/scenes export-csv --scene-id scene-001 --output ./exports/scene-001.csv
~~~

The CSV uses UTF-8 (a UTF-8 BOM is accepted on import). Header names are case-sensitive. Required columns are item_id,label,category,x,y,z. Optional columns are description,metadata,recorded_at. The exporter writes all nine columns in a stable order. Metadata is encoded as compact JSON. Coordinates are written using Python's round-trip-safe float representation. A CSV export contains evidence-row fields only; scene-level properties and the audit event history remain in the native scene JSON file.

Unknown or duplicate columns are rejected. The metadata cell, when supplied, must be a JSON object. The importer validates the complete file before writing. Duplicate IDs, invalid numbers, invalid metadata, wrong column counts and unsupported columns reject the entire import. A valid batch is appended to the scene in one atomic file update. CSV imports and exports are limited to 20 MiB; imports are also limited to 10,000 rows. Do not use a CSV file to bypass agency-approved measurement or evidence-recording procedures.

Example:

~~~csv
item_id,label,category,x,y,z,description,metadata,recorded_at
marker-001,Marker 1,marker,1.25,2.50,0.10,Training sample,"{""source"":""survey""}",2026-12-20T12:34:56+05:30
marker-002,Marker 2,marker,2.00,3.50,0.15,Training sample,"{""source"":""survey""}",2026-12-20T12:35:10+05:30
~~~

CSV files are plaintext and may contain sensitive locations or notes. Store and transfer them only through approved locations. Existing output paths are never overwritten; choose a new path for each export.

## Native backup and restore

A native backup preserves the complete scene JSON document, including scene metadata, evidence records and the existing audit event history. It is not equivalent to CSV export.

Create a backup at a new path:

~~~bash
scape --data-dir ./data/scenes backup-scene --scene-id scene-001 --output ./backups/scene-001.scape-backup.json
~~~

Restore the backup into an empty data directory:

~~~bash
scape --data-dir ./restored-scenes restore-scene --input ./backups/scene-001.scape-backup.json
scape --data-dir ./restored-scenes verify --scene-id scene-001
~~~

The restore operation checks the schema, duplicate JSON keys, file size, file type and complete event chain before writing. It refuses to overwrite an existing scene and preserves the original event hashes instead of creating a replacement event history. Restore to a separate directory first and compare the restored records with your approved source records.

The backup is plaintext JSON. It is not encrypted, signed, immutable or a legal chain-of-custody artifact. Store independent copies on separately controlled, approved backup storage. See [Native backup and restore](docs/backup-restore.md).

## SVG plan view

The render-svg command creates a self-contained SVG showing the supplied XY coordinates from above. Axis tick labels are in metres. Each marker's tooltip includes its item ID, label and X/Y/Z coordinates. The view is a visualization aid only; it is not a surveyed drawing, mesh, photo reconstruction or reconstruction of unmeasured geometry.

SVG dimensions can be set with --width (480-4000) and --height (360-3000). Example:

~~~bash
scape --data-dir ./data/scenes render-svg --scene-id scene-001 --output ./exports/scene-001.svg --width 1600 --height 1000
~~~

The SVG escapes scene and evidence text before embedding it. Existing output paths are never overwritten. Select a new output path for each export.

## Commands

| Command | Purpose |
| --- | --- |
| create-scene | Create an empty scene record. Existing scene IDs are not overwritten. |
| add-evidence | Add one uniquely identified evidence-location point. |
| import-csv | Validate and atomically import a CSV batch. |
| export-csv | Export all evidence rows to the documented CSV format. |
| backup-scene | Validate and back up a complete native scene document. |
| restore-scene | Validate and restore a native backup into an empty scene ID. |
| inspect | Print a scene and its evidence records. |
| reconstruct | Calculate spatial statistics and print JSON or write it to --output. |
| render-svg | Export a top-down XY plan view as SVG. |
| verify | Check the stored event history and scene snapshot. |
| list-scenes | List locally stored scenes. |
| scape-desktop | Open the optional local Tkinter desktop workspace. |

Use scape --help and scape COMMAND --help for all arguments. A command returns exit code 0 on success and 2 for invalid input or storage errors.

## Configuration

Set SCAPE_DATA_DIR to change the default storage directory. The application reads this environment variable directly; it does not automatically load .env files.

Example .env template:

~~~dotenv
SCAPE_DATA_DIR=./data/scenes
~~~

The .env.example file is a reference template, not a required runtime dependency. Keep actual environment files and scene data out of version control.

## Data model and output

Each scene is stored in one scene-ID JSON file with a schema version, scene metadata, evidence points and an event history. Event hashes are calculated over canonical JSON and linked to the preceding event. On verification, SCAPE checks the event structure, hash chain and that the saved scene can be rebuilt from the recorded events. Duplicate JSON object keys are rejected rather than silently accepted. Metadata is normalized, bounded to 32 nested levels, deeply frozen in evidence models, and returned as detached JSON-compatible copies.

The event history detects accidental or unsophisticated edits, but it is **not a digital signature, trusted timestamp, write-once archive or legal chain-of-custody system**. A person who can rewrite the entire local file can recalculate its hashes. Back up and preserve original records under your agency's approved evidence-management procedures.

A scene can contain up to 10,000 evidence points and a scene file is limited to 64 MiB. Pairwise distances are only calculated for scenes with no more than 200 points to prevent quadratic output growth. Centroid and bounds remain available above this threshold. The application does not interpolate surfaces, generate meshes, reconstruct photographs, or infer unmeasured locations.

Scene files are designed for one writer process at a time. Individual writes are atomic, but simultaneous writers are not coordinated and can overwrite one another's updates. Use a single operator process for each scene directory.

## Architecture

- src/scape/models.py: validated scene, evidence and point models with deeply immutable metadata.
- src/scape/strictjson.py: duplicate-key-safe JSON parsing for user input and stored records.
- src/scape/geometry.py: deterministic 3D geometric calculations.
- src/scape/repository.py: local JSON persistence, atomic writes, verified native backup/restore and event-chain verification.
- src/scape/csvio.py: strict CSV import and stable evidence-row export.
- src/scape/visualization.py: escaped, dependency-free SVG plan view.
- src/scape/fileio.py: atomic no-overwrite exports.
- src/scape/cli.py: command parsing and JSON output.
- src/scape/desktop.py: optional local Tkinter desktop workspace.
- scripts/: Windows install, run, synthetic smoke test and development verification helpers.
- tests/: model, geometry, CSV, SVG, persistence and CLI tests.

The application deliberately has no network listener or hosted data plane. This keeps scene data local by default and avoids exposing sensitive location records through a public endpoint.

## Deployment and operations

Install the package on an agency-managed workstation or approved isolated environment. Select a storage directory on an access-controlled, encrypted volume covered by the agency's backup and retention policy. Restrict access to the data directory, preserve original files, and export only to approved destinations. Test restore procedures before relying on backups. Do not deploy the tool as a public web service or put real case records into a public repository.

The Windows installer, CLI wrapper and desktop wrapper are in scripts/. The project CI runs lint, tests and bytecode compilation on Python 3.11-3.15, builds and smoke-tests the wheel, and checks desktop support on a Windows runner. No cloud deployment is configured because the application is intentionally local-first and the repository contains no approved hosting or evidence-data environment.

## Development and verification

~~~bash
python -m pip install -e .
python -m pip install -r requirements-dev.txt
python -m pytest -q
ruff check .
python -m compileall -q src main.py tests
~~~

On Windows, run scripts/verify.ps1 after installing the development requirements. Run scripts/smoke-test.ps1 after installing the application.

## Troubleshooting

- **scape is not recognized:** reinstall with python -m pip install ., or use the scripts/run-scape.ps1 wrapper on Windows.
- **Scene already exists:** choose a new scene ID. SCAPE does not overwrite an existing scene on creation or restore.
- **Duplicate item ID:** choose a new item ID or correct the CSV. CSV imports are all-or-nothing.
- **Invalid backup:** preserve the original backup file and verify its source; restore rejects invalid documents and broken audit histories.
- **Existing export or backup path:** choose a new destination. SCAPE deliberately refuses to overwrite files.
- **Scene does not exist:** check --data-dir and the exact scene ID used when it was created.
- **Invalid coordinate:** coordinates must be finite numeric values within the documented numeric bound. Convert all measurements to metres before entry.
- **Audit verification fails:** stop editing the file. Preserve a copy of the original data and follow your agency's incident and evidence-preservation procedure.
- **Permission or disk errors:** use an approved writable data directory and check the storage volume's availability and capacity.

## Scope and responsibility

SCAPE provides reproducible calculations over supplied measurements. It does not replace crime-scene survey methods, calibrated instruments, validated forensic software, peer review, evidence packaging, chain-of-custody records, or legal and agency requirements. Validate the workflow with synthetic data before any consideration of operational use.
