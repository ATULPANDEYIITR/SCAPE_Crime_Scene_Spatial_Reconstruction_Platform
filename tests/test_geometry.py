import math

import pytest

from scape.geometry import bounds, centroid, distance, reconstruct
from scape.models import EvidenceItem, Point3D, Scene


def test_distance_uses_three_dimensions() -> None:
    assert distance(Point3D(0, 0, 0), Point3D(1, 2, 2)) == 3.0


def test_centroid_and_bounds() -> None:
    points = [Point3D(0, 2, 1), Point3D(2, 4, 3)]
    assert centroid(points) == Point3D(1, 3, 2)
    assert bounds(points) == {
        "min": {"x": 0, "y": 2, "z": 1},
        "max": {"x": 2, "y": 4, "z": 3},
        "extent": {"x": 2, "y": 2, "z": 2},
    }


@pytest.mark.parametrize("value", [float("nan"), float("inf"), -float("inf")])
def test_coordinates_reject_non_finite_values(value: float) -> None:
    with pytest.raises(ValueError):
        Point3D(value, 0, 0)


@pytest.mark.parametrize("value", [True, "1", None])
def test_coordinates_reject_non_numeric_values(value: object) -> None:
    with pytest.raises(TypeError):
        Point3D(value, 0, 0)  # type: ignore[arg-type]


def test_coordinates_reject_oversized_numbers() -> None:
    with pytest.raises(ValueError, match="safety limit"):
        Point3D(1_000_000_001, 0, 0)
    with pytest.raises(ValueError, match="numeric range"):
        Point3D(10**1000, 0, 0)


def test_empty_centroid_is_rejected() -> None:
    with pytest.raises(ValueError, match="At least one point"):
        centroid([])


def test_reconstruction_handles_empty_scene() -> None:
    output = reconstruct(Scene(scene_id="scene-1", title="Test scene"))
    assert output["evidence_count"] == 0
    assert output["geometry"]["centroid"] is None  # type: ignore[index]
    assert output["geometry"]["pairwise_distances_omitted"] is False  # type: ignore[index]


def test_reconstruction_calculates_pairwise_distances() -> None:
    scene = Scene(
        scene_id="scene-1",
        title="Test scene",
        evidence=(
            EvidenceItem("item-1", "Marker A", "marker", Point3D(0, 0, 0)),
            EvidenceItem("item-2", "Marker B", "marker", Point3D(3, 4, 0)),
        ),
    )
    output = reconstruct(scene)
    pair = output["geometry"]["pairwise_distances"][0]  # type: ignore[index]
    assert math.isclose(pair["distance_m"], 5.0)


def test_pairwise_output_is_capped_for_large_scenes() -> None:
    evidence = tuple(
        EvidenceItem(f"item-{index}", f"Marker {index}", "marker", Point3D(index, 0, 0))
        for index in range(201)
    )
    output = reconstruct(Scene(scene_id="scene-large", title="Large scene", evidence=evidence))
    assert output["geometry"]["pairwise_distances"] == []  # type: ignore[index]
    assert output["geometry"]["pairwise_distances_omitted"] is True  # type: ignore[index]
