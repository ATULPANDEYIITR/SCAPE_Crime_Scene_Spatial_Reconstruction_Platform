"""Dependency-free SVG plan views for recorded scene coordinates."""

from __future__ import annotations

from html import escape

from .models import Scene

MIN_WIDTH = 480
MAX_WIDTH = 4_000
MIN_HEIGHT = 360
MAX_HEIGHT = 3_000


def _xml_escape(value: str) -> str:
    """Escape markup and remove characters forbidden by XML 1.0."""
    safe = "".join(
        character
        for character in value
        if character in "\t\n\r"
        or (
            ord(character) >= 0x20
            and not 0xD800 <= ord(character) <= 0xDFFF
            and ord(character) not in (0xFFFE, 0xFFFF)
        )
    )
    return escape(safe, quote=True)


def render_plan_view(scene: Scene, *, width: int = 1_200, height: int = 800) -> str:
    """Render a top-down XY plan view. Z is retained in each marker's tooltip/label."""
    if isinstance(width, bool) or not isinstance(width, int) or not MIN_WIDTH <= width <= MAX_WIDTH:
        raise ValueError(f"width must be an integer from {MIN_WIDTH} to {MAX_WIDTH}.")
    if (
        isinstance(height, bool)
        or not isinstance(height, int)
        or not MIN_HEIGHT <= height <= MAX_HEIGHT
    ):
        raise ValueError(f"height must be an integer from {MIN_HEIGHT} to {MAX_HEIGHT}.")

    margin = 72
    plot_width = width - margin * 2
    plot_height = height - margin * 2
    if scene.evidence:
        xs = [item.position.x for item in scene.evidence]
        ys = [item.position.y for item in scene.evidence]
        minimum_x, maximum_x = min(xs), max(xs)
        minimum_y, maximum_y = min(ys), max(ys)
        span_x = max(maximum_x - minimum_x, 1.0)
        span_y = max(maximum_y - minimum_y, 1.0)
        padding_x = span_x * 0.08
        padding_y = span_y * 0.08
        minimum_x -= padding_x
        maximum_x += padding_x
        minimum_y -= padding_y
        maximum_y += padding_y
        span_x = maximum_x - minimum_x
        span_y = maximum_y - minimum_y
    else:
        minimum_x = minimum_y = -1.0
        maximum_x = maximum_y = 1.0
        span_x = span_y = 2.0

    scale = min(plot_width / span_x, plot_height / span_y)
    content_width = span_x * scale
    content_height = span_y * scale
    origin_x = margin + (plot_width - content_width) / 2
    origin_y = margin + (plot_height - content_height) / 2

    def project(x: float, y: float) -> tuple[float, float]:
        return origin_x + (x - minimum_x) * scale, origin_y + (maximum_y - y) * scale

    scene_title = _xml_escape(scene.title)
    scene_id = _xml_escape(scene.scene_id)
    elements = [
        (
            f'<svg xmlns="http://www.w3.org/2000/svg" role="img" '
            f'aria-labelledby="scape-title scape-description" viewBox="0 0 {width} {height}" '
            f'width="{width}" height="{height}">'
        ),
        f"<title id=\"scape-title\">Plan view: {scene_title}</title>",
        (
            f'<desc id="scape-description">Top-down XY projection of {len(scene.evidence)} '
            f'evidence locations in scene {scene_id}. Coordinates are in metres. '
            "Vertical Z values are included with each marker.</desc>"
        ),
        '<rect width="100%" height="100%" fill="#f8fafc"/>',
        (
            f'<text x="{margin}" y="34" font-family="sans-serif" font-size="20" '
            f'font-weight="700" fill="#0f172a">{scene_title}</text>'
        ),
        (
            f'<text x="{margin}" y="55" font-family="sans-serif" font-size="11" '
            f'fill="#475569">SCAPE plan view · local Cartesian frame · metres · '
            f'{len(scene.evidence)} points</text>'
        ),
        (
            f'<rect x="{origin_x:.2f}" y="{origin_y:.2f}" width="{content_width:.2f}" '
            f'height="{content_height:.2f}" fill="#ffffff" stroke="#94a3b8" stroke-width="1"/>'
        ),
    ]
    for index in range(1, 5):
        gx = origin_x + content_width * index / 5
        gy = origin_y + content_height * index / 5
        x_value = minimum_x + span_x * index / 5
        y_value = maximum_y - span_y * index / 5
        elements.append(
            (
                f'<line x1="{gx:.2f}" y1="{origin_y:.2f}" x2="{gx:.2f}" '
                f'y2="{origin_y+content_height:.2f}" stroke="#e2e8f0" stroke-width="1"/>'
            )
        )
        elements.append(
            (
                f'<line x1="{origin_x:.2f}" y1="{gy:.2f}" '
                f'x2="{origin_x+content_width:.2f}" y2="{gy:.2f}" '
                'stroke="#e2e8f0" stroke-width="1"/>'
            )
        )
        elements.append(
            (
                f'<text x="{gx:.2f}" y="{origin_y+content_height+16:.2f}" '
                f'text-anchor="middle" font-family="sans-serif" font-size="9" '
                f'fill="#64748b">{x_value:.3g}</text>'
            )
        )
        elements.append(
            (
                f'<text x="{origin_x-8:.2f}" y="{gy+3:.2f}" text-anchor="end" '
                f'font-family="sans-serif" font-size="9" fill="#64748b">{y_value:.3g}</text>'
            )
        )
    elements.extend(
        [
            (
                f'<text x="{width/2:.2f}" y="{height-18}" text-anchor="middle" '
                'font-family="sans-serif" font-size="12" fill="#334155">X (m)</text>'
            ),
            (
                f'<text x="20" y="{height/2:.2f}" text-anchor="middle" '
                f'transform="rotate(-90 20 {height/2:.2f})" font-family="sans-serif" '
                'font-size="12" fill="#334155">Y (m)</text>'
            ),
        ]
    )

    for item in scene.evidence:
        x, y = project(item.position.x, item.position.y)
        title = _xml_escape(
            f"{item.item_id}: {item.label} | X={item.position.x:g} m, "
            f"Y={item.position.y:g} m, Z={item.position.z:g} m"
        )
        label = _xml_escape(item.item_id)
        elements.append(
            (
                f'<g class="evidence-point" data-item="{label}">'
                f'<title>{title}</title>'
                f'<circle cx="{x:.2f}" cy="{y:.2f}" r="7" fill="#b91c1c" '
                'stroke="#ffffff" stroke-width="2"/>'
                f'<text x="{x+10:.2f}" y="{y-10:.2f}" font-family="sans-serif" '
                f'font-size="11" fill="#0f172a">{label}</text></g>'
            )
        )

    elements.extend(
        [
            (
                f'<text x="{width-margin}" y="{height-30}" text-anchor="end" '
                'font-family="sans-serif" font-size="10" fill="#64748b">'
                "Projection only; not a surveyed drawing or forensic conclusion.</text>"
            ),
            "</svg>",
        ]
    )
    return "\n".join(elements) + "\n"
