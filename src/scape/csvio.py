"""Strict CSV ingestion for surveyed evidence-location coordinates."""

from __future__ import annotations

import csv
import json
from pathlib import Path

from .models import EvidenceItem, Point3D

REQUIRED_COLUMNS = {"item_id", "label", "category", "x", "y", "z"}
OPTIONAL_COLUMNS = {"description", "metadata", "recorded_at"}
ALLOWED_COLUMNS = REQUIRED_COLUMNS | OPTIONAL_COLUMNS
MAX_CSV_BYTES = 20 * 1024 * 1024
MAX_CSV_ROWS = 10_000


class CsvImportError(ValueError):
    """Raised when a CSV file does not match the documented import format."""


def load_evidence_csv(path: str | Path) -> tuple[EvidenceItem, ...]:
    """Validate every CSV row before returning any records for persistence.

    Required columns: item_id,label,category,x,y,z
    Optional columns: description,metadata,recorded_at
    The metadata column, when present, must contain a JSON object.
    """
    source = Path(path).expanduser()
    try:
        if source.is_symlink():
            raise CsvImportError("CSV input must not be a symbolic link.")
        if source.stat().st_size > MAX_CSV_BYTES:
            raise CsvImportError(f"CSV file exceeds the {MAX_CSV_BYTES}-byte limit.")
        stream = source.open("r", encoding="utf-8-sig", newline="")
    except CsvImportError:
        raise
    except OSError as exc:
        raise CsvImportError(f"Cannot open CSV file: {exc}") from exc

    with stream:
        reader = csv.DictReader(stream, strict=True)
        try:
            headers = reader.fieldnames
        except UnicodeError as exc:
            raise CsvImportError("CSV input must be valid UTF-8 text.") from exc
        if not headers:
            raise CsvImportError("CSV file must contain a header row.")
        if len(headers) != len(set(headers)):
            raise CsvImportError("CSV header contains duplicate column names.")
        unknown = set(headers) - ALLOWED_COLUMNS
        missing = REQUIRED_COLUMNS - set(headers)
        if unknown:
            raise CsvImportError(f"CSV contains unsupported columns: {', '.join(sorted(unknown))}.")
        if missing:
            raise CsvImportError(f"CSV is missing required columns: {', '.join(sorted(missing))}.")

        records: list[EvidenceItem] = []
        try:
            for row_number, row in enumerate(reader, start=2):
                if row_number - 1 > MAX_CSV_ROWS:
                    raise CsvImportError(f"CSV exceeds the {MAX_CSV_ROWS}-row limit.")
                if None in row or any(value is None for value in row.values()):
                    raise CsvImportError(f"Row {row_number}: column count does not match the header.")
                metadata_text = (row.get("metadata") or "").strip() or "{}"
                try:
                    metadata = json.loads(metadata_text)
                except json.JSONDecodeError as exc:
                    raise CsvImportError(
                        f"Row {row_number}: metadata must contain valid JSON."
                    ) from exc
                if not isinstance(metadata, dict):
                    raise CsvImportError(f"Row {row_number}: metadata must be a JSON object.")

                try:
                    item = EvidenceItem(
                        item_id=row["item_id"].strip(),
                        label=row["label"].strip(),
                        category=row["category"].strip(),
                        position=Point3D(
                            float(row["x"].strip()),
                            float(row["y"].strip()),
                            float(row["z"].strip()),
                        ),
                        description=(row.get("description") or "").strip(),
                        metadata=metadata,
                        **(
                            {"recorded_at": row["recorded_at"].strip()}
                            if (row.get("recorded_at") or "").strip()
                            else {}
                        ),
                    )
                except (TypeError, ValueError, OverflowError) as exc:
                    raise CsvImportError(f"Row {row_number}: {exc}") from exc
                records.append(item)
        except csv.Error as exc:
            raise CsvImportError(f"Invalid CSV syntax: {exc}") from exc
        except UnicodeError as exc:
            raise CsvImportError("CSV input must be valid UTF-8 text.") from exc

    if not records:
        raise CsvImportError("CSV file contains no evidence rows.")
    ids = [item.item_id for item in records]
    if len(ids) != len(set(ids)):
        raise CsvImportError("CSV contains duplicate item_id values.")
    return tuple(records)
