# Architecture

## Design

SCAPE is a local-first Python application with a CLI and an optional Tkinter desktop interface. The runtime has no third-party dependencies and performs no network operations. It persists one JSON document per scene and emits geometric summaries, CSV evidence-row exports, native JSON backups or SVG projections from coordinates entered by an operator.

## Components

1. **Models** (src/scape/models.py) validate scene IDs, timezone-aware timestamps, bounded finite 3D coordinates, units, evidence metadata, scene size and duplicate IDs. Metadata is normalized, depth-limited and recursively frozen.
2. **Strict JSON** (src/scape/strictjson.py) rejects duplicate object keys in CLI metadata and CSV metadata; the repository uses the same duplicate-key check for saved scene files and restored backups.
3. **Geometry** (src/scape/geometry.py) calculates Euclidean distances, centroid, axis-aligned bounds, extents and bounded pairwise distances.
4. **Repository** (src/scape/repository.py) stores versioned JSON documents, rejects duplicate JSON keys and symbolic scene files, applies file-size limits, writes updates through temporary files and atomic replacement, verifies the event chain against the persisted scene snapshot, and validates native backups before restore.
5. **CSV interoperability** (src/scape/csvio.py) validates complete UTF-8 survey imports and exports all evidence-row fields in a stable column order. Exported CSV can be imported into another scene; scene-level metadata and audit events remain in the native JSON format.
6. **Visualization** (src/scape/visualization.py) renders a self-contained SVG top-down XY projection with coordinate tick labels and Z values in marker tooltips.
7. **File output** (src/scape/fileio.py) creates new export files atomically and refuses to overwrite an existing path.
8. **CLI** (src/scape/cli.py) exposes scene creation, evidence entry, CSV import/export, native backup/restore, inspection, reconstruction, SVG rendering, integrity verification and scene listing.
9. **Desktop workspace** (src/scape/desktop.py) presents the same repository and validation workflows through Tkinter. It is optional and remains local-only; it does not create a network listener.

## Persistence format

Each scene file contains schema_version, scene and audit_events. A scene is reconstructed from one SCENE_CREATED event and zero or more EVIDENCE_RECORDED events. Each event hash covers canonical JSON and the preceding event hash. On read, the repository validates exact event fields, sequence numbers, timezone-aware timestamps, event types, hash formats and links, then rebuilds the scene from events and compares it with the stored snapshot.

Native backup files preserve the same document structure, including the original event history. Backup creation validates the stored record before atomically creating a new file. Restore reads a bounded regular file, rejects duplicate JSON keys, validates the schema, verifies the event history against the scene snapshot and creates the destination scene only if its scene ID does not already exist. Restore does not regenerate the audit history.

Writes are atomic at the file level. The repository is intended for one operator process writing to a local directory; it does not implement multi-writer locking or network filesystem coordination. Individual writes are atomic, but simultaneous writers can still lose one another's updates.

## Geometry and visualization contract

Coordinates are finite numeric X/Y/Z values in metres in one named local Cartesian frame and are bounded to ±1,000,000,000 metres for numerical stability. SCAPE does not register coordinate systems, estimate a reference frame, calibrate instruments, calculate measurement uncertainty, process images, generate meshes or infer unobserved geometry. Pairwise-distance output is calculated only for scenes with at most 200 points. The SVG is a top-down XY projection; it preserves Z as a marker tooltip but does not represent a true 3D scene or surveyed drawing.

## Resource limits

- Up to 10,000 evidence points per scene.
- Up to 64 MiB per saved scene or native backup document.
- Up to 32 nested metadata levels and 16 KiB per evidence metadata object.
- Up to 20 MiB and 10,000 rows per CSV import; CSV exports are also limited to 20 MiB.
- Pairwise distance output only when a scene contains at most 200 points.
- SVG width 480-4,000 pixels and height 360-3,000 pixels.

## Deployment model

SCAPE is installed as a local Python package with CLI and optional Tkinter desktop entry points. Windows helper scripts create and use a project-local virtual environment, run the CLI or desktop workspace with an approved local data directory and exercise a synthetic backup/restore smoke test. GitHub Actions builds and installs the wheel in an isolated environment and tests Python 3.11-3.15. There is no network listener, multi-user service, public API or cloud deployment.

## Extension points

A future, separately validated adapter may add surveyed-file formats, instrument calibration metadata, coordinate transformations or a reviewed 3D viewer. Those capabilities are not implied by the current CLI and should not be added without explicit data formats, validation rules and forensic review requirements.
