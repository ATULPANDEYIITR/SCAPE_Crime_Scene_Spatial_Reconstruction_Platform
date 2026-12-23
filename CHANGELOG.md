# Changelog

All notable project changes are recorded here.

## [0.2.1] - 2026-12-23

### Security
- Freeze metadata recursively after validation and return detached copies from evidence models.
- Reject duplicate JSON keys consistently in CLI metadata, CSV metadata and stored scene files.
- Limit metadata nesting and read scene files through a bounded, regular-file-only stream.
- Reject non-regular scene paths and avoid following symbolic links where the platform supports no-follow file opens.

### CI
- Test Python 3.11 through 3.15.
- Pin checkout and Python setup actions to verified immutable release commits.
- Install and smoke-test the built wheel in an isolated environment.

## [0.2.0] - 2026-12-23

### Added
- Strict CSV import for surveyed evidence locations, with full-file validation and one atomic persistence update.
- Self-contained SVG top-down XY plan views with coordinate ticks and Z-value marker tooltips.
- Atomic JSON/SVG exports that refuse to overwrite existing files.

### Improved
- Coordinate numeric range and scene evidence-count limits.
- Scene-document size limits, duplicate JSON-key rejection, symbolic-file checks and stricter audit event validation.
- Geometry output consistency for empty scenes.
- Expanded tests for CSV parsing, all-or-nothing imports, SVG escaping, export safety and malformed storage documents.

## [0.1.0] - 2026-12-23

### Added
- Local-first CLI for creating scenes and recording evidence-location coordinates.
- Validated 3D point, scene and evidence data models.
- Centroid, axis-aligned bounds, extents and capped pairwise-distance calculations.
- Atomic JSON persistence and a hash-linked event history checked against the stored scene snapshot.
- JSON inspection and reconstruction exports.
- Unit and CLI tests, packaging metadata, continuous integration, security guidance and operating documentation.

### Security and scope
- No runtime third-party dependencies or network service.
- Explicit limits describing what the application does not establish for forensic authenticity or chain of custody.
