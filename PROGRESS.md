# SCAPE progress

Updated: 2026-12-23

## Completed

- Repository access verified through the connected GitHub account: admin and push permissions on the default branch main.
- Original default-branch commit: 12f5a4446498f6fa9d3b4b900d871dd0bf3e3122 (Initialize project structure).
- Created backup-before-agent branch from the original main commit as a non-destructive checkpoint.
- Inspected all tracked source and test files, commit history, issues and pull requests. The starter contained a print-only main.py, no runtime dependencies, one placeholder test (assert True), and no CI workflow or substantive README.
- Published core implementation commit 8b0aeeb1be498b1bdae71ae050a726cf4b495fc7 to main: validated models, CLI, 3D geometric summaries, local JSON persistence, atomic writes and hash-linked event history.
- Replaced the placeholder test and added coverage for geometry, empty scenes, coordinate validation, duplicate records, persistence, event tampering, snapshot mismatch, path traversal and the CLI workflow.
- Local verification in the execution container: python -m compileall -q src main.py tests passed; python -m pytest -q passed (20 tests); editable installation and wheel build passed; fresh isolated wheel installation and create/record/verify/export smoke test passed.
- Published CI for Python 3.11, 3.12 and 3.13, package build, security guidance, architecture and data-handling docs, .env.example, updated .gitignore, PLAN.md and CHANGELOG.md.

## Decisions

- Keep the application local-first and CLI-based because the project handles spatial evidence records and no approved hosted environment or UI requirements are present.
- Use standard-library runtime code, local JSON files and metres in a local Cartesian coordinate frame.
- Do not claim forensic validation, evidence authenticity, legal chain of custody, trusted timestamps or a secure digital signature.
- Store no real case data in the repository or CI.

## Pending / blocked

- GitHub's connected actions do not provide a create-tag operation. The backup branch exists, but the requested backup-before-agent tag is not created.
- The execution container cannot resolve github.com, so a fresh clone is unavailable. Repository commits were published through the GitHub Git-data API with expected-head checks and no force updates.
- The connector cannot read branch protection (GitHub returned 403). Workflow runs can be checked through the repository Actions runs endpoint.
- Ruff is declared in development requirements and CI, but could not be installed locally because package-index DNS is unavailable. Compilation and tests passed locally.
- No hosting target or deployment credential is configured. No live URL is claimed; local deployment is documented.
- A release tag remains blocked by missing tag-creation capability and pending GitHub CI verification.

## Next steps

1. Verify the CI workflow run on GitHub after this commit.
2. Recheck the final default-branch tree and commit state.
3. Report unresolved checks without weakening tests.
