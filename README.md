# SCAPE: Crime Scene Spatial Reconstruction Platform

SCAPE is a local-first Python command-line toolkit for recording surveyed evidence locations and producing reproducible 3D geometric summaries. It stores scene records as JSON files on the operator's workstation and uses only the Python standard library at runtime.

> **Forensic-use limitation:** SCAPE is a documentation and geometry aid, not a validated forensic instrument. It does not identify evidence, infer missing scene geometry, authenticate measurements, establish legal chain of custody, or determine admissibility. Results are only as reliable as the coordinates and procedures supplied by the operator. Follow applicable agency procedures and have outputs independently reviewed before operational or legal use.

## Features

- Create named scenes in a local Cartesian coordinate frame measured in metres.
- Record uniquely identified evidence-location points with descriptions and bounded JSON metadata.
- Validate identifiers, timestamps, coordinate values and metadata before storage.
- Calculate a 3D centroid, axis-aligned bounds, extents and pairwise distances for manageable scenes.
- Export a machine-readable reconstruction summary as JSON.
- Maintain an application event history with a SHA-256 hash link between events.
- Verify the stored event chain and write scene files atomically with restrictive file permissions where supported.
- Run offline after installation. No API key, cloud service, database server or external network connection is required.

## Requirements

- Python 3.11 or newer.
- Windows, macOS or Linux.
- Optional development tools: pytest and Ruff (see `requirements-dev.txt`).

## Installation

From the repository root:

```bash
python -m pip install .
```

For editable development installation:

```bash
python -m pip install -e .
python -m pip install -r requirements-dev.txt
```

You can also run directly from a source checkout with `python main.py` or `python -m scape` after setting `PYTHONPATH=src` (PowerShell: `$env:PYTHONPATH = "src"`).

## Quick start

The global `--data-dir` option goes before the subcommand. The default storage location is `./data/scenes`.

```bash
scape --data-dir ./data/scenes create-scene --scene-id scene-001 --title "Example scene"

scape --data-dir ./data/scenes add-evidence --scene-id scene-001 --item-id marker-001 --label "Evidence marker 1" --category marker --x 1.25 --y 2.50 --z 0.10 --description "Training example only"

scape --data-dir ./data/scenes inspect --scene-id scene-001
scape --data-dir ./data/scenes reconstruct --scene-id scene-001 --output ./exports/scene-001.json
scape --data-dir ./data/scenes verify --scene-id scene-001
scape --data-dir ./data/scenes list-scenes
```

Coordinates are local X, Y and Z values in metres. Establish and document the origin, axis orientation, measurement equipment, calibration, measurement uncertainty and operator procedure outside the application. SCAPE does not perform coordinate registration or convert coordinate systems.

The `--metadata` argument accepts a JSON object, for example `--metadata '{"source":"training","confidence_note":"not assessed"}'`. Do not put names, addresses, case identifiers or other sensitive information in metadata unless your agency has approved the storage location and handling process.

## Commands

| Command | Purpose |
| --- | --- |
| `create-scene` | Create an empty scene record. Existing scene IDs are not overwritten. |
| `add-evidence` | Add a uniquely identified evidence-location point. |
| `inspect` | Print the full scene record. |
| `reconstruct` | Calculate spatial statistics and print JSON or write it to `--output`. |
| `verify` | Check the scene's event hash chain. |
| `list-scenes` | List locally stored scenes. |

Use `scape --help` and `scape COMMAND --help` for all arguments. A command returns exit code `0` on success and `2` for invalid input or storage errors.

## Configuration

Set `SCAPE_DATA_DIR` to change the default storage directory. The application reads this environment variable directly; it does not automatically load `.env` files.

Example `.env` template:

```dotenv
SCAPE_DATA_DIR=./data/scenes
```

The `.env.example` file is a reference template, not a required runtime dependency. Keep actual environment files and scene data out of version control.

## Data model and output

Each scene is stored in one `<scene-id>.json` file with a schema version, scene metadata, evidence points and an event history. Event hashes are calculated over canonical JSON and linked to the preceding event. On verification, SCAPE checks that the saved scene can be rebuilt from the hashed events. This detects accidental or unsophisticated edits to the event chain, but it is **not a digital signature, trusted timestamp, write-once archive or legal chain-of-custody system**. A person who can rewrite the entire local file can recalculate its hashes. Back up and preserve original records under your agency's approved evidence-management procedures.

Reconstruction output contains the original point coordinates, point count, centroid, axis-aligned minimum and maximum bounds, extents, and pairwise distances when there are no more than 200 points. Pairwise distances are omitted above that threshold to prevent quadratic output growth. The application does not interpolate surfaces, generate meshes, reconstruct photographs, or infer unmeasured locations.

## Architecture

- `src/scape/models.py`: validated scene, evidence and point models.
- `src/scape/geometry.py`: deterministic 3D geometric calculations.
- `src/scape/repository.py`: local JSON persistence, atomic writes and event-chain verification.
- `src/scape/cli.py`: command parsing and JSON output.
- `tests/`: model, geometry, persistence and CLI tests.

The application deliberately has no network listener or hosted data plane. This keeps scene data local by default and avoids exposing sensitive location records through a public endpoint.

## Deployment and operations

Install the package on an agency-managed workstation or approved isolated environment using the Installation steps. Select a storage directory on an access-controlled, encrypted volume covered by the agency's backup and retention policy. Restrict access to the data directory, preserve original files, and export only to approved destinations. Test restore procedures before relying on backups. Do not deploy the tool as a public web service or put real case records into a public repository.

A release artifact can be built with `python -m pip install build` followed by `python -m build`. Continuous integration runs tests, static checks and package builds on supported Python versions. No cloud deployment is configured because the application is intentionally local-first and the repository contains no approved hosting or evidence-data environment.

## Development and verification

```bash
python -m pip install -e .
python -m pip install -r requirements-dev.txt
python -m pytest -q
ruff check .
python -m compileall -q src main.py tests
```

## Troubleshooting

- **`scape` is not recognized:** reinstall with `python -m pip install .`, or use `python -m scape` from an editable installation.
- **Scene already exists:** choose a new scene ID. SCAPE does not overwrite an existing scene on creation.
- **Scene does not exist:** check `--data-dir` and the exact scene ID used when it was created.
- **Invalid coordinate:** coordinates must be finite numeric values. Convert all measurements to metres before entry.
- **Audit verification fails:** stop editing the file. Preserve a copy of the original data and follow your agency's incident and evidence-preservation procedure.
- **Permission or disk errors:** use an approved writable data directory and check the storage volume's availability and capacity.

## Scope and responsibility

SCAPE provides reproducible calculations over supplied measurements. It does not replace crime-scene survey methods, calibrated instruments, validated forensic software, peer review, evidence packaging, chain-of-custody records, or legal and agency requirements. Validate the workflow with synthetic data before any consideration of operational use.
