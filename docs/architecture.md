# Architecture

## Design

SCAPE is a local-first Python CLI. The runtime has no third-party dependencies and performs no network operations. It persists one JSON document per scene and emits deterministic geometric summaries from coordinates entered by an operator.

## Components

1. **Models** (src/scape/models.py) validate scene IDs, timestamps, finite 3D coordinates, units, evidence metadata and duplicate IDs.
2. **Geometry** (src/scape/geometry.py) calculates Euclidean distances, centroid, axis-aligned bounds, extents and bounded pairwise distances.
3. **Repository** (src/scape/repository.py) stores versioned JSON documents, writes updates through a temporary file and atomic replacement, and verifies an event hash chain against the persisted scene snapshot.
4. **CLI** (src/scape/cli.py) provides scene creation, evidence recording, inspection, reconstruction, integrity verification and scene listing.

## Persistence format

Each file contains schema_version, scene and audit_events. A scene is reconstructed from one SCENE_CREATED event and zero or more EVIDENCE_RECORDED events. Each event hash covers canonical JSON and the preceding event hash. On read, the repository validates the hash sequence, rebuilds the scene from events and compares the rebuilt scene with the stored snapshot.

Writes are atomic at the file level. The current repository is intended for a single operator process writing to a local directory; it does not implement multi-writer locking, network filesystem coordination, encryption, digital signatures, trusted timestamps or write-once retention.

## Geometry contract

Coordinates are finite numeric X/Y/Z values in metres in one named local Cartesian frame. SCAPE does not register coordinate systems, estimate a reference frame, calibrate instruments, calculate measurement uncertainty, process images, generate meshes or infer unobserved geometry. Pairwise-distance output is calculated only for scenes with at most 200 points; the centroid and bounds remain available above this limit.

## Extension points

A future, separately validated adapter may add surveyed-file import, instrument calibration metadata, coordinate transformations or a visualization layer. Those capabilities are not implied by the current CLI and should not be added without explicit data formats, validation rules and forensic review requirements.
