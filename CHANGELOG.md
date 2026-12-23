# Changelog

All notable project changes are recorded here.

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
