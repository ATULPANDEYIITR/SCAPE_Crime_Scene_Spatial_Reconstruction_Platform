"""Validated data models for scenes and documented evidence locations."""

from __future__ import annotations

import json
import math
import re
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import UTC, datetime
from types import MappingProxyType
from typing import Any

_ID_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$")
MAX_METADATA_BYTES = 16_384
MAX_METADATA_DEPTH = 32
MAX_SCENE_EVIDENCE_ITEMS = 10_000
MAX_ABS_COORDINATE_M = 1_000_000_000.0


def _normalize_json_value(value: Any, depth: int = 0) -> Any:
    """Copy and validate a JSON value, requiring string object keys and bounded nesting."""
    if depth > MAX_METADATA_DEPTH:
        raise ValueError(f"metadata nesting must not exceed {MAX_METADATA_DEPTH} levels.")
    if isinstance(value, Mapping):
        normalized: dict[str, Any] = {}
        for key, child in value.items():
            if not isinstance(key, str):
                raise TypeError("metadata object keys must be strings.")
            normalized[key] = _normalize_json_value(child, depth + 1)
        return normalized
    if isinstance(value, (list, tuple)):
        return [_normalize_json_value(child, depth + 1) for child in value]
    if value is None or isinstance(value, (str, bool, int)):
        return value
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError("metadata numbers must be finite.")
        return value
    raise TypeError("metadata values must use JSON-compatible types.")


def _freeze_json(value: Any) -> Any:
    """Recursively freeze normalized dictionaries and arrays."""
    if isinstance(value, dict):
        return MappingProxyType({key: _freeze_json(child) for key, child in value.items()})
    if isinstance(value, list):
        return tuple(_freeze_json(child) for child in value)
    return value


def _thaw_json(value: Any) -> Any:
    """Return a detached JSON-compatible copy of a frozen metadata value."""
    if isinstance(value, Mapping):
        return {key: _thaw_json(child) for key, child in value.items()}
    if isinstance(value, tuple):
        return [_thaw_json(child) for child in value]
    return value


def utc_now() -> str:
    """Return an ISO-8601 UTC timestamp."""
    return datetime.now(UTC).isoformat()


def _validate_id(value: str, field_name: str) -> None:
    if not isinstance(value, str) or not _ID_PATTERN.fullmatch(value):
        raise ValueError(
            f"{field_name} must be 1-64 characters and contain only letters, numbers, '_' or '-'."
        )


def _validate_timestamp(value: str, field_name: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name} must be a timezone-aware ISO-8601 timestamp.")
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(f"{field_name} must be a valid ISO-8601 timestamp.") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field_name} must include a timezone.")


@dataclass(frozen=True, slots=True)
class Point3D:
    """A point in a scene's local Cartesian coordinate frame, measured in metres."""

    x: float
    y: float
    z: float

    def __post_init__(self) -> None:
        for axis in ("x", "y", "z"):
            value = getattr(self, axis)
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise TypeError(f"Coordinate {axis} must be a number.")
            try:
                normalized = float(value)
            except (OverflowError, ValueError) as exc:
                raise ValueError(f"Coordinate {axis} is outside the supported numeric range.") from exc
            if not math.isfinite(normalized):
                raise ValueError(f"Coordinate {axis} must be finite.")
            if abs(normalized) > MAX_ABS_COORDINATE_M:
                raise ValueError(
                    f"Coordinate {axis} exceeds the {MAX_ABS_COORDINATE_M:g} metre safety limit."
                )
            object.__setattr__(self, axis, normalized)

    def to_dict(self) -> dict[str, float]:
        return {"x": self.x, "y": self.y, "z": self.z}

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> Point3D:
        if not isinstance(data, Mapping):
            raise TypeError("Position must be an object containing x, y and z.")
        try:
            return cls(x=data["x"], y=data["y"], z=data["z"])
        except KeyError as exc:
            raise ValueError(f"Position is missing coordinate {exc.args[0]!r}.") from exc


