"""Optional local Tkinter desktop interface for SCAPE."""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from .csvio import dump_evidence_csv, load_evidence_csv
from .fileio import write_new_text
from .geometry import reconstruct
from .models import EvidenceItem, Point3D, Scene
from .repository import SceneRepository, StoreError
from .strictjson import loads_json_object
from .visualization import render_plan_view

try:
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk
except ImportError as exc:  # Tk is optional and may be omitted from some Python builds.
    tk = None  # type: ignore[assignment]
    filedialog = None  # type: ignore[assignment]
    messagebox = None  # type: ignore[assignment]
    ttk = None  # type: ignore[assignment]
    _TK_IMPORT_ERROR: ImportError | None = exc
else:
    _TK_IMPORT_ERROR = None

_UI_ERRORS: tuple[type[BaseException], ...] = (
    OSError,
    OverflowError,
    TypeError,
    ValueError,
    StoreError,
)
if tk is not None:
    _UI_ERRORS += (tk.TclError,)


class ScapeDesktop:
    """A local desktop workspace that delegates persistence to the SCAPE repository."""

    def __init__(self, root: Any, repository: SceneRepository) -> None:
        if tk is None or ttk is None:
            raise RuntimeError("Tkinter is not available in this Python installation.")
        self.root = root
        self.repository = repository
        self.current_scene: Scene | None = None
        self.scene_id_var = tk.StringVar()
        self.scene_title_var = tk.StringVar()
        self.selected_scene_var = tk.StringVar()
        self.item_id_var = tk.StringVar()
        self.label_var = tk.StringVar()
        self.category_var = tk.StringVar(value="marker")
        self.x_var = tk.StringVar(value="0")
        self.y_var = tk.StringVar(value="0")
        self.z_var = tk.StringVar(value="0")
        self.description_var = tk.StringVar()
        self.metadata_var = tk.StringVar(value="{}")
        self.summary_var = tk.StringVar(value="Select or create a scene.")
        self.status_var = tk.StringVar(value="Ready")

        self.root.title("SCAPE | Scene Documentation Workspace")
        self.root.geometry("1280x860")
        self.root.minsize(1040, 720)
        self._build_layout()
        self.refresh_scenes()

    def _build_layout(self) -> None:
        container = ttk.Frame(self.root, padding=12)
        container.grid(row=0, column=0, sticky="nsew")
        self.root.rowconfigure(0, weight=1)
        self.root.columnconfigure(0, weight=1)
        container.rowconfigure(1, weight=1)
        container.columnconfigure(1, weight=1)

        heading = ttk.Frame(container)
        heading.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 12))
        ttk.Label(heading, text="SCAPE", font=("Segoe UI", 19, "bold")).pack(side="left")
        ttk.Label(
            heading,
            text="Local scene documentation and spatial review",
            font=("Segoe UI", 10),
        ).pack(side="left", padx=(14, 0), pady=(7, 0))

        left = ttk.Frame(container, width=350)
        left.grid(row=1, column=0, sticky="nsw", padx=(0, 12))
        left.grid_propagate(False)
        left.columnconfigure(0, weight=1)

        right = ttk.Frame(container)
        right.grid(row=1, column=1, sticky="nsew")
        right.columnconfigure(0, weight=1)
        right.rowconfigure(2, weight=1)
        right.rowconfigure(3, weight=2)

        self._build_scene_controls(left)
        self._build_evidence_form(left)
        self._build_actions(left)
        self._build_overview(right)

        status = ttk.Label(
            container,
            textvariable=self.status_var,
            relief="sunken",
            anchor="w",
            padding=(8, 5),
        )
        status.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(10, 0))

    def _build_scene_controls(self, parent: Any) -> None:
        frame = ttk.LabelFrame(parent, text="Scene", padding=10)
        frame.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        frame.columnconfigure(1, weight=1)

        ttk.Label(frame, text="Scene ID").grid(row=0, column=0, sticky="w", padx=(0, 8), pady=4)
        ttk.Entry(frame, textvariable=self.scene_id_var, width=22).grid(
            row=0, column=1, sticky="ew", pady=4
        )
        ttk.Label(frame, text="Title").grid(row=1, column=0, sticky="w", padx=(0, 8), pady=4)
        ttk.Entry(frame, textvariable=self.scene_title_var).grid(
            row=1, column=1, sticky="ew", pady=4
        )
        ttk.Button(frame, text="Create scene", command=self.create_scene).grid(
            row=2, column=0, columnspan=2, sticky="ew", pady=(7, 10)
        )
        ttk.Separator(frame).grid(row=3, column=0, columnspan=2, sticky="ew", pady=4)
        ttk.Label(frame, text="Open scene").grid(
            row=4, column=0, sticky="w", padx=(0, 8), pady=4
        )
        self.scene_combo = ttk.Combobox(
            frame, textvariable=self.selected_scene_var, state="readonly"
        )
        self.scene_combo.grid(row=4, column=1, sticky="ew", pady=4)
        self.scene_combo.bind("<<ComboboxSelected>>", self.open_selected_scene)
        ttk.Button(frame, text="Refresh list", command=self.refresh_scenes).grid(
            row=5, column=0, columnspan=2, sticky="ew", pady=(6, 0)
        )

    def _build_evidence_form(self, parent: Any) -> None:
        frame = ttk.LabelFrame(parent, text="Record evidence location", padding=10)
        frame.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        frame.columnconfigure(1, weight=1)

        fields = (
            ("Item ID", self.item_id_var),
            ("Label", self.label_var),
            ("Category", self.category_var),
            ("X (m)", self.x_var),
            ("Y (m)", self.y_var),
            ("Z (m)", self.z_var),
            ("Description", self.description_var),
            ("Metadata JSON", self.metadata_var),
        )
        for row, (label, variable) in enumerate(fields):
            ttk.Label(frame, text=label).grid(
                row=row, column=0, sticky="w", padx=(0, 8), pady=3
            )
            ttk.Entry(frame, textvariable=variable).grid(
                row=row, column=1, sticky="ew", pady=3
            )
        ttk.Button(frame, text="Add evidence", command=self.add_evidence).grid(
            row=len(fields), column=0, columnspan=2, sticky="ew", pady=(8, 0)
        )

    def _build_actions(self, parent: Any) -> None:
        frame = ttk.LabelFrame(parent, text="Data and verification", padding=10)
        frame.grid(row=2, column=0, sticky="ew")
        frame.columnconfigure(0, weight=1)
        frame.columnconfigure(1, weight=1)

        buttons = (
            ("Import CSV", self.import_csv),
            ("Export CSV", self.export_csv),
            ("Verify integrity", self.verify_scene),
            ("Save JSON summary", self.export_summary),
            ("Export SVG plan", self.export_svg),
            ("Backup scene", self.backup_scene),
            ("Restore backup", self.restore_scene),
        )
        for index, (label, callback) in enumerate(buttons):
            ttk.Button(frame, text=label, command=callback).grid(
                row=index // 2, column=index % 2, sticky="ew", padx=3, pady=3
            )

    def _build_overview(self, parent: Any) -> None:
        summary = ttk.LabelFrame(parent, text="Scene overview", padding=10)
        summary.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        summary.columnconfigure(0, weight=1)
        ttk.Label(summary, textvariable=self.summary_var, justify="left", anchor="w").grid(
            row=0, column=0, sticky="ew"
        )

        plan_frame = ttk.LabelFrame(parent, text="Top-down XY plan view", padding=6)
        plan_frame.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        plan_frame.columnconfigure(0, weight=1)
        self.plan_canvas = tk.Canvas(
            plan_frame,
            height=300,
            background="#ffffff",
            highlightthickness=1,
            highlightbackground="#cbd5e1",
        )
        self.plan_canvas.grid(row=0, column=0, sticky="ew")
        self.plan_canvas.bind("<Configure>", self._redraw_plan)

        evidence_frame = ttk.LabelFrame(parent, text="Evidence records", padding=6)
        evidence_frame.grid(row=2, column=0, sticky="nsew")
        evidence_frame.rowconfigure(0, weight=1)
        evidence_frame.columnconfigure(0, weight=1)
        columns = ("item_id", "label", "category", "x", "y", "z")
        self.evidence_table = ttk.Treeview(
            evidence_frame,
            columns=columns,
            show="headings",
            height=12,
        )
        headings = (
            ("item_id", "Item ID", 120),
            ("label", "Label", 180),
            ("category", "Category", 110),
            ("x", "X (m)", 90),
            ("y", "Y (m)", 90),
            ("z", "Z (m)", 90),
        )
        for column, heading, width in headings:
            self.evidence_table.heading(column, text=heading)
            self.evidence_table.column(column, width=width, minwidth=70, stretch=True)
        self.evidence_table.grid(row=0, column=0, sticky="nsew")
        scrollbar = ttk.Scrollbar(
            evidence_frame, orient="vertical", command=self.evidence_table.yview
        )
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.evidence_table.configure(yscrollcommand=scrollbar.set)

    def _set_status(self, message: str) -> None:
        self.status_var.set(message)

    def _show_error(self, error: Exception) -> None:
        self._set_status(f"Error: {error}")
        messagebox.showerror("SCAPE", str(error), parent=self.root)

    def _require_scene(self) -> Scene:
        if self.current_scene is None:
            raise ValueError("Create or open a scene first.")
        return self.current_scene

    def refresh_scenes(self) -> None:
        try:
            scenes = self.repository.list_scenes()
            values = [scene["scene_id"] for scene in scenes]
            self.scene_combo.configure(values=values)
            selected = self.selected_scene_var.get()
            if selected in values:
                self._load_scene(selected)
            elif values:
                self.selected_scene_var.set(values[0])
                self._load_scene(values[0])
            else:
                self.selected_scene_var.set("")
                self.current_scene = None
                self._refresh_overview()
            self._set_status(f"Loaded scene list ({len(values)} scenes).")
        except _UI_ERRORS as exc:
            self._show_error(exc)

    def open_selected_scene(self, _event: Any = None) -> None:
        scene_id = self.selected_scene_var.get()
        if scene_id:
            try:
                self._load_scene(scene_id)
                self._set_status(f"Opened scene {scene_id}.")
            except _UI_ERRORS as exc:
                self._show_error(exc)

    def _load_scene(self, scene_id: str) -> None:
        self.current_scene = self.repository.load_scene(scene_id)
        self.scene_id_var.set(self.current_scene.scene_id)
        self.scene_title_var.set(self.current_scene.title)
        self._refresh_overview()

    def _refresh_overview(self) -> None:
        scene = self.current_scene
        for child in self.evidence_table.get_children():
            self.evidence_table.delete(child)
        if scene is None:
            self.summary_var.set("No scene selected.")
            self._redraw_plan()
            return

        for item in scene.evidence:
            position = item.position
            self.evidence_table.insert(
                "",
                "end",
                iid=item.item_id,
                values=(
                    item.item_id,
                    item.label,
                    item.category,
                    f"{position.x:g}",
                    f"{position.y:g}",
                    f"{position.z:g}",
                ),
            )

        result = reconstruct(scene)
        geometry = result["geometry"]
        centroid = geometry["centroid"]
        if centroid is None:
            centroid_text = "not available (no evidence points)"
            bounds_text = "not available"
        else:
            centroid_text = (
                f"X {centroid['x']:.3f} m, Y {centroid['y']:.3f} m, Z {centroid['z']:.3f} m"
            )
            bounds = geometry["bounds"]
            bounds_text = (
                f"X {bounds['min']['x']:.3f} to {bounds['max']['x']:.3f} m | "
                f"Y {bounds['min']['y']:.3f} to {bounds['max']['y']:.3f} m | "
                f"Z {bounds['min']['z']:.3f} to {bounds['max']['z']:.3f} m"
            )
        self.summary_var.set(
            f"Scene: {scene.scene_id}    |    {scene.title}\n"
            f"Evidence records: {len(scene.evidence)}    |    Units: metres    |    "
            f"Frame: {scene.coordinate_frame}\n"
            f"Centroid: {centroid_text}\n"
            f"Bounds: {bounds_text}"
        )
        self._redraw_plan()

    def _redraw_plan(self, _event: Any = None) -> None:
        if not hasattr(self, "plan_canvas"):
            return
        canvas = self.plan_canvas
        canvas.delete("all")
        width = max(canvas.winfo_width(), 480)
        height = max(canvas.winfo_height(), 260)
        margin = 48
        left, top = margin, margin
        right, bottom = width - margin, height - margin
        canvas.create_rectangle(left, top, right, bottom, outline="#94a3b8")
        scene = self.current_scene
        if scene is None or not scene.evidence:
            canvas.create_text(
                width / 2,
                height / 2,
                text="No evidence locations to plot",
                fill="#64748b",
                font=("Segoe UI", 11),
            )
            canvas.create_text(width / 2, height - 13, text="X (m)", fill="#475569")
            canvas.create_text(14, height / 2, text="Y (m)", fill="#475569", angle=90)
            return

        xs = [item.position.x for item in scene.evidence]
        ys = [item.position.y for item in scene.evidence]
        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)
        span_x = max(max_x - min_x, 1.0)
        span_y = max(max_y - min_y, 1.0)
        pad_x, pad_y = span_x * 0.08, span_y * 0.08
        min_x, max_x = min_x - pad_x, max_x + pad_x
        min_y, max_y = min_y - pad_y, max_y + pad_y
        span_x, span_y = max_x - min_x, max_y - min_y
        scale = min((right - left) / span_x, (bottom - top) / span_y)
        plot_width, plot_height = span_x * scale, span_y * scale
        origin_x = left + ((right - left) - plot_width) / 2
        origin_y = top + ((bottom - top) - plot_height) / 2

        def project(x: float, y: float) -> tuple[float, float]:
            return origin_x + (x - min_x) * scale, origin_y + (max_y - y) * scale

        for index in range(1, 5):
            gx = origin_x + plot_width * index / 5
            gy = origin_y + plot_height * index / 5
            canvas.create_line(gx, top, gx, bottom, fill="#e2e8f0")
            canvas.create_line(left, gy, right, gy, fill="#e2e8f0")

        for item in scene.evidence:
            x, y = project(item.position.x, item.position.y)
            canvas.create_oval(x - 5, y - 5, x + 5, y + 5, fill="#b91c1c", outline="white")
            canvas.create_text(
                x + 9,
                y - 9,
                text=item.item_id,
                anchor="sw",
                fill="#0f172a",
                font=("Segoe UI", 8),
            )
        canvas.create_text(width / 2, height - 13, text="X (m)", fill="#475569")
        canvas.create_text(14, height / 2, text="Y (m)", fill="#475569", angle=90)
        canvas.create_text(
            right,
            14,
            text="XY projection only; Z values are shown in the evidence table.",
            anchor="e",
            fill="#64748b",
            font=("Segoe UI", 8),
        )

    def create_scene(self) -> None:
        try:
            scene = Scene(
                scene_id=self.scene_id_var.get().strip(),
                title=self.scene_title_var.get().strip(),
            )
            self.repository.create_scene(scene)
            self.refresh_scenes()
            self.selected_scene_var.set(scene.scene_id)
            self._load_scene(scene.scene_id)
            self._set_status(f"Created scene {scene.scene_id}.")
        except _UI_ERRORS as exc:
            self._show_error(exc)

    def add_evidence(self) -> None:
        try:
            scene = self._require_scene()
            metadata = loads_json_object(self.metadata_var.get(), field_name="Metadata JSON")
            item = EvidenceItem(
                item_id=self.item_id_var.get().strip(),
                label=self.label_var.get().strip(),
                category=self.category_var.get().strip(),
                position=Point3D(
                    float(self.x_var.get()),
                    float(self.y_var.get()),
                    float(self.z_var.get()),
                ),
                description=self.description_var.get(),
                metadata=metadata,
            )
            updated = self.repository.add_evidence(scene.scene_id, item)
            self.current_scene = updated
            self._refresh_overview()
            self._set_status(f"Recorded {item.item_id} in {scene.scene_id}.")
        except _UI_ERRORS as exc:
            self._show_error(exc)

    def import_csv(self) -> None:
        try:
            scene = self._require_scene()
            source = filedialog.askopenfilename(
                parent=self.root,
                title="Select survey CSV",
                filetypes=(("CSV files", "*.csv"), ("All files", "*.*")),
            )
            if not source:
                return
            items = load_evidence_csv(source)
            updated = self.repository.add_evidence_batch(scene.scene_id, items)
            self.current_scene = updated
            self._refresh_overview()
            self._set_status(f"Imported {len(items)} evidence records.")
        except _UI_ERRORS as exc:
            self._show_error(exc)

    def export_csv(self) -> None:
        try:
            scene = self._require_scene()
            destination = filedialog.asksaveasfilename(
                parent=self.root,
                title="Export evidence CSV",
                defaultextension=".csv",
                filetypes=(("CSV files", "*.csv"),),
            )
            if not destination:
                return
            output = write_new_text(destination, dump_evidence_csv(scene))
            self._set_status(f"CSV exported to {output}.")
        except _UI_ERRORS as exc:
            self._show_error(exc)

    def backup_scene(self) -> None:
        try:
            scene = self._require_scene()
            destination = filedialog.asksaveasfilename(
                parent=self.root,
                title="Create native scene backup",
                defaultextension=".scape-backup.json",
                filetypes=(("SCAPE backup", "*.scape-backup.json"), ("JSON files", "*.json")),
            )
            if not destination:
                return
            output = self.repository.backup_scene(scene.scene_id, destination)
            audit = self.repository.verify_integrity(scene.scene_id)
            self._set_status(
                f"Backup created: {output} | {audit['event_count']} events | "
                f"head {audit['head_hash'][:12]}"
            )
        except _UI_ERRORS as exc:
            self._show_error(exc)

    def restore_scene(self) -> None:
        try:
            source = filedialog.askopenfilename(
                parent=self.root,
                title="Select native SCAPE backup",
                filetypes=(("SCAPE backup", "*.scape-backup.json"), ("JSON files", "*.json")),
            )
            if not source:
                return
            restored = self.repository.restore_scene(source)
            self.refresh_scenes()
            self.selected_scene_var.set(restored.scene_id)
            self._load_scene(restored.scene_id)
            self._set_status(f"Restored {restored.scene_id}; original event history preserved.")
        except _UI_ERRORS as exc:
            self._show_error(exc)

    def verify_scene(self) -> None:
        try:
            scene = self._require_scene()
            audit = self.repository.verify_integrity(scene.scene_id)
            self._set_status(
                f"Integrity valid | {audit['event_count']} events | "
                f"head {audit['head_hash']}"
            )
            messagebox.showinfo(
                "Integrity verification",
                f"Scene: {scene.scene_id}\n"
                f"Result: valid\n"
                f"Events: {audit['event_count']}\n"
                f"Head hash: {audit['head_hash']}",
                parent=self.root,
            )
        except _UI_ERRORS as exc:
            self._show_error(exc)

    def export_summary(self) -> None:
        try:
            scene = self._require_scene()
            destination = filedialog.asksaveasfilename(
                parent=self.root,
                title="Save spatial summary",
                defaultextension=".json",
                filetypes=(("JSON files", "*.json"),),
            )
            if not destination:
                return
            rendered = json.dumps(
                reconstruct(scene), ensure_ascii=False, indent=2, allow_nan=False
            ) + "\n"
            output = write_new_text(destination, rendered)
            self._set_status(f"Spatial summary exported to {output}.")
        except _UI_ERRORS as exc:
            self._show_error(exc)

    def export_svg(self) -> None:
        try:
            scene = self._require_scene()
            destination = filedialog.asksaveasfilename(
                parent=self.root,
                title="Export XY plan view",
                defaultextension=".svg",
                filetypes=(("SVG files", "*.svg"),),
            )
            if not destination:
                return
            output = write_new_text(destination, render_plan_view(scene))
            self._set_status(f"SVG plan view exported to {output}.")
        except _UI_ERRORS as exc:
            self._show_error(exc)


