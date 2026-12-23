"""Deterministic geometry calculations for recorded evidence coordinates."""

from __future__ import annotations

from collections.abc import Iterable
from itertools import combinations
from math import dist, fsum

from .models import Point3D, Scene

MAX_PAIRWISE_POINTS = 200


def distance(a: Point3D, b: Point3D) -> float:
    """Return the Euclidean distance between two 3D points, in metres."""
    return dist((a.x, a.y, a.z), (b.x, b.y, b.z))


def centroid(points: Iterable[Point3D]) -> Point3D:
    """Return the arithmetic centroid; reject an empty point collection."""
    values = tuple(points)
    if not values:
        raise ValueError("At least one point is required to calculate a centroid.")
    count = len(values)
    return Point3D(
        fsum(point.x for point in values) / count,
        fsum(point.y for point in values) / count,
        fsum(point.z for point in values) / count,
    )


def bounds(points: Iterable[Point3D]) -> dict[str, dict[str, float]]:
    """Return the axis-aligned bounding box and its extent."""
    values = tuple(points)
    if not values:
        raise ValueError("At least one point is required to calculate bounds.")
    minimum = {axis: min(getattr(point, axis) for point in values) for axis in ("x", "y", "z")}
    maximum = {axis: max(getattr(point, axis) for point in values) for axis in ("x", "y", "z")}
    return {
        "min": minimum,
        "max": maximum,
        "extent": {axis: maximum[axis] - minimum[axis] for axis in minimum},
    }


def reconstruct(scene: Scene) -> dict[str, object]:
    """Build a reproducible spatial summary from explicitly surveyed coordinates."""
    points = tuple(item.position for item in scene.evidence)
    geometry: dict[str, object]
    if not points:
        geometry = {
            "centroid": None,
            "bounds": None,
            "pairwise_distances": [],
            "pairwise_distances_omitted": False,
        }
    else:
        pairs: list[dict[str, object]] = []
        if len(points) <= MAX_PAIRWISE_POINTS:
            for first, second in combinations(scene.evidence, 2):
                pairs.append(
                    {
                        "item_a": first.item_id,
                        "item_b": second.item_id,
                        "distance_m": distance(first.position, second.position),
                    }
                )
        geometry = {
            "centroid": centroid(points).to_dict(),
            "bounds": bounds(points),
            "pairwise_distances": pairs,
            "pairwise_distances_omitted": len(points) > MAX_PAIRWISE_POINTS,
        }
    return {
        "schema_version": 1,
        "scene_id": scene.scene_id,
        "title": scene.title,
        "coordinate_frame": scene.coordinate_frame,
        "units": scene.units,
        "evidence_count": len(scene.evidence),
        "evidence": [
            {
                "item_id": item.item_id,
                "label": item.label,
                "category": item.category,
                "position": item.position.to_dict(),
            }
            for item in scene.evidence
        ],
        "geometry": geometry,
        "interpretation": (
            "This is a geometric summary of supplied coordinates, not an independently "
            "verified forensic reconstruction or proof of evidence authenticity."
        ),
    }
