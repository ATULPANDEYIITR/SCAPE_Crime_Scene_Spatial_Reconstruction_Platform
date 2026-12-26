import json

from scape.cli import main


def _create_scene(tmp_path, capsys) -> list[str]:
    common = ["--data-dir", str(tmp_path)]
    assert main(common + ["create-scene", "--scene-id", "scene-1", "--title", "Test scene"]) == 0
    capsys.readouterr()
    return common


def test_cli_scene_workflow(tmp_path, capsys) -> None:
    common = _create_scene(tmp_path, capsys)
    assert main(
        common
        + [
            "add-evidence",
            "--scene-id", "scene-1",
            "--item-id", "item-1",
            "--label", "Marker A",
            "--category", "marker",
            "--x", "1", "--y", "2", "--z", "3",
        ]
    ) == 0
    capsys.readouterr()
    assert main(common + ["verify", "--scene-id", "scene-1"]) == 0
    capsys.readouterr()
    assert main(common + ["reconstruct", "--scene-id", "scene-1"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["evidence_count"] == 1
    assert payload["geometry"]["centroid"] == {"x": 1.0, "y": 2.0, "z": 3.0}


def test_cli_invalid_metadata_returns_error(tmp_path, capsys) -> None:
    assert main(["--data-dir", str(tmp_path), "add-evidence", "--scene-id", "scene-1",
                 "--item-id", "item-1", "--label", "A", "--category", "marker",
                 "--x", "0", "--y", "0", "--z", "0", "--metadata", "[]"]) == 2
    assert "must be a JSON object" in capsys.readouterr().err


def test_cli_rejects_duplicate_json_metadata_keys(tmp_path, capsys) -> None:
    command = [
        "--data-dir", str(tmp_path), "add-evidence",
        "--scene-id", "scene-1", "--item-id", "item-1",
        "--label", "Marker A", "--category", "marker",
        "--x", "0", "--y", "0", "--z", "0",
        "--metadata", '{"source":"first","source":"second"}',
    ]
    assert main(command) == 2
    assert "duplicate JSON key" in capsys.readouterr().err


def test_cli_csv_import_then_svg_render(tmp_path, capsys) -> None:
    common = _create_scene(tmp_path, capsys)
    source = tmp_path / "survey.csv"
    source.write_text(
        "item_id,label,category,x,y,z\n"
        "item-1,Marker A,marker,1,2,0.2\n"
        "item-2,Marker B,marker,4,5,0.5\n",
        encoding="utf-8",
    )
    assert main(common + ["import-csv", "--scene-id", "scene-1", "--input", str(source)]) == 0
    imported = json.loads(capsys.readouterr().out)
    assert imported["imported_count"] == 2
    svg_path = tmp_path / "exports" / "scene.svg"
    command = common + ["render-svg", "--scene-id", "scene-1", "--output", str(svg_path)]
    assert main(command) == 0
    rendered = json.loads(capsys.readouterr().out)
    assert rendered["format"] == "svg"
    svg = svg_path.read_text(encoding="utf-8")
    assert "item-1" in svg and "item-2" in svg
    assert "Z=0.2 m" in svg
    assert main(command) == 2
    assert "Refusing to overwrite" in capsys.readouterr().err
    assert svg_path.read_text(encoding="utf-8") == svg


def test_cli_csv_failure_does_not_partially_import(tmp_path, capsys) -> None:
    common = _create_scene(tmp_path, capsys)
    source = tmp_path / "invalid.csv"
    source.write_text(
        "item_id,label,category,x,y,z\n"
        "item-1,Good,marker,1,2,3\n"
        "item-2,Bad,marker,nan,2,3\n",
        encoding="utf-8",
    )
    assert main(common + ["import-csv", "--scene-id", "scene-1", "--input", str(source)]) == 2
    assert "Row 3" in capsys.readouterr().err
    assert main(common + ["inspect", "--scene-id", "scene-1"]) == 0
    scene = json.loads(capsys.readouterr().out)
    assert scene["evidence"] == []


def test_cli_exports_refuse_to_overwrite_existing_files(tmp_path, capsys) -> None:
    common = _create_scene(tmp_path, capsys)
    output = tmp_path / "export.json"
    output.write_text("keep this file", encoding="utf-8")
    assert main(
        common + ["reconstruct", "--scene-id", "scene-1", "--output", str(output)]
    ) == 2
    assert "Refusing to overwrite" in capsys.readouterr().err
    assert output.read_text(encoding="utf-8") == "keep this file"


def test_cli_csv_export_can_be_imported_into_another_scene(tmp_path, capsys) -> None:
    common = _create_scene(tmp_path, capsys)
    add_command = [
        "add-evidence",
        "--scene-id", "scene-1",
        "--item-id", "item-1",
        "--label", 'Marker, "A"',
        "--category", "marker",
        "--x", "1.25", "--y", "2.5", "--z", "0.125",
        "--description", "Survey reference",
        "--metadata", '{"source":"survey","tags":["north","entry"]}',
    ]
    assert main(common + add_command) == 0
    capsys.readouterr()

    export_path = tmp_path / "exports" / "scene.csv"
    export_command = [
        "export-csv", "--scene-id", "scene-1", "--output", str(export_path)
    ]
    assert main(common + export_command) == 0
    exported = json.loads(capsys.readouterr().out)
    assert exported["format"] == "csv"
    assert exported["evidence_count"] == 1
    exported_text = export_path.read_text(encoding="utf-8")

    assert main(
        common + ["create-scene", "--scene-id", "scene-2", "--title", "Imported scene"]
    ) == 0
    capsys.readouterr()
    assert main(
        common + ["import-csv", "--scene-id", "scene-2", "--input", str(export_path)]
    ) == 0
    capsys.readouterr()
    assert main(common + ["inspect", "--scene-id", "scene-2"]) == 0
    imported_scene = json.loads(capsys.readouterr().out)
    evidence = imported_scene["evidence"][0]
    assert evidence["item_id"] == "item-1"
    assert evidence["label"] == 'Marker, "A"'
    assert evidence["position"] == {"x": 1.25, "y": 2.5, "z": 0.125}
    assert evidence["description"] == "Survey reference"
    assert evidence["metadata"] == {"source": "survey", "tags": ["north", "entry"]}

    assert main(common + export_command) == 2
    assert "Refusing to overwrite" in capsys.readouterr().err
    assert export_path.read_text(encoding="utf-8") == exported_text


def test_cli_backup_restore_preserves_original_event_chain(tmp_path, capsys) -> None:
    common = ["--data-dir", str(tmp_path / "source")]
    assert main(common + ["create-scene", "--scene-id", "scene-1", "--title", "Backup demo"]) == 0
    capsys.readouterr()
    add = [
        "add-evidence", "--scene-id", "scene-1", "--item-id", "item-1",
        "--label", "Marker A", "--category", "marker", "--x", "1", "--y", "2", "--z", "3",
    ]
    assert main(common + add) == 0
    capsys.readouterr()

    backup = tmp_path / "backups" / "scene-1-backup.json"
    assert main(
        common + ["backup-scene", "--scene-id", "scene-1", "--output", str(backup)]
    ) == 0
    backup_result = json.loads(capsys.readouterr().out)
    assert backup_result["backed_up"] is True
    assert backup_result["event_count"] == 2

    restored_dir = tmp_path / "restored"
    assert main(
        ["--data-dir", str(restored_dir), "restore-scene", "--input", str(backup)]
    ) == 0
    restore_result = json.loads(capsys.readouterr().out)
    assert restore_result["restored"] is True
    assert restore_result["scene_id"] == "scene-1"
    assert restore_result["event_count"] == 2

    assert main(
        ["--data-dir", str(restored_dir), "verify", "--scene-id", "scene-1"]
    ) == 0
    restored_audit = json.loads(capsys.readouterr().out)
    source_audit = json.loads(
        backup.read_text(encoding="utf-8")
    )
    assert restored_audit["head_hash"] == source_audit["audit_events"][-1]["event_hash"]
