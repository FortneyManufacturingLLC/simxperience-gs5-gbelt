# SPDX-License-Identifier: GPL-3.0-only
"""Generate the GLB asset and viewer manifest for the GS-5 G-Seat and G-Belt.

Run from the repository root::

    uv run python tools/generate_viewer.py
    python ../hardware-viewer/tools/build_viewer.py viewer.json

Writes ``models/gs5-gbelt.glb`` (one toggleable node per layer, one primitive
per material family) and ``viewer.json``.  The manifest's ``build.outputs``
point the shared hardware-viewer builder at ``docs/index.html`` and
``exports/simxperience-gs5-gbelt-viewer.html``.
"""
from __future__ import annotations

import argparse
import json
import struct
import tempfile
from pathlib import Path

import numpy as np
from build123d import export_stl
from pygltflib import (
    GLTF2,
    Accessor,
    Asset,
    Attributes,
    Buffer,
    BufferView,
    Material,
    Mesh,
    Node,
    PbrMetallicRoughness,
    Primitive,
    Scene,
)

from simxperience_gs5_gbelt.model import NODES, NODE_ORDER, build_instances
from simxperience_gs5_gbelt.params import GBELT, GS5

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "models"
GLB_PATH = MODELS / "gs5-gbelt.glb"
GLB_REL = "models/gs5-gbelt.glb"
MANIFEST = ROOT / "viewer.json"

#: part key -> material family
MATERIAL_FAMILY: dict[str, str] = {
    "gs5-back-shell": "composite",
    "gs5-headrest": "composite",
    "gs5-spine": "composite",
    "gs5-seat-pan": "composite",
    "gs5-side-bolster": "composite",
    "gs5-wing-inner": "composite",
    "gs5-wing-outer": "composite",
    "gs5-harness-trim": "rubber",
    "gs5-sheet-bolt": "fastener_black",
    "gs5-mount-pad": "skid",
    "gs5-rear-bracket-left": "skid",
    "gs5-rear-bracket-right": "skid",
    "gs5-floor-bracket": "skid",
    "gs5-front-bracket": "skid",
    "gs5-back-panel": "panel",
    "gs5-back-panel-screw": "fastener_black",
    "gs5-seat-panel": "panel",
    "gs5-seat-panel-screw": "fastener_black",
    "gs5-drive-upper": "drive",
    "gs5-drive-lower": "drive",
    "gs5-drive-seat": "drive",
    "gs5-fan": "fan_black",
    "gs5-module-badge": "logo_silver",
    "gs5-cable": "cable",
    "gs5-connector": "fan_black",
    "gbelt-hood": "gbelt_black",
    "gbelt-endcap-left": "gbelt_black",
    "gbelt-endcap-right": "gbelt_black",
    "gbelt-logo-plate": "gbelt_plate",
    "gbelt-logo-screw": "fastener_black",
    "gbelt-bay-roller": "steel",
    "gbelt-top-screw": "gbelt_black",
    "gbelt-foot": "rubber",
    "gbelt-tall-fastener": "fastener_steel",
    "gbelt-port-trim": "rubber",
    "gbelt-cable-grommet": "rubber",
    "gbelt-cable": "cable",
    "gbelt-logo-gbelt": "logo_silver",
    "gbelt-logo-simxperience": "logo_silver",
    "gbelt-belt": "webbing_red",
    "gbelt-belt-pad": "webbing_black",
    "gbelt-belt-tip": "webbing_black",
}