@dataclass(frozen=True, slots=True)
class EvidenceItem:
    """A documented evidence location; this model does not establish legal custody."""

    item_id: str
    label: str
    category: str
    position: Point3D
    description: str = ""
    metadata: Mapping[str, Any] = field(default_factory=dict)
    recorded_at: str = field(default_factory=utc_now)

    def __post_init__(self) -> None:
        _validate_id(self.item_id, "item_id")
        for name, value, limit in (
            ("label", self.label, 120),
            ("category", self.category, 64),
            ("description", self.description, 2_000),
        ):
            if not isinstance(value, str) or not value.strip():
                if name == "description" and value == "":
                    continue
                raise ValueError(f"{name} must be a non-empty string.")
            if len(value) > limit:
                raise ValueError(f"{name} must be at most {limit} characters.")
        if not isinstance(self.position, Point3D):
            raise TypeError("position must be a Point3D instance.")
        if not isinstance(self.metadata, Mapping):
            raise TypeError("metadata must be a JSON object.")
        try:
            normalized_metadata = _normalize_json_value(self.metadata)
            encoded = json.dumps(
                normalized_metadata, ensure_ascii=False, allow_nan=False, separators=(",", ":")
            )
            encoded_size = len(encoded.encode("utf-8"))
        except (TypeError, ValueError, UnicodeError, RecursionError) as exc:
            raise ValueError(
                "metadata must contain bounded, finite JSON-compatible values with string keys "
                f"({exc})"
            ) from exc
        if encoded_size > MAX_METADATA_BYTES:
            raise ValueError(f"metadata must be no larger than {MAX_METADATA_BYTES} bytes.")
        object.__setattr__(self, "metadata", _freeze_json(normalized_metadata))
        _validate_timestamp(self.recorded_at, "recorded_at")

    def to_dict(self) -> dict[str, Any]:
        return {
            "item_id": self.item_id,
            "label": self.label,
            "category": self.category,
            "position": self.position.to_dict(),
            "description": self.description,
            "metadata": _thaw_json(self.metadata),
            "recorded_at": self.recorded_at,
        }

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> EvidenceItem:
        if not isinstance(data, Mapping):
            raise TypeError("Evidence item must be an object.")
        try:
            return cls(
                item_id=data["item_id"],
                label=data["label"],
                category=data["category"],
                position=Point3D.from_dict(data["position"]),
                description=data.get("description", ""),
                metadata=data.get("metadata", {}),
                recorded_at=data.get("recorded_at", utc_now()),
            )
        except KeyError as exc:
            raise ValueError(f"Evidence item is missing {exc.args[0]!r}.") from exc


@dataclass(frozen=True, slots=True)
class Scene:
    """A scene with an explicit local Cartesian reference frame and evidence points."""

    scene_id: str
    title: str
    created_at: str = field(default_factory=utc_now)
    units: str = "m"
    coordinate_frame: str = "local-cartesian"
    evidence: tuple[EvidenceItem, ...] = ()

    def __post_init__(self) -> None:
        _validate_id(self.scene_id, "scene_id")
        if not isinstance(self.title, str) or not self.title.strip() or len(self.title) > 160:
            raise ValueError("title must be a non-empty string of at most 160 characters.")
        if self.units != "m":
            raise ValueError("Only metres ('m') are supported. Convert measurements before entry.")
        if self.coordinate_frame != "local-cartesian":
            raise ValueError("coordinate_frame must be 'local-cartesian'.")
        _validate_timestamp(self.created_at, "created_at")
        evidence = tuple(self.evidence)
        if len(evidence) > MAX_SCENE_EVIDENCE_ITEMS:
            raise ValueError(
                f"A scene cannot contain more than {MAX_SCENE_EVIDENCE_ITEMS} evidence items."
            )
        if not all(isinstance(item, EvidenceItem) for item in evidence):
            raise ValueError("evidence must contain EvidenceItem instances only.")
        ids = [item.item_id for item in evidence]
        if len(ids) != len(set(ids)):
            raise ValueError("Evidence item IDs must be unique within a scene.")
        object.__setattr__(self, "evidence", evidence)

    def with_evidence(self, item: EvidenceItem) -> Scene:
        if not isinstance(item, EvidenceItem):
            raise TypeError("item must be an EvidenceItem instance.")
        if len(self.evidence) >= MAX_SCENE_EVIDENCE_ITEMS:
            raise ValueError(
                f"A scene cannot contain more than {MAX_SCENE_EVIDENCE_ITEMS} evidence items."
            )
        if any(existing.item_id == item.item_id for existing in self.evidence):
            raise ValueError(f"Evidence item {item.item_id!r} already exists in this scene.")
        return Scene(
            scene_id=self.scene_id,
            title=self.title,
            created_at=self.created_at,
            units=self.units,
            coordinate_frame=self.coordinate_frame,
            evidence=self.evidence + (item,),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "scene_id": self.scene_id,
            "title": self.title,
            "created_at": self.created_at,
            "units": self.units,
            "coordinate_frame": self.coordinate_frame,
            "evidence": [item.to_dict() for item in self.evidence],
        }

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> Scene:
        if not isinstance(data, Mapping):
            raise TypeError("Scene must be an object.")
        try:
            return cls(
                scene_id=data["scene_id"],
                title=data["title"],
                created_at=data["created_at"],
                units=data.get("units", "m"),
                coordinate_frame=data.get("coordinate_frame", "local-cartesian"),
                evidence=tuple(EvidenceItem.from_dict(item) for item in data.get("evidence", [])),
            )
        except KeyError as exc:
            raise ValueError(f"Scene is missing {exc.args[0]!r}.") from exc
