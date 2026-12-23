import pytest

from scape.csvio import CsvImportError, load_evidence_csv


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