#: material family -> (name suffix, linear RGB, metallic, roughness)
MATERIALS: dict[str, tuple[str, tuple[float, float, float], float, float]] = {
    "composite": ("gs5_coated_sheet_aluminium", (0.016, 0.016, 0.018), 0.35, 0.46),
    "anodized": ("gs5_clear_anodized", (0.31, 0.32, 0.34), 0.78, 0.36),
    "bracket": ("gs5_bracket_aluminium", (0.27, 0.28, 0.30), 0.74, 0.38),
    "skid": ("mount_black_anodized", (0.026, 0.027, 0.031), 0.58, 0.42),
    "panel": ("panel_graphite_coated_aluminium", (0.115, 0.120, 0.130), 0.62, 0.40),
    "panel_trim": ("panel_graphite_trim", (0.055, 0.058, 0.066), 0.68, 0.34),
    "fastener_black": ("fastener_black_oxide", (0.026, 0.027, 0.031), 0.76, 0.34),
    "drive": ("drive_bronze_grey_casting", (0.115, 0.096, 0.082), 0.40, 0.48),
    "fan_black": ("fan_black_polymer", (0.017, 0.017, 0.021), 0.22, 0.46),
    "logo_silver": ("logo_brushed_silver", (0.78, 0.79, 0.80), 0.88, 0.24),
    "cable": ("cable_braided_black", (0.012, 0.012, 0.014), 0.0, 0.84),
    "gbelt_black": ("gbelt_satin_black", (0.017, 0.018, 0.021), 0.26, 0.43),
    "gbelt_plate": ("gbelt_logo_plate_satin", (0.011, 0.012, 0.014), 0.30, 0.36),
    "steel": ("roller_steel", (0.55, 0.56, 0.58), 0.90, 0.28),
    "rubber": ("rubber_black", (0.010, 0.010, 0.012), 0.0, 0.90),
    "fastener_steel": ("fastener_zinc_steel", (0.44, 0.45, 0.47), 0.84, 0.32),
    "webbing_red": ("harness_red_webbing", (0.60, 0.028, 0.020), 0.0, 0.84),
    "webbing_black": ("harness_black_webbing", (0.014, 0.014, 0.016), 0.0, 0.88),
}

# Explode lift per node (0..1 of the viewer's explode range).
EXPLODE: dict[str, float] = {
    "gs5_shell": 0.0,
    "gs5_mount": 0.10,
    "gs5_back_panels": 0.28,
    "gs5_seat_panels": 0.20,
    "gs5_drive": 0.42,
    "gbelt_housing": 0.55,
    "gbelt_logo": 0.62,
    "gbelt_belts": 0.78,
}

NODE_CONTROLS: dict[str, tuple[str, str, bool]] = {
    "gs5_shell": ("GS-5 G-Seat", "Bent sheet-aluminium seat - 3 mm back sheet, separate bolted headrest, folded pan, side bolsters with cut-out, 2-segment shoulder wings, harness trims, spine, bolts", True),
    "gs5_mount": ("GS-5 G-Seat", "Mount - supplied slotted L-channel floor bracket, 2 formed front brackets, reclined rear brackets (4X O9), rear pad", True),
    "gs5_back_panels": ("GS-5 G-Seat", "Back pressure plates - 2 flat 5 mm coated plates with circular puck knock-outs and screws", True),
    "gs5_seat_panels": ("GS-5 G-Seat", "Seat pressure plates - 2 flat 5 mm coated plates with circular puck knock-outs and screws", True),
    "gs5_drive": ("GS-5 G-Seat", "Drive - 4 rear modules + 2 under-seat modules, fans, GS-5 badges, looms, connectors", True),
    "gbelt_housing": ("G-Belt", "Housing - 425 mm wedge hood, end caps, logo plate, rollers, screws, feet, cables", True),
    "gbelt_logo": ("G-Belt", "Wordmarks - raised G-BELT and SIMXPERIENCE lettering", True),
    "gbelt_belts": ("G-Belt harness (not included)", "Belt tails - two 72 mm red harness tails with label patches and folded ends (optional, not included with G-Belt)", False),
}

#: section -> list of node ids, used to keep controls grouped in the sidebar
SECTIONS: tuple[str, ...] = ("GS-5 G-Seat", "G-Belt", "G-Belt harness (not included)")