def _run_desktop_self_test() -> int:
    """Exercise the desktop widgets and repository using only temporary synthetic data."""
    if tk is None:
        return 2

    root = None
    try:
        with tempfile.TemporaryDirectory(prefix="scape-desktop-self-test-") as folder:
            root = tk.Tk()
            root.withdraw()
            source_repository = SceneRepository(Path(folder) / "source")
            app = ScapeDesktop(root, source_repository)

            app.scene_id_var.set("desktop-smoke")
            app.scene_title_var.set("Synthetic desktop self-test")
            app.create_scene()
            app.item_id_var.set("marker-001")
            app.label_var.set("Synthetic marker")
            app.category_var.set("marker")
            app.x_var.set("1")
            app.y_var.set("2")
            app.z_var.set("3")
            app.description_var.set("Synthetic GUI smoke test")
            app.metadata_var.set('{"source":"desktop-self-test"}')
            app.add_evidence()
            root.update_idletasks()

            if app.current_scene is None or len(app.evidence_table.get_children()) != 1:
                raise ValueError("Desktop did not display the created evidence record.")

            source_audit = source_repository.verify_integrity("desktop-smoke")
            backup_path = Path(folder) / "desktop-smoke.scape-backup.json"
            source_repository.backup_scene("desktop-smoke", backup_path)
            restored_repository = SceneRepository(Path(folder) / "restored")
            restored_repository.restore_scene(backup_path)
            restored_audit = restored_repository.verify_integrity("desktop-smoke")
            if source_audit["head_hash"] != restored_audit["head_hash"]:
                raise ValueError("Desktop self-test backup/restore changed the audit chain.")

        sys.stdout.write("SCAPE desktop self-test passed.\n")
        return 0
    except _UI_ERRORS as exc:
        sys.stderr.write(f"SCAPE desktop self-test failed: {exc}\n")
        return 2
    finally:
        if root is not None:
            try:
                root.destroy()
            except tk.TclError:
                pass

