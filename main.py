"""Compatibility entry point for running SCAPE from a source checkout."""

from scape.cli import main


if __name__ == "__main__":
    raise SystemExit(main())
