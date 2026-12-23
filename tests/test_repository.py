import json

import pytest

from scape.models import EvidenceItem, Point3D, Scene
from scape.repository import SceneRepository, StoreError


def _item(item_id: str = "item-1") -> EvidenceItem:
    return EvidenceItem(item_id, "Marker A", "marker", Point3D(1, 2, 3))


def test_create_add_load_and_verify(tmp_path) -> None:
    repository = SceneRepository(tmp_path / "scenes")
    repository.create_scene(Scene("scene-1", "Test scene"))
    updated = repository.add_evidence("scene-1", _item())
    assert len(updated.evidence) == 1
    assert repository.load_scene("scene-1").evidence[0].item_id == "item-1"
    audit = repository.verify_integrity("scene-1")
    assert audit["valid"] is True
    assert audit["event_count"] == 2


def test_duplicate_scene_and_evidence_are_rejected(tmp_path) -> None:
    repository = SceneRepository(tmp_path)
    repository.create_scene(Scene("scene-1", "Test scene"))
    with pytest.raises(StoreError, match="already exists"):
        repository.create_scene(Scene("scene-1", "Duplicate"))
    repository.add_evidence("scene-1", _item())
    with pytest.raises(StoreError, match="already exists"):
        repository.add_evidence("scene-1", _item())


def test_tampered_audit_event_is_detected(tmp_path) -> None:
    repository = SceneRepository(tmp_path)
    repository.create_scene(Scene("scene-1", "Test scene"))
    path = tmp_path / "scene-1.json"
    document = json.loads(path.read_text(encoding="utf-8"))
    document["audit_events"][0]["payload"]["scene"]["scene_id"] = "changed"
    path.write_text(json.dumps(document), encoding="utf-8")
    with pytest.raises(StoreError, match="integrity check failed"):
        repository.verify_integrity("scene-1")


def test_missing_scene_has_actionable_error(tmp_path) -> None:
    with pytest.raises(StoreError, match="does not exist"):
        SceneRepository(tmp_path).load_scene("unknown")


def test_list_scenes_is_sorted(tmp_path) -> None:
    repository = SceneRepository(tmp_path)
    repository.create_scene(Scene("scene-b", "B"))
    repository.create_scene(Scene("scene-a", "A"))
    assert [row["scene_id"] for row in repository.list_scenes()] == ["scene-a", "scene-b"]


def test_scene_identifier_rejects_path_traversal(tmp_path) -> None:
    with pytest.raises(ValueError, match="Invalid scene ID"):
        SceneRepository(tmp_path).load_scene("../outside")


def test_scene_snapshot_must_match_audit_history(tmp_path) -> None:
    repository = SceneRepository(tmp_path)
    repository.create_scene(Scene("scene-1", "Test scene"))
    repository.add_evidence("scene-1", _item())
    path = tmp_path / "scene-1.json"
    document = json.loads(path.read_text(encoding="utf-8"))
    document["scene"]["evidence"][0]["label"] = "Altered label"
    path.write_text(json.dumps(document), encoding="utf-8")
    with pytest.raises(StoreError, match="does not match its audit history"):
        repository.verify_integrity("scene-1")
