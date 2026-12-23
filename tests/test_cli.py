import json

from scape.cli import main


def test_cli_scene_workflow(tmp_path, capsys) -> None:
    common = ["--data-dir", str(tmp_path)]
    assert main(common + ["create-scene", "--scene-id", "scene-1", "--title", "Test scene"]) == 0
    capsys.readouterr()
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
    assert "metadata must decode" in capsys.readouterr().err
