"""Command-line interface for the SCAPE scene documentation workflow."""

from __future__ import annotations

import argparse
import json
import os
import sys
from collections.abc import Sequence
from pathlib import Path

from .geometry import reconstruct
from .models import EvidenceItem, Point3D, Scene
from .repository import SceneRepository, StoreError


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
    evidence.add_argument("--metadata", default="{}", help="JSON object containing non-sensitive notes")

    inspect = commands.add_parser("inspect", help="print a scene and its evidence records")
    inspect.add_argument("--scene-id", required=True)

    summary = commands.add_parser("reconstruct", help="calculate a spatial summary")
    summary.add_argument("--scene-id", required=True)
    summary.add_argument("--output", help="optional JSON output path; stdout is used when omitted")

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
            metadata = json.loads(args.metadata)
            if not isinstance(metadata, dict):
                raise ValueError("--metadata must decode to a JSON object.")
            item = EvidenceItem(
                item_id=args.item_id,
                label=args.label,
                category=args.category,
                position=Point3D(args.x, args.y, args.z),
                description=args.description,
                metadata=metadata,
            )
            updated = repository.add_evidence(args.scene_id, item)
            result = {"recorded": True, "scene_id": updated.scene_id, "evidence_count": len(updated.evidence)}
        elif args.command == "inspect":
            result = repository.load_scene(args.scene_id).to_dict()
        elif args.command == "reconstruct":
            result = reconstruct(repository.load_scene(args.scene_id))
            rendered = json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
            if args.output:
                output_path = Path(args.output).expanduser()
                output_path.parent.mkdir(parents=True, exist_ok=True)
                output_path.write_text(rendered, encoding="utf-8")
                result = {"exported": True, "path": str(output_path), "evidence_count": result["evidence_count"]}
            else:
                sys.stdout.write(rendered)
                return 0
        elif args.command == "verify":
            result = repository.verify_integrity(args.scene_id)
        elif args.command == "list-scenes":
            result = {"scenes": repository.list_scenes()}
        else:  # pragma: no cover - argparse enforces known commands
            parser.error("Unknown command.")
            return 2
        sys.stdout.write(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + "\n")
        return 0
    except (OSError, json.JSONDecodeError, StoreError, TypeError, ValueError) as exc:
        sys.stderr.write(f"error: {exc}\n")
        return 2
