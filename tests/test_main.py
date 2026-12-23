from scape.models import Point3D


def test_point_model_round_trip() -> None:
    point = Point3D(1, 2, 3)
    assert Point3D.from_dict(point.to_dict()) == point
