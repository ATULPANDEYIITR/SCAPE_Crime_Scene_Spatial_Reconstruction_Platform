import pytest

from scape.csvio import CsvImportError, dump_evidence_csv, load_evidence_csv
from scape.models import EvidenceItem, Point3D, Scene


def test_csv_import_reads_coordinates_and_optional_metadata(tmp_path) -> None:
    source = tmp_path / "survey.csv"
    source.write_text(
        "item_id,label,category,x,y,z,description,metadata\n"
        'point-1,Marker 1,marker,1.5,2.5,0.2,training,"{""source"":""survey""}"\n',
        encoding="utf-8",
    )
    items = load_evidence_csv(source)
    assert len(items) == 1
    assert items[0].position.to_dict() == {"x": 1.5, "y": 2.5, "z": 0.2}
    assert items[0].metadata == {"source": "survey"}


def test_csv_import_rejects_missing_columns(tmp_path) -> None:
    source = tmp_path / "bad.csv"
    source.write_text("item_id,label,x,y,z\nitem-1,Marker,0,0,0\n", encoding="utf-8")
    with pytest.raises(CsvImportError, match="missing required columns"):
        load_evidence_csv(source)


def test_csv_import_rejects_duplicate_ids_before_returning_records(tmp_path) -> None:
    source = tmp_path / "duplicate.csv"
    source.write_text(
        "item_id,label,category,x,y,z\n"
        "item-1,A,marker,0,0,0\n"
        "item-1,B,marker,1,1,1\n",
        encoding="utf-8",
    )
    with pytest.raises(CsvImportError, match="duplicate item_id"):
        load_evidence_csv(source)


def test_csv_import_rejects_invalid_metadata_and_coordinates(tmp_path) -> None:
    source = tmp_path / "invalid.csv"
    source.write_text(
        "item_id,label,category,x,y,z,metadata\n"
        'item-1,A,marker,0,0,0,"[]"\n',
        encoding="utf-8",
    )
    with pytest.raises(CsvImportError, match="metadata must be a JSON object"):
        load_evidence_csv(source)

    source.write_text(
        "item_id,label,category,x,y,z\nitem-1,A,marker,nan,0,0\n",
        encoding="utf-8",
    )
    with pytest.raises(CsvImportError, match="Row 2"):
        load_evidence_csv(source)


def test_csv_import_rejects_unknown_columns(tmp_path) -> None:
    source = tmp_path / "extra.csv"
    source.write_text(
        "item_id,label,category,x,y,z,case_secret\nitem-1,A,marker,0,0,0,x\n",
        encoding="utf-8",
    )
    with pytest.raises(CsvImportError, match="unsupported columns"):
        load_evidence_csv(source)


def test_csv_import_rejects_invalid_utf8(tmp_path) -> None:
    source = tmp_path / "bad-encoding.csv"
    source.write_bytes(b"item_id,label,category,x,y,z\nitem-1,\xff,marker,0,0,0\n")
    with pytest.raises(CsvImportError, match="valid UTF-8"):
        load_evidence_csv(source)


def test_csv_import_rejects_duplicate_json_metadata_keys(tmp_path) -> None:
    source = tmp_path / "duplicate-metadata.csv"
    source.write_text(
        "item_id,label,category,x,y,z,metadata\n"
        'item-1,A,marker,0,0,0,"{""source"":""first"",""source"":""second""}"\n',
        encoding="utf-8",
    )
    with pytest.raises(CsvImportError, match="duplicate JSON key"):
        load_evidence_csv(source)


def test_csv_export_round_trips_evidence_fields(tmp_path) -> None:
    item = EvidenceItem(
        item_id="item-1",
        label='Marker, "Alpha"',
        category="trace",
        position=Point3D(1.125, -2.5, 0.75),
        description="First line, with a comma\nSecond line",
        metadata={"note": 'say "hello"', "tags": ["trace", "β"], "nested": {"count": 2}},
        recorded_at="2026-12-20T12:34:56+05:30",
    )
    scene = Scene("scene-1", "CSV export round trip", evidence=(item,))
    source = tmp_path / "exported.csv"
    source.write_text(dump_evidence_csv(scene), encoding="utf-8", newline="")

    imported = load_evidence_csv(source)

    assert len(imported) == 1
    assert imported[0].to_dict() == item.to_dict()


def test_csv_export_of_empty_scene_is_a_valid_header_only_document() -> None:
    scene = Scene("scene-empty", "Empty scene")
    result = dump_evidence_csv(scene)
    assert result.startswith("item_id,label,category,x,y,z,description,metadata,recorded_at\n")
    assert result.count("\n") == 1


def test_csv_export_respects_the_import_byte_limit(monkeypatch) -> None:
    monkeypatch.setattr("scape.csvio.MAX_CSV_BYTES", 16)
    scene = Scene("scene-small", "Size-bound export")
    with pytest.raises(ValueError, match="CSV export exceeds the 16-byte limit"):
        dump_evidence_csv(scene)