def _tessellate(shapes, linear_mm: float, angular: float):
    """Return (positions Nx3, normals Nx3) in the glTF Y-up metre frame."""
    positions = []
    normals = []
    solids: list = []
    for shape in shapes:
        solid_list = shape.solids()
        solids.extend(solid_list if solid_list else [shape])
    with tempfile.TemporaryDirectory(prefix="gs5-gbelt-viewer-") as tmp:
        for index, solid in enumerate(solids):
            stl_path = Path(tmp) / f"shape_{index}.stl"
            export_stl(solid, str(stl_path), tolerance=linear_mm, angular_tolerance=angular)
            blob = stl_path.read_bytes()
            count = struct.unpack_from("<I", blob, 80)[0]
            records = np.frombuffer(
                blob,
                dtype=np.dtype([("normal", "<f4", (3,)), ("verts", "<f4", (3, 3)), ("attr", "<u2")]),
                count=count,
                offset=84,
            )
            pts = records["verts"].astype(np.float64).reshape(-1, 3)
            nrm = records["normal"].astype(np.float64)
            # model mm (X right, Y rearward, Z up) -> glTF metres (Y up, +Z = driver-facing front)
            gpts = np.column_stack([pts[:, 0], pts[:, 2], -pts[:, 1]]) / 1000.0
            gn = np.column_stack([nrm[:, 0], nrm[:, 2], -nrm[:, 1]])
            positions.append(gpts)
            normals.append(np.repeat(gn, 3, axis=0))
    if not positions:
        return np.zeros((0, 3), dtype=np.float32), np.zeros((0, 3), dtype=np.float32)
    pos = np.vstack(positions).astype(np.float32)
    nrm = np.vstack(normals).astype(np.float32)
    nrm = nrm / np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
    return pos, nrm.astype(np.float32)


def write_glb(instances, path: Path, linear_mm: float, angular: float) -> None:
    """Write the combined GLB: top-level node per layer, one primitive per material."""
    g = GLTF2()
    blob = bytearray()

    def add_view(data: bytes, target: int) -> int:
        while len(blob) % 4:
            blob.append(0)
        offset = len(blob)
        blob.extend(data)
        g.bufferViews.append(BufferView(buffer=0, byteOffset=offset, byteLength=len(data), target=target))
        return len(g.bufferViews) - 1

    node_shapes: dict[str, dict[str, list]] = {name: {} for name in NODE_ORDER}
    for inst in instances:
        if inst.group not in node_shapes:
            raise KeyError(f"instance {inst.name} uses unknown node {inst.group}")
        family = MATERIAL_FAMILY[inst.part_key]
        node_shapes[inst.group].setdefault(family, []).append(inst.body)

    root_children = []
    tri_total = 0
    mat_cache: dict[str, int] = {}
    for node_name in NODE_ORDER:
        families = node_shapes[node_name]
        if not families:
            raise RuntimeError(f"viewer node {node_name} has no geometry")
        primitives = []
        for family in sorted(families):
            mat_suffix, rgb, metallic, roughness = MATERIALS[family]
            mat_name = f"gs5gbelt_{mat_suffix}"
            pos, nrm = _tessellate(families[family], linear_mm, angular)
            tri_total += len(pos) // 3
            pv = add_view(pos.tobytes(), 34962)
            nv = add_view(nrm.tobytes(), 34962)
            g.accessors.append(
                Accessor(
                    bufferView=pv,
                    componentType=5126,
                    count=len(pos),
                    type="VEC3",
                    min=[float(v) for v in pos.min(axis=0)],
                    max=[float(v) for v in pos.max(axis=0)],
                )
            )
            g.accessors.append(Accessor(bufferView=nv, componentType=5126, count=len(nrm), type="VEC3"))
            if mat_name not in mat_cache:
                g.materials.append(
                    Material(
                        name=mat_name,
                        pbrMetallicRoughness=PbrMetallicRoughness(
                            baseColorFactor=[rgb[0], rgb[1], rgb[2], 1.0],
                            metallicFactor=metallic,
                            roughnessFactor=roughness,
                        ),
                        doubleSided=True,
                    )
                )
                mat_cache[mat_name] = len(g.materials) - 1
            primitives.append(
                Primitive(
                    attributes=Attributes(POSITION=len(g.accessors) - 2, NORMAL=len(g.accessors) - 1),
                    material=mat_cache[mat_name],
                    mode=4,
                )
            )
        g.meshes.append(Mesh(name=f"{node_name}_mesh", primitives=primitives))
        g.nodes.append(Node(name=node_name, mesh=len(g.meshes) - 1))
        root_children.append(len(g.nodes) - 1)

    root_name = "simxperience_gs5_gbelt"
    root_index = len(g.nodes)
    g.nodes.append(
        Node(
            name=root_name,
            children=root_children,
            extras={
                "product": "SimXperience GS-5 G-Seat + G-Belt",
                "frame": "GS-5 frame mm +X right, +Y rearward, +Z up -> glTF metres Y-up, +Z driver-facing front",
                "placements": {"gs5": "at origin", "gbelt": "local origin at (0, 608.0, 821.9) mm on the GS-5 rear pad"},
            },
        )
    )
    g.scenes.append(Scene(name=root_name, nodes=[root_index]))
    g.scene = 0
    g.assets = [Asset(version="2.0", generator="simxperience-gs5-gbelt tools/generate_viewer.py")]
    g.buffers = [Buffer(byteLength=len(blob))]
    g.set_binary_blob(bytes(blob))
    path.parent.mkdir(parents=True, exist_ok=True)
    g.save_binary(str(path))
    print(
        f"wrote {path.relative_to(ROOT)} ({len(blob) / 1e6:.2f} MB, {tri_total} triangles, "
        f"{len(root_children)} nodes, {len(g.materials)} materials)"
    )


