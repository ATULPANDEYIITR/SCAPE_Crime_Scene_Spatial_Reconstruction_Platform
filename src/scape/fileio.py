"""Safe local export helpers."""

from __future__ import annotations

import os
import tempfile
from pathlib import Path


def write_new_text(path: str | Path, content: str) -> Path:
    """Atomically create a new UTF-8 file without overwriting an existing path."""
    destination = Path(path).expanduser()
    parent = destination.parent
    parent.mkdir(parents=True, exist_ok=True)
    temporary_name: str | None = None
    try:
        descriptor, temporary_name = tempfile.mkstemp(
            prefix=".scape-export-", suffix=".tmp", dir=parent
        )
        if hasattr(os, "fchmod"):
            os.fchmod(descriptor, 0o600)
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        try:
            os.link(temporary_name, destination)
        except FileExistsError as exc:
            raise FileExistsError(
                f"Refusing to overwrite existing export: {destination}"
            ) from exc
        os.unlink(temporary_name)
        temporary_name = None
        return destination
    finally:
        if temporary_name is not None:
            try:
                os.unlink(temporary_name)
            except FileNotFoundError:
                pass
