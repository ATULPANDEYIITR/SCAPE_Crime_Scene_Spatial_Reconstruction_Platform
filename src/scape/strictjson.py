"""Strict JSON helpers shared by CLI input, CSV metadata and scene files."""

from __future__ import annotations

import json
from typing import Any


class DuplicateJSONKeyError(ValueError):
    """Raised when a JSON object contains the same key more than once."""


def unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    """Build a JSON object while rejecting ambiguous duplicate keys."""
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise DuplicateJSONKeyError(f"Duplicate JSON key: {key!r}.")
        result[key] = value
    return result


def loads_json_object(value: str, *, field_name: str) -> dict[str, Any]:
    """Parse one JSON object and reject duplicate keys at every nesting level."""
    if not isinstance(value, str):
        raise TypeError(f"{field_name} must be supplied as text.")
    try:
        parsed = json.loads(value, object_pairs_hook=unique_object)
    except DuplicateJSONKeyError as exc:
        raise ValueError(f"{field_name} contains a duplicate JSON key: {exc}") from exc
    except (json.JSONDecodeError, RecursionError) as exc:
        raise ValueError(f"{field_name} must contain valid JSON.") from exc
    if not isinstance(parsed, dict):
        raise ValueError(f"{field_name} must be a JSON object.")
    return parsed