def _manifest() -> dict:
    controls: list[dict] = []
    for section in SECTIONS:
        for node in NODES:
            sec, label, default = NODE_CONTROLS[node]
            if sec != section:
                continue
            controls.append(
                {
                    "id": f"show_{node}",
                    "type": "checkbox",
                    "label": label,
                    "section": section,
                    "default": default,
                }
            )

    layers = [
        {
            "id": f"{node}_layer",
            "glb": GLB_REL,
            "node": node,
            "when": {f"show_{node}": True},
            "explode": EXPLODE[node],
        }
        for node in NODE_ORDER
    ]

    def preset(pid: str, label: str, description: str, visible: set[str], view: str) -> dict:
        values = {f"show_{node}": node in visible for node in NODES}
        return {
            "id": pid,
            "label": label,
            "description": description,
            "view": view,
            "controls": values,
        }

    all_nodes = set(NODES)
    gs5_nodes = {n for n in NODES if n.startswith("gs5_")}
    gbelt_all = {"gbelt_housing", "gbelt_logo", "gbelt_belts"}
    gbelt_body = {"gbelt_housing", "gbelt_logo"}
    presets = [
        preset(
            "stack-complete",
            "GS-5 + G-Belt - complete (front 3/4)",
            "Complete stack as shipped: GS-5 G-Seat with all four pressure panels, rear drive modules and mounting "
            "hardware, with the G-Belt bolted behind the headrest via the 100.6 mm centreline holes. "
            "654.5 x 712.4 x 1002 mm overall. Harness tails are off (harness not included).",
            gs5_nodes | gbelt_body,
            "front34",
        ),
        preset(
            "stack-rear",
            "GS-5 + G-Belt - rear 3/4",
            "Rear view of the stack: G-BELT logo face, 425 mm wedge housing, the bent sheet-aluminium GS-5 seat with its "
            "rear brackets (345 x 270 mm hole pattern), four drive modules with fans, under-seat modules and the slotted "
            "L-channel floor bracket. Optional belt tails off.",
            gs5_nodes | gbelt_body,
            "rear",
        ),
        preset(
            "stack-belts",
            "GS-5 + G-Belt - with belt tails",
            "The combined stack with the optional 72 mm red belt tails shown emerging from the G-Belt's two belt ports "
            "and hanging behind the GS-5 drive modules.",
            all_nodes,
            "rear",
        ),
        preset(
            "gs5-front",
            "GS-5 only - front 3/4",
            "GS-5 G-Seat alone: 654.5 mm across the bent shoulder wings, 1002 mm tall, 667 mm deep; Kirkey-style sheet-"
            "aluminium seat with bolted headrest, harness slots, bolster cut-outs, four graphite pressure plates and "
            "formed front brackets.",
            gs5_nodes,
            "front34",
        ),
        preset(
            "gs5-rear",
            "GS-5 only - rear 3/4",
            "GS-5 rear: four actuator modules with fan grilles and GS-5 badges, rear mounting pad, reclined mounting "
            "brackets with 4X O9 holes on 345 x 270 mm, and the supplied slotted L-channel floor bracket.",
            gs5_nodes,
            "rear",
        ),
        preset(
            "gs5-shell",
            "GS-5 shell only",
            "Monocoque-free sheet construction: 3 mm bent back sheet, separate headrest, overlay spine, two-segment bent "
            "shoulder wings, bolted side bolsters with triangular cut-outs, folded pan and harness trims.",
            {"gs5_shell"},
            "front34",
        ),
        preset(
            "gs5-drive",
            "GS-5 modules + looms",
            "Four rear drive modules (two with cooling fans), two under-seat modules, raised GS-5 badges and the four "
            "rear cable looms with inline connectors; panels and mount hidden.",
            {"gs5_shell", "gs5_drive"},
            "rear",
        ),
        preset(
            "gbelt-rear",
            "G-Belt only - rear (logo side)",
            "G-Belt alone with the optional belt tails shown, 429 x 104.4 x 151.1 mm device envelope (belts excluded): "
            "satin wedge housing, G-BELT logo plate, raised SIMXPERIENCE + G-BELT wordmarks, cables and two 72 mm belt tails.",
            gbelt_all,
            "rear",
        ),
        preset(
            "gbelt-body",
            "G-Belt only - no belts",
            "G-Belt housing as shipped: 425 mm recessed hole-plane width with 2 mm end caps to 429 mm overall, recessed M6 "
            "side bracket holes (39.2 mm from the tall face, 111.8 mm pitch, lower hole 16.6 mm above the bottom), and two "
            "M6 headrest holes 100.6 mm apart with the lower hole 18.4 mm above the bottom.",
            gbelt_body,
            "rear",
        ),
        preset(
            "gbelt-side",
            "G-Belt only - side profile",
            "Side profile of the G-Belt wedge: 145 mm shell height, 104.4 mm deep, 2 mm recessed side holes, belt "
            "port and cable exit.",
            gbelt_body,
            "side",
        ),
    ]

    return {
        "schema": "fortney.hardware-viewer/v1",
        "page": {
            "title": "SimXperience GS-5 G-Seat + G-Belt - Interactive Reference | FortneyMFG",
            "eyebrow": ["Open reference", "build123d", "CERN-OHL-S-2.0"],
            "kicker": "SIMXPERIENCE / GS-5 G-SEAT + G-BELT",
            "heading_html": "SimXperience <span>GS-5 + G-Belt</span>",
            "lead_html": (
                "Open reference models of the <strong>SimXperience GS-5 G-Seat</strong> and "
                "<strong>G-Belt</strong> dual-axis active seat-belt tensioner in Python/build123d, shown together "
                "as they bolt up. The GS-5 is a Kirkey-style bent sheet-aluminium seat: <strong>654.5 &times; 667 &times; 1002 mm</strong> (25.77 &times; 26.26 "
                "&times; 39.45 in) with a <strong>345 &times; 270 mm</strong> 4X O9 mounting-hole pattern, four "
                "pressure panels and six drive modules. The G-Belt is <strong>429 &times; 104.4 &times; 151.1 mm</strong> "
                "(16.89 &times; 4.11 &times; 5.95 in) with a 425 mm recessed hole-plane width, 4X M6 side bracket holes and 2X M6 "
                "headrest holes on a 100.6 mm pitch. All 35 dimension callouts across the two sheets and the "
                "drill template are registered and checked in <code>simxperience_gs5_gbelt.callouts</code>. "
                "G-Belt mounts on the GS-5's middle and lowest centreline holes behind the headrest &mdash; "
                "a planning reference, <strong>not for fabrication</strong>."
            ),
            "specs": [
                {"label": "GS-5 envelope", "value": "654.5 &times; 667 &times; 1002 mm"},
                {"label": "GS-5 bracket", "value": "4X O9 THRU on 345 &times; 270 mm"},
                {"label": "G-Belt envelope", "value": "429 &times; 104.4 &times; 151.1 mm"},
                {"label": "Stack overall", "value": "654.5 &times; 712.4 &times; 1002 mm"},
            ],
            "hints": [
                "Drag to orbit",
                "Scroll to zoom",
                "Toggle GS-5 / G-Belt layers",
                "Try Explode",
            ],
            "mark_html": "FortneyMFG <span class=\"sep\">/</span> SimXperience GS-5 + G-Belt",
            "note_html": (
                "<strong>Unofficial community reference</strong> &mdash; not affiliated with, sponsored by or endorsed by "
                "SimXperience. The GS-5 654.5 &times; 667 &times; 1002 mm envelope, 480.2 / 420.8 mm shell widths, "
                "345 &times; 270 mm 4X O9 hole pattern, 355.6 &times; 252.4 mm secondary pattern, 82.9 / 458.4 mm "
                "bracket datums, 71.5 / 151.8 mm base heights, and the G-Belt 429 &times; 104.4 &times; 151.1 mm "
                "envelope, 425 mm recessed hole-plane width / 2 mm recess, 39.2 mm side-hole offset, 111.8 mm "
                "side-hole pitch, 16.6 mm lower side-hole height, 18.4 mm lower headrest-hole height, 100.6 mm "
                "headrest pitch (3.96 in), 54.9 mm belt-exit height, and 51.2 / 42.6 mm cable-exit datums are "
                "SimXperience's published numbers. The 50.8 / 100.6 / 36.5 mm centreline-hole datums come from "
                "SimXperience's G-Belt / GS-5 drill template. Shell contours, wing sweep, panel sizes, drive "
                "modules, mount brackets, logo plate, wordmark lettering, belt tails and cable tails are this repository's "
                "reconstruction &mdash; verify before cutting metal. Datums live in "
                "<code>simxperience_gs5_gbelt.fit</code>; see <code>docs/PRODUCT_RESEARCH.md</code>."
            ),
            "count_noun": "bodies visible",
            "stage_badge": "GS-5 G-Seat + G-Belt / build123d / open reference",
        },
        "controls": controls,
        "layers": layers,
        "presets": presets,
        "explode": {"enabled": True, "max_mm": 560, "label": "Explode"},
        "camera": {
            "fov": 30,
            "default_view": "front34",
            "views": {
                "front34": {"label": "3/4 Front", "theta": 0.56, "phi": 0.19, "zoom": 1.0},
                "rear": {"label": "3/4 Rear (G-Belt)", "theta": 2.64, "phi": 0.20, "zoom": 1.0},
                "front": {"label": "Front (panels)", "theta": 0.0, "phi": 0.10, "zoom": 1.0},
                "side": {"label": "Side", "theta": 1.57, "phi": 0.10, "zoom": 1.0},
            },
            "view_order": ["front34", "rear", "front", "side", "iso", "top"],
            "auto_fit_controls": True,
            "zoom_min_m": 0.05,
            "zoom_max_m": 8.0,
        },
        "build": {
            "outputs": ["docs/index.html", "exports/simxperience-gs5-gbelt-viewer.html"],
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--linear", type=float, default=0.35, help="linear tessellation tolerance (mm)")
    parser.add_argument("--angular", type=float, default=0.42, help="angular tolerance (rad)")
    args = parser.parse_args()

    instances = build_instances(GS5, GBELT, assembly="combined", include_belts=True)
    write_glb(instances, GLB_PATH, linear_mm=args.linear, angular=args.angular)
    MANIFEST.write_text(json.dumps(_manifest(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {MANIFEST.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
