import json
import os

import pytest

import scape.repository as repository_module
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
    repository.add_evidence("scene-1", _item("item-1"))
    with pytest.raises(StoreError, match="already exists"):
        repository.add_evidence("scene-1", _item("item-1"))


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


def test_batch_import_is_one_atomic_audit_update(tmp_path) -> None:
    repository = SceneRepository(tmp_path)
    repository.create_scene(Scene("scene-1", "Test scene"))
    items = (_item("item-1"), _item("item-2"))
    updated = repository.add_evidence_batch("scene-1", items)
    assert len(updated.evidence) == 2
    assert repository.verify_integrity("scene-1")["event_count"] == 3


def test_batch_import_rejects_duplicates_without_partial_write(tmp_path) -> None:
    repository = SceneRepository(tmp_path)
    repository.create_scene(Scene("scene-1", "Test scene"))
    repository.add_evidence("scene-1", _item("item-1"))
    with pytest.raises(StoreError, match="already exists"):
        repository.add_evidence_batch("scene-1", (_item("item-2"), _item("item-1")))
    loaded = repository.load_scene("scene-1")
    assert [item.item_id for item in loaded.evidence] == ["item-1"]
    assert repository.verify_integrity("scene-1")["event_count"] == 2


def test_duplicate_json_keys_are_rejected(tmp_path) -> None:
    repository = SceneRepository(tmp_path)
    path = tmp_path / "scene-1.json"
    path.write_text('{"schema_version":1,"schema_version":1}', encoding="utf-8")
    with pytest.raises(StoreError, match="Duplicate JSON key"):
        repository.verify_integrity("scene-1")


def test_symbolic_scene_file_is_rejected(tmp_path) -> None:
    repository = SceneRepository(tmp_path)
    actual = tmp_path / "actual.json"
    actual.write_text("{}", encoding="utf-8")
    link = tmp_path / "scene-1.json"
    try:
        link.symlink_to(actual)
    except (OSError, NotImplementedError):
        pytest.skip("Symbolic links are not available on this platform.")
    with pytest.raises(StoreError, match="symbolic links"):
        repository.load_scene("scene-1")


def test_batch_import_replays_large_survey_without_losing_records(tmp_path) -> None:
    repository = SceneRepository(tmp_path)
    repository.create_scene(Scene("scene-1", "Large survey"))
    items = tuple(
        EvidenceItem(
            f"item-{index}",
            f"Marker {index}",
            "marker",
            Point3D(float(index), float(index % 10), 0.0),
        )
        for index in range(1_000)
    )
    updated = repository.add_evidence_batch("scene-1", items)
    assert len(updated.evidence) == 1_000
    assert repository.verify_integrity("scene-1")["event_count"] == 1_001


def test_batch_import_rejects_duplicate_ids_within_the_batch(tmp_path) -> None:
    repository = SceneRepository(tmp_path)
    repository.create_scene(Scene("scene-1", "Test scene"))
    with pytest.raises(StoreError, match="already exists"):
        repository.add_evidence_batch("scene-1", (_item("item-1"), _item("item-1")))
    assert repository.load_scene("scene-1").evidence == ()
    assert repository.verify_integrity("scene-1")["event_count"] == 1


def test_scene_file_read_is_bounded(monkeypatch, tmp_path) -> None:
    monkeypatch.setattr(repository_module, "MAX_SCENE_FILE_BYTES", 8)
    path = tmp_path / "scene-1.json"
    path.write_bytes(b'{"schema_version":1}')
    with pytest.raises(StoreError, match="safety limit"):
        SceneRepository(tmp_path).load_scene("scene-1")


def test_non_regular_scene_input_is_rejected(tmp_path) -> None:
    if not hasattr(os, "mkfifo"):
        pytest.skip("FIFO files are not supported on this platform.")
    path = tmp_path / "scene-1.json"
    os.mkfifo(path)
    with pytest.raises(StoreError, match="regular files"):
        SceneRepository(tmp_path).load_scene("scene-1")


def test_backup_and_restore_preserve_audit_history(tmp_path) -> None:
    source = SceneRepository(tmp_path / "source")
    source.create_scene(Scene("scene-1", "Backup test"))
    source.add_evidence_batch("scene-1", (_item("item-1"), _item("item-2")))
    source_audit = source.verify_integrity("scene-1")

    backup = source.backup_scene("scene-1", tmp_path / "backups" / "scene-1-backup.json")
    restored = SceneRepository(tmp_path / "restored")
    scene = restored.restore_scene(backup)

    assert scene.to_dict() == source.load_scene("scene-1").to_dict()
    assert restored.verify_integrity("scene-1") == source_audit


def test_backup_refuses_to_overwrite_existing_file(tmp_path) -> None:
    repository = SceneRepository(tmp_path / "scenes")
    repository.create_scene(Scene("scene-1", "Backup test"))
    destination = tmp_path / "backup.json"
    destination.write_text("preserve this file", encoding="utf-8")

    with pytest.raises(StoreError, match="Refusing to overwrite"):
        repository.backup_scene("scene-1", destination)
    assert destination.read_text(encoding="utf-8") == "preserve this file"


def test_restore_rejects_tampered_backup_without_creating_scene(tmp_path) -> None:
    source = SceneRepository(tmp_path / "source")
    source.create_scene(Scene("scene-1", "Backup test"))
    backup = source.backup_scene("scene-1", tmp_path / "backup.json")
    document = json.loads(backup.read_text(encoding="utf-8"))
    document["scene"]["title"] = "Tampered"
    backup.write_text(json.dumps(document), encoding="utf-8")

    restored = SceneRepository(tmp_path / "restored")
    with pytest.raises(StoreError, match="integrity check failed|does not match"):
        restored.restore_scene(backup)
    assert restored.list_scenes() == []


def test_restore_refuses_to_replace_existing_scene(tmp_path) -> None:
    source = SceneRepository(tmp_path / "source")
    source.create_scene(Scene("scene-1", "Original"))
    backup = source.backup_scene("scene-1", tmp_path / "backup.json")

    restored = SceneRepository(tmp_path / "restored")
    restored.create_scene(Scene("scene-1", "Existing target"))
    with pytest.raises(StoreError, match="already exists"):
        restored.restore_scene(backup)
    assert restored.load_scene("scene-1").title == "Existing target"


def test_restore_rejects_symbolic_backup_file(tmp_path) -> None:
    source = SceneRepository(tmp_path / "source")
    source.create_scene(Scene("scene-1", "Backup test"))
    backup = source.backup_scene("scene-1", tmp_path / "backup.json")
    link = tmp_path / "backup-link.json"
    try:
        link.symlink_to(backup)
    except (OSError, NotImplementedError):
        pytest.skip("Symbolic links are not available on this platform.")

    with pytest.raises(StoreError, match="symbolic links"):
        SceneRepository(tmp_path / "restored").restore_scene(link)
