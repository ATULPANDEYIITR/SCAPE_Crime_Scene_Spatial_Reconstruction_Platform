"""Command-line interface for the SCAPE scene documentation workflow."""

from __future__ import annotations

import argparse
import json
import os
import sys
from collections.abc import Sequence
from pathlib import Path

from .csvio import dump_evidence_csv, load_evidence_csv
from .fileio import write_new_text
from .geometry import reconstruct
from .models import EvidenceItem, Point3D, Scene
from .repository import SceneRepository, StoreError
from .strictjson import loads_json_object
from .visualization import render_plan_view


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="scape",
        description="Create local scene records and spatial summaries from surveyed coordinates.",
    )
    parser.add_argument(
        "--data-dir",
        default=os.environ.get("SCAPE_DATA_DIR", "./data/scenes"),
        help="directory for local scene JSON files (default: SCAPE_DATA_DIR or ./data/scenes)",
    )
    commands = parser.add_subparsers(dest="command", required=True)

    create = commands.add_parser("create-scene", help="create a new scene record")
    create.add_argument("--scene-id", required=True)
    create.add_argument("--title", required=True)

    evidence = commands.add_parser("add-evidence", help="record an evidence location")
    evidence.add_argument("--scene-id", required=True)
    evidence.add_argument("--item-id", required=True)
    evidence.add_argument("--label", required=True)
    evidence.add_argument("--category", required=True)
    evidence.add_argument("--x", required=True, type=float, help="local X coordinate in metres")
    evidence.add_argument("--y", required=True, type=float, help="local Y coordinate in metres")
    evidence.add_argument("--z", required=True, type=float, help="local Z coordinate in metres")
    evidence.add_argument("--description", default="")
    evidence.add_argument(
        "--metadata", default="{}", help="JSON object containing non-sensitive notes"
    )

    csv_import = commands.add_parser(
        "import-csv", help="validate and atomically import evidence locations from CSV"
    )
    csv_import.add_argument("--scene-id", required=True)
    csv_import.add_argument("--input", required=True, help="path to a UTF-8 CSV survey file")

    csv_export = commands.add_parser(
        "export-csv", help="export evidence rows to the documented UTF-8 CSV format"
    )
    csv_export.add_argument("--scene-id", required=True)
    csv_export.add_argument(
        "--output", required=True, help="new CSV output path; existing files are not overwritten"
    )

    backup = commands.add_parser(
        "backup-scene", help="write a verified native scene backup without overwriting"
    )
    backup.add_argument("--scene-id", required=True)
    backup.add_argument(
        "--output", required=True, help="new backup JSON path; existing files are not overwritten"
    )

    restore = commands.add_parser(
        "restore-scene", help="restore a verified native scene backup into this data directory"
    )
    restore.add_argument("--input", required=True, help="path to a native SCAPE scene backup")

    inspect = commands.add_parser("inspect", help="print a scene and its evidence records")
    inspect.add_argument("--scene-id", required=True)

    summary = commands.add_parser("reconstruct", help="calculate a spatial summary")
    summary.add_argument("--scene-id", required=True)
    summary.add_argument("--output", help="optional JSON output path; stdout is used when omitted")

    render = commands.add_parser("render-svg", help="export a top-down XY plan view as SVG")
    render.add_argument("--scene-id", required=True)
    render.add_argument(
        "--output", required=True, help="new SVG output path; existing files are not overwritten"
    )
    render.add_argument("--width", type=int, default=1_200)
    render.add_argument("--height", type=int, default=800)

    verify = commands.add_parser("verify", help="verify the scene audit hash chain")
    verify.add_argument("--scene-id", required=True)

    commands.add_parser("list-scenes", help="list locally stored scenes")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = _parser()
    args = parser.parse_args(argv)
    repository = SceneRepository(args.data_dir)
    try:
        if args.command == "create-scene":
            scene = Scene(scene_id=args.scene_id, title=args.title)
            repository.create_scene(scene)
            result = {"created": True, "scene_id": scene.scene_id, "title": scene.title}
        elif args.command == "add-evidence":
            metadata = loads_json_object(args.metadata, field_name="--metadata")
            item = EvidenceItem(
                item_id=args.item_id,
                label=args.label,
                category=args.category,
                position=Point3D(args.x, args.y, args.z),
                description=args.description,
                metadata=metadata,
            )
            updated = repository.add_evidence(args.scene_id, item)
            result = {
                "recorded": True,
                "scene_id": updated.scene_id,
                "evidence_count": len(updated.evidence),
            }
        elif args.command == "import-csv":
            items = load_evidence_csv(args.input)
            updated = repository.add_evidence_batch(args.scene_id, items)
            result = {
                "imported": True,
                "scene_id": updated.scene_id,
                "imported_count": len(items),
                "evidence_count": len(updated.evidence),
                "source": str(Path(args.input).expanduser()),
            }
        elif args.command == "export-csv":
            scene = repository.load_scene(args.scene_id)
            rendered = dump_evidence_csv(scene)
            output_path = write_new_text(args.output, rendered)
            result = {
                "exported": True,
                "format": "csv",
                "path": str(output_path),
                "evidence_count": len(scene.evidence),
            }
        elif args.command == "backup-scene":
            output_path = repository.backup_scene(args.scene_id, args.output)
            audit = repository.verify_integrity(args.scene_id)
            result = {
                "backed_up": True,
                "scene_id": args.scene_id,
                "path": str(output_path),
                "event_count": audit["event_count"],
                "head_hash": audit["head_hash"],
                "note": "Native SCAPE data and audit events preserved; backup is not independently signed.",
            }
        elif args.command == "restore-scene":
            scene = repository.restore_scene(args.input)
            audit = repository.verify_integrity(scene.scene_id)
            result = {
                "restored": True,
                "scene_id": scene.scene_id,
                "title": scene.title,
                "evidence_count": len(scene.evidence),
                "event_count": audit["event_count"],
                "head_hash": audit["head_hash"],
            }
        elif args.command == "inspect":
            result = repository.load_scene(args.scene_id).to_dict()
        elif args.command == "reconstruct":
            result = reconstruct(repository.load_scene(args.scene_id))
            rendered = json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
            if args.output:
                output_path = write_new_text(args.output, rendered)
                result = {
                    "exported": True,
                    "path": str(output_path),
                    "evidence_count": result["evidence_count"],
                }
            else:
                sys.stdout.write(rendered)
                return 0
        elif args.command == "render-svg":
            scene = repository.load_scene(args.scene_id)
            svg = render_plan_view(scene, width=args.width, height=args.height)
            output_path = write_new_text(args.output, svg)
            result = {
                "exported": True,
                "format": "svg",
                "view": "top-down XY",
                "path": str(output_path),
                "evidence_count": len(scene.evidence),
                "note": "Z coordinates are included in marker tooltips; this is a plan-view projection.",
            }
        elif args.command == "verify":
            result = repository.verify_integrity(args.scene_id)
        elif args.command == "list-scenes":
            result = {"scenes": repository.list_scenes()}
        else:  # pragma: no cover - argparse enforces known commands
            parser.error("Unknown command.")
            return 2
        sys.stdout.write(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + "\n")
        return 0
    except (OSError, UnicodeError, StoreError, TypeError, ValueError) as exc:
        sys.stderr.write(f"error: {exc}\n")
        return 2