def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="scape-desktop",
        description="Open the local SCAPE desktop workspace.",
    )
    parser.add_argument(
        "--data-dir",
        default=os.environ.get("SCAPE_DATA_DIR", "./data/scenes"),
        help="directory for local scene JSON files",
    )
    checks = parser.add_mutually_exclusive_group()
    checks.add_argument(
        "--check",
        action="store_true",
        help="check Tkinter availability without opening a window",
    )
    checks.add_argument(
        "--self-test",
        action="store_true",
        help="run a hidden-window synthetic desktop, scene and backup/restore test",
    )
    args = parser.parse_args(argv)

    if tk is None or ttk is None:
        sys.stderr.write(
            "Tkinter is not available in this Python installation. "
            "Install a Python distribution with Tcl/Tk support. "
            f"Details: {_TK_IMPORT_ERROR}\n"
        )
        return 2

    if args.check:
        sys.stdout.write("Tkinter desktop support is available.\n")
        return 0

    if args.self_test:
        return _run_desktop_self_test()

    try:
        root = tk.Tk()
    except tk.TclError as exc:
        sys.stderr.write(
            "Cannot open the SCAPE desktop window. Check that a desktop session is available. "
            f"Details: {exc}\n"
        )
        return 2

    ScapeDesktop(root, SceneRepository(args.data_dir))
    root.mainloop()
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
