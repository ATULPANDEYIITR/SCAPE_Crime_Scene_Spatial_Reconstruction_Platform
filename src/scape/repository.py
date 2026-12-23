"""Local JSON persistence with atomic writes and a hash-linked audit history."""

from __future__ import annotations

import hashlib
import json
import os
import re
import tempfile
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from .models import EvidenceItem, Scene, utc_now

_ZERO_HASH = "0" * 64
_SCHEMA_VERSION = 1


class StoreError(RuntimeError):
    """Raised when scene data cannot be read, validated or safely persisted."""


def _canonical_json(value: Any) -> str:
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    )


def _event_hash(event: Mapping[str, Any]) -> str:
    body = {key: value for key, value in event.items() if key != "event_hash"}
    previous = str(body.get("previous_hash", ""))
    return hashlib.sha256((previous + _canonical_json(body)).encode("utf-8")).hexdigest()


class SceneRepository:
    """Persist one scene per JSON file under a caller-selected local directory."""

    def __init__(self, directory: str | Path) -> None:
        self.directory = Path(directory).expanduser()

    def _path(self, scene_id: str) -> Path:
        if not isinstance(scene_id, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}", scene_id):
            raise ValueError("Invalid scene ID.")
        return self.directory / f"{scene_id}.json"

    @staticmethod
    def _new_event(sequence: int, event_type: str, payload: dict[str, Any], previous: str) -> dict[str, Any]:
        event: dict[str, Any] = {
            "sequence": sequence,
            "event_type": event_type,
            "occurred_at": utc_now(),
            "payload": payload,
            "previous_hash": previous,
        }
        event["event_hash"] = _event_hash(event)
        return event

    @staticmethod
    def _verify_events(events: Any, stored_scene: Mapping[str, Any]) -> str:
        if not isinstance(events, list) or not events:
            raise StoreError("Audit history must contain at least the scene-creation event.")
        previous = _ZERO_HASH
        for expected_sequence, event in enumerate(events, start=1):
            if not isinstance(event, dict) or event.get("sequence") != expected_sequence:
                raise StoreError("Audit history sequence is invalid.")
            if event.get("previous_hash") != previous:
                raise StoreError("Audit history hash chain is broken.")
            if event.get("event_hash") != _event_hash(event):
                raise StoreError("Audit history integrity check failed.")
            previous = event["event_hash"]

        # Rebuild the complete scene from hashed events and compare it with the saved snapshot.
        try:
            first = events[0]
            if first.get("event_type") != "SCENE_CREATED":
                raise StoreError("Audit history must start with SCENE_CREATED.")
            initial_scene = first.get("payload", {}).get("scene")
            rebuilt = Scene.from_dict(initial_scene)
            for event in events[1:]:
                if event.get("event_type") != "EVIDENCE_RECORDED":
                    raise StoreError("Audit history contains an unsupported event type.")
                item_data = event.get("payload", {}).get("evidence")
                rebuilt = rebuilt.with_evidence(EvidenceItem.from_dict(item_data))
            if _canonical_json(rebuilt.to_dict()) != _canonical_json(dict(stored_scene)):
                raise StoreError("Stored scene does not match its audit history.")
        except StoreError:
            raise
        except (AttributeError, KeyError, TypeError, ValueError) as exc:
            raise StoreError(f"Audit history cannot rebuild the stored scene: {exc}") from exc
        return previous

    def _read_document(self, scene_id: str) -> dict[str, Any]:
        path = self._path(scene_id)
        try:
            document = json.loads(path.read_text(encoding="utf-8"))
        except FileNotFoundError as exc:
            raise StoreError(f"Scene {scene_id!r} does not exist.") from exc
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            raise StoreError(f"Cannot read scene {scene_id!r}: {exc}") from exc
        if not isinstance(document, dict) or document.get("schema_version") != _SCHEMA_VERSION:
            raise StoreError("Unsupported or invalid scene document schema.")
        if not isinstance(document.get("scene"), dict):
            raise StoreError("Scene document is missing its scene object.")
        try:
            self._verify_events(document.get("audit_events"), document["scene"])
        except StoreError:
            raise
        except (TypeError, ValueError, KeyError) as exc:
            raise StoreError(f"Audit history is invalid: {exc}") from exc
        return document

    def _write_document(self, path: Path, document: dict[str, Any], *, create_only: bool = False) -> None:
        self.directory.mkdir(parents=True, exist_ok=True, mode=0o700)
        if create_only and path.exists():
            raise StoreError(f"Scene {path.stem!r} already exists.")
        temporary_name: str | None = None
        try:
            descriptor, temporary_name = tempfile.mkstemp(prefix=".scape-", suffix=".tmp", dir=self.directory)
            if hasattr(os, "fchmod"):
                os.fchmod(descriptor, 0o600)
            with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
                json.dump(document, stream, ensure_ascii=False, indent=2, allow_nan=False)
                stream.write("\n")
                stream.flush()
                os.fsync(stream.fileno())
            if create_only:
                try:
                    # Hard-link creation is atomic and fails rather than replacing an existing scene.
                    os.link(temporary_name, path)
                except FileExistsError as exc:
                    raise StoreError(f"Scene {path.stem!r} already exists.") from exc
                os.unlink(temporary_name)
            else:
                os.replace(temporary_name, path)
            temporary_name = None
        except StoreError:
            raise
        except (OSError, TypeError, ValueError) as exc:
            raise StoreError(f"Cannot persist scene {path.stem!r}: {exc}") from exc
        finally:
            if temporary_name is not None:
                try:
                    os.unlink(temporary_name)
                except FileNotFoundError:
                    pass

    def create_scene(self, scene: Scene) -> None:
        path = self._path(scene.scene_id)
        event = self._new_event(1, "SCENE_CREATED", {"scene": scene.to_dict()}, _ZERO_HASH)
        document = {"schema_version": _SCHEMA_VERSION, "scene": scene.to_dict(), "audit_events": [event]}
        self._write_document(path, document, create_only=True)

    def load_scene(self, scene_id: str) -> Scene:
        document = self._read_document(scene_id)
        try:
            return Scene.from_dict(document["scene"])
        except (TypeError, ValueError) as exc:
            raise StoreError(f"Scene {scene_id!r} contains invalid data: {exc}") from exc

    def add_evidence(self, scene_id: str, item: EvidenceItem) -> Scene:
        document = self._read_document(scene_id)
        try:
            scene = Scene.from_dict(document["scene"])
            updated = scene.with_evidence(item)
        except (TypeError, ValueError) as exc:
            raise StoreError(str(exc)) from exc
        events = document["audit_events"]
        previous = events[-1]["event_hash"] if events else _ZERO_HASH
        events.append(
            self._new_event(
                len(events) + 1,
                "EVIDENCE_RECORDED",
                {"evidence": item.to_dict()},
                previous,
            )
        )
        document["scene"] = updated.to_dict()
        self._write_document(self._path(scene_id), document)
        return updated

    def verify_integrity(self, scene_id: str) -> dict[str, Any]:
        document = self._read_document(scene_id)
        events = document["audit_events"]
        return {
            "valid": True,
            "scene_id": scene_id,
            "event_count": len(events),
            "head_hash": events[-1]["event_hash"] if events else _ZERO_HASH,
        }

    def list_scenes(self) -> list[dict[str, str]]:
        if not self.directory.exists():
            return []
        results: list[dict[str, str]] = []
        for path in sorted(self.directory.glob("*.json")):
            scene_id = path.stem
            scene = self.load_scene(scene_id)
            results.append({"scene_id": scene.scene_id, "title": scene.title})
        return results
