"""Local JSON persistence with atomic writes and a verified event history."""

from __future__ import annotations

import hashlib
import json
import os
import re
import stat
import tempfile
from collections.abc import Iterable, Mapping
from datetime import datetime
from pathlib import Path
from typing import Any

from .fileio import write_new_text
from .models import EvidenceItem, Scene, utc_now
from .strictjson import unique_object

_ZERO_HASH = "0" * 64
_HASH_PATTERN = re.compile(r"^[0-9a-f]{64}$")
_SCHEMA_VERSION = 1
MAX_SCENE_FILE_BYTES = 64 * 1024 * 1024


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


def _validate_event_timestamp(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError:
        return False
    return parsed.tzinfo is not None and parsed.utcoffset() is not None


class SceneRepository:
    """Persist one scene per JSON file under a caller-selected local directory.

    The repository is designed for one writer process at a time. Atomic file
    replacement prevents partial JSON writes, but it is not a multi-writer lock.
    """

    def __init__(self, directory: str | Path) -> None:
        self.directory = Path(directory).expanduser()

    def _path(self, scene_id: str) -> Path:
        if not isinstance(scene_id, str) or not re.fullmatch(
            r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}", scene_id
        ):
            raise ValueError("Invalid scene ID.")
        return self.directory / f"{scene_id}.json"

    @staticmethod
    def _new_event(
        sequence: int, event_type: str, payload: dict[str, Any], previous: str
    ) -> dict[str, Any]:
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

        expected_keys = {
            "sequence",
            "event_type",
            "occurred_at",
            "payload",
            "previous_hash",
            "event_hash",
        }
        previous = _ZERO_HASH
        for expected_sequence, event in enumerate(events, start=1):
            if not isinstance(event, dict) or set(event) != expected_keys:
                raise StoreError("Audit event has an invalid structure.")
            if type(event.get("sequence")) is not int or event["sequence"] != expected_sequence:
                raise StoreError("Audit history sequence is invalid.")
            expected_type = "SCENE_CREATED" if expected_sequence == 1 else "EVIDENCE_RECORDED"
            if event.get("event_type") != expected_type:
                raise StoreError("Audit history contains an unsupported event type.")
            if not _validate_event_timestamp(event.get("occurred_at")):
                raise StoreError("Audit event timestamp is invalid.")
            if event.get("previous_hash") != previous:
                raise StoreError("Audit history hash chain is broken.")
            if not isinstance(event.get("event_hash"), str) or not _HASH_PATTERN.fullmatch(
                event["event_hash"]
            ):
                raise StoreError("Audit event hash has an invalid format.")
            if event["event_hash"] != _event_hash(event):
                raise StoreError("Audit history integrity check failed.")
            if not isinstance(event.get("payload"), dict):
                raise StoreError("Audit event payload must be an object.")
            expected_payload_key = "scene" if expected_sequence == 1 else "evidence"
            if set(event["payload"]) != {expected_payload_key}:
                raise StoreError("Audit event payload has an invalid structure.")
            previous = event["event_hash"]

        # Rebuild the complete scene from hashed events and compare it with the saved snapshot.
        try:
            initial_scene = Scene.from_dict(events[0]["payload"]["scene"])
            recorded_items = tuple(
                EvidenceItem.from_dict(event["payload"]["evidence"])
                for event in events[1:]
            )
            rebuilt = Scene(
                scene_id=initial_scene.scene_id,
                title=initial_scene.title,
                created_at=initial_scene.created_at,
                units=initial_scene.units,
                coordinate_frame=initial_scene.coordinate_frame,
                evidence=initial_scene.evidence + recorded_items,
            )
            if _canonical_json(rebuilt.to_dict()) != _canonical_json(dict(stored_scene)):
                raise StoreError("Stored scene does not match its audit history.")
        except StoreError:
            raise
        except (AttributeError, KeyError, TypeError, ValueError) as exc:
            raise StoreError(f"Audit history cannot rebuild the stored scene: {exc}") from exc
        return previous

    @classmethod
    def _validate_document(cls, document: Any) -> dict[str, Any]:
        if (
            not isinstance(document, dict)
            or type(document.get("schema_version")) is not int
            or document.get("schema_version") != _SCHEMA_VERSION
        ):
            raise StoreError("Unsupported or invalid scene document schema.")
        if set(document) != {"schema_version", "scene", "audit_events"}:
            raise StoreError("Scene document has an invalid structure.")
        if not isinstance(document.get("scene"), dict):
            raise StoreError("Scene document is missing its scene object.")
        try:
            cls._verify_events(document.get("audit_events"), document["scene"])
            Scene.from_dict(document["scene"])
        except StoreError:
            raise
        except (TypeError, ValueError, KeyError) as exc:
            raise StoreError(f"Scene document is invalid: {exc}") from exc
        return document

    @classmethod
    def _read_document_path(
        cls,
        path: Path,
        *,
        record_label: str,
        missing_message: str,
    ) -> dict[str, Any]:
        """Read and validate a bounded regular JSON file without following symlinks."""
        descriptor = -1
        try:
            if path.is_symlink():
                raise StoreError("Scene and backup files must not be symbolic links.")
            flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
            descriptor = os.open(path, flags)
            if not stat.S_ISREG(os.fstat(descriptor).st_mode):
                raise StoreError("Scene and backup records must be regular files.")
            with os.fdopen(descriptor, "rb") as stream:
                descriptor = -1
                payload = stream.read(MAX_SCENE_FILE_BYTES + 1)
            if len(payload) > MAX_SCENE_FILE_BYTES:
                raise StoreError(
                    f"Scene or backup file exceeds the {MAX_SCENE_FILE_BYTES}-byte safety limit."
                )
            document = json.loads(payload.decode("utf-8"), object_pairs_hook=unique_object)
        except FileNotFoundError as exc:
            raise StoreError(missing_message) from exc
        except StoreError:
            raise
        except RecursionError as exc:
            raise StoreError("Scene document nesting exceeds the supported parser depth.") from exc
        except (OSError, UnicodeError, ValueError) as exc:
            raise StoreError(f"Cannot read {record_label}: {exc}") from exc
        finally:
            if descriptor != -1:
                try:
                    os.close(descriptor)
                except OSError:
                    pass
        return cls._validate_document(document)

    def _read_document(self, scene_id: str) -> dict[str, Any]:
        return self._read_document_path(
            self._path(scene_id),
            record_label=f"scene {scene_id!r}",
            missing_message=f"Scene {scene_id!r} does not exist.",
        )

    def _write_document(
        self, path: Path, document: dict[str, Any], *, create_only: bool = False
    ) -> None:
        self.directory.mkdir(parents=True, exist_ok=True, mode=0o700)
        if create_only and path.exists():
            raise StoreError(f"Scene {path.stem!r} already exists.")
        temporary_name: str | None = None
        try:
            serialized = json.dumps(document, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
            if len(serialized.encode("utf-8")) > MAX_SCENE_FILE_BYTES:
                raise StoreError(
                    f"Scene file would exceed the {MAX_SCENE_FILE_BYTES}-byte safety limit."
                )
            descriptor, temporary_name = tempfile.mkstemp(
                prefix=".scape-", suffix=".tmp", dir=self.directory
            )
            if hasattr(os, "fchmod"):
                os.fchmod(descriptor, 0o600)
            with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
                stream.write(serialized)
                stream.flush()
                os.fsync(stream.fileno())
            if create_only:
                try:
                    os.link(temporary_name, path)
                except FileExistsError as exc:
                    raise StoreError(f"Scene {path.stem!r} already exists.") from exc
                os.unlink(temporary_name)
            else:
                if path.is_symlink():
                    raise StoreError("Scene files must not be symbolic links.")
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
        document = {
            "schema_version": _SCHEMA_VERSION,
            "scene": scene.to_dict(),
            "audit_events": [event],
        }
        self._write_document(path, document, create_only=True)

    def load_scene(self, scene_id: str) -> Scene:
        document = self._read_document(scene_id)
        try:
            return Scene.from_dict(document["scene"])
        except (TypeError, ValueError) as exc:
            raise StoreError(f"Scene {scene_id!r} contains invalid data: {exc}") from exc

    def add_evidence_batch(self, scene_id: str, items: Iterable[EvidenceItem]) -> Scene:
        """Append a batch as one atomic update, or persist none of it."""
        batch = tuple(items)
        if not batch:
            raise ValueError("At least one evidence item is required.")
        if not all(isinstance(item, EvidenceItem) for item in batch):
            raise TypeError("All imported records must be EvidenceItem instances.")

        document = self._read_document(scene_id)
        try:
            current_scene = Scene.from_dict(document["scene"])
            existing_ids = {item.item_id for item in current_scene.evidence}
            batch_ids: set[str] = set()
            for item in batch:
                if item.item_id in existing_ids or item.item_id in batch_ids:
                    raise StoreError(
                        f"Evidence item {item.item_id!r} already exists in this scene."
                    )
                batch_ids.add(item.item_id)
            updated = Scene(
                scene_id=current_scene.scene_id,
                title=current_scene.title,
                created_at=current_scene.created_at,
                units=current_scene.units,
                coordinate_frame=current_scene.coordinate_frame,
                evidence=current_scene.evidence + batch,
            )
        except (TypeError, ValueError) as exc:
            raise StoreError(str(exc)) from exc

        events = document["audit_events"]
        previous = events[-1]["event_hash"]
        for item in batch:
            event = self._new_event(
                len(events) + 1, "EVIDENCE_RECORDED", {"evidence": item.to_dict()}, previous
            )
            events.append(event)
            previous = event["event_hash"]

        document["scene"] = updated.to_dict()
        self._write_document(self._path(scene_id), document)
        return updated

    def add_evidence(self, scene_id: str, item: EvidenceItem) -> Scene:
        return self.add_evidence_batch(scene_id, (item,))

    def backup_scene(self, scene_id: str, destination: str | Path) -> Path:
        """Write a verified native scene document to a new backup file.

        This preserves the current scene snapshot and audit events. It does not
        create an independently signed or immutable evidence archive.
        """
        document = self._read_document(scene_id)
        serialized = json.dumps(document, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
        try:
            return write_new_text(destination, serialized)
        except OSError as exc:
            raise StoreError(f"Cannot create scene backup: {exc}") from exc

    def restore_scene(self, source: str | Path) -> Scene:
        """Restore a validated native scene backup without replacing an existing scene."""
        backup_path = Path(source).expanduser()
        document = self._read_document_path(
            backup_path,
            record_label=f"scene backup {backup_path}",
            missing_message=f"Scene backup {str(backup_path)!r} does not exist.",
        )
        try:
            scene = Scene.from_dict(document["scene"])
            target = self._path(scene.scene_id)
            self._write_document(target, document, create_only=True)
            return scene
        except StoreError:
            raise
        except (TypeError, ValueError) as exc:
            raise StoreError(f"Scene backup contains invalid data: {exc}") from exc

    def verify_integrity(self, scene_id: str) -> dict[str, Any]:
        document = self._read_document(scene_id)
        events = document["audit_events"]
        return {
            "valid": True,
            "scene_id": scene_id,
            "event_count": len(events),
            "head_hash": events[-1]["event_hash"],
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
