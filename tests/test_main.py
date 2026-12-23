import pytest

from scape.models import EvidenceItem, Point3D


def test_point_model_round_trip() -> None:
    point = Point3D(1, 2, 3)
    assert Point3D.from_dict(point.to_dict()) == point


def test_evidence_metadata_is_deeply_immutable_and_detached() -> None:
    source = {"nested": {"values": [1, 2]}}
    item = EvidenceItem("item-1", "Marker A", "marker", Point3D(1, 2, 3), metadata=source)

    source["nested"]["values"].append(3)
    assert item.to_dict()["metadata"] == {"nested": {"values": [1, 2]}}

    with pytest.raises(TypeError):
        item.metadata["new"] = "blocked"  # type: ignore[index]
    with pytest.raises(TypeError):
        item.metadata["nested"]["new"] = "blocked"  # type: ignore[index]
    with pytest.raises(AttributeError):
        item.metadata["nested"]["values"].append(3)

    exported = item.to_dict()
    exported["metadata"]["nested"]["values"].append(4)
    assert item.to_dict()["metadata"] == {"nested": {"values": [1, 2]}}


def test_evidence_metadata_rejects_non_string_keys() -> None:
    with pytest.raises(ValueError, match="string keys"):
        EvidenceItem(
            "item-1", "Marker A", "marker", Point3D(1, 2, 3), metadata={1: "invalid"}  # type: ignore[dict-item]
        )


def test_evidence_metadata_depth_is_bounded() -> None:
    nested: dict[str, object] = {}
    for _ in range(34):
        nested = {"child": nested}
    with pytest.raises(ValueError, match="nesting"):
        EvidenceItem("item-1", "Marker A", "marker", Point3D(1, 2, 3), metadata=nested)
