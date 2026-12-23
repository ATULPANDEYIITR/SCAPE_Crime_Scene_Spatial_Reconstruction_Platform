import pytest

from scape.models import EvidenceItem, Point3D, Scene
from scape.visualization import render_plan_view


def _scene(title: str = "Training scene") -> Scene:
    return Scene(
        scene_id="scene-1",
        title=title,
        evidence=(
            EvidenceItem("item-1", "Marker A", "marker", Point3D(1, 2, 0.5)),
            EvidenceItem("item-2", "Marker B", "marker", Point3D(3, 4, 1.5)),
        ),
    )


def test_plan_view_includes_accessible_title_and_coordinate_tooltip() -> None:
    svg = render_plan_view(_scene())
    assert '<svg xmlns="http://www.w3.org/2000/svg"' in svg
    assert 'role="img"' in svg
    assert "Plan view: Training scene" in svg
    assert "Z=0.5 m" in svg
    assert 'data-item="item-1"' in svg
    assert "X (m)" in svg and "Y (m)" in svg


def test_plan_view_escapes_untrusted_scene_and_evidence_text() -> None:
    scene = Scene(
        scene_id="scene-1",
        title='<script>alert("no")</script>',
        evidence=(
            EvidenceItem("item-1", "<image onload=alert(1)>", "marker", Point3D(0, 0, 0)),
        ),
    )
    svg = render_plan_view(scene)
    assert "<script>" not in svg
    assert "&lt;script&gt;" in svg
    assert "<image onload=" not in svg


def test_plan_view_removes_xml_illegal_control_characters() -> None:
    scene = Scene(scene_id="scene-1", title="Scene\u0000Title")
    svg = render_plan_view(scene)
    assert "\u0000" not in svg
    assert "SceneTitle" in svg


def test_plan_view_supports_empty_scene() -> None:
    svg = render_plan_view(Scene(scene_id="scene-1", title="Empty"))
    assert "0 evidence locations" in svg
    assert "evidence-point" not in svg


@pytest.mark.parametrize("width", [True, 200, 5000, 800.5])
def test_plan_view_rejects_invalid_width(width: object) -> None:
    with pytest.raises(ValueError, match="width must be an integer"):
        render_plan_view(_scene(), width=width)  # type: ignore[arg-type]
