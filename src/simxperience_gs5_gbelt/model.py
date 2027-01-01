# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Assembly, unique-part and BOM views of the GS-5 G-Seat + G-Belt models."""
from __future__ import annotations

from build123d import Compound

from . import body as B
from .geom import AssemblyInstance, translated
from .params import GBELT, GS5, GBeltSpec, Gs5Spec

#: Viewer / export node order.
NODE_ORDER: tuple[str, ...] = (
    "gs5_shell",
    "gs5_mount",
    "gs5_back_panels",
    "gs5_seat_panels",
    "gs5_drive",
    "gbelt_housing",
    "gbelt_logo",
    "gbelt_belts",
)
NODES: tuple[str, ...] = NODE_ORDER

ASSEMBLIES: tuple[str, ...] = ("gs5", "gbelt", "combined")

PART_NAMES: dict[str, str] = {
    "gs5-shell": "GS-5 monocoque shell with headrest, shoulder wings, harness slots and centre spine",
    "gs5-mount-pad": "GS-5 rear headrest mounting pad with three O8 (5/16 in) centreline G-Belt / headrest holes",
    "gs5-rear-bracket-left": "GS-5 left rear mounting bracket plate (2X O9 main holes + 2X O8 secondary holes, 48.3 mm inset)",
    "gs5-rear-bracket-right": "GS-5 right rear mounting bracket plate (2X O9 main holes + 2X O8 secondary holes, 48.3 mm inset)",
    "gs5-floor-skid": "GS-5 supplied floor bracket / skid with five longitudinal adjustment slots",
    "gs5-pedestal": "GS-5 front floor pedestal pod, 71.5 mm tall, with lightening window",
    "gs5-base-beam": "GS-5 front base crossmember, Z = 71.5..151.8 mm, with three centreline holes",
    "gs5-gusset": "GS-5 rear triangular skid gusset",
    "gs5-back-panel": "GS-5 back pressure panel (5 mm aluminium plate, 150 x 450 mm)",
    "gs5-panel-boss": "GS-5 back pressure panel raised circular boss and hub",
    "gs5-back-panel-screw": "GS-5 back pressure panel button-head fastener",
    "gs5-seat-panel": "GS-5 seat-bottom pressure panel (5 mm aluminium plate, 150 x 320 mm)",
    "gs5-seat-panel-screw": "GS-5 seat pressure panel button-head fastener",
    "gs5-drive-upper": "GS-5 upper rear drive module housing with fan recess",
    "gs5-drive-lower": "GS-5 lower rear drive module housing",
    "gs5-drive-seat": "GS-5 under-seat drive module housing",
    "gs5-fan": "GS-5 upper drive module cooling fan shroud, hub and 7-blade rotor",
    "gs5-module-badge": "GS-5 raised module badge lettering",
    "gs5-cable": "GS-5 rear drive-module cable loom",
    "gs5-connector": "GS-5 rear cable inline connector block",
    "gbelt-hood": "G-Belt wedge housing core (425 mm hole-plane width, 145 mm shell height, 100.8 mm shell depth)",
    "gbelt-endcap-left": "G-Belt left end cap (2 mm recessed side-hole plane) with two M6 side bracket holes",
    "gbelt-endcap-right": "G-Belt right end cap (2 mm recessed side-hole plane) with two M6 side bracket holes",
    "gbelt-logo-plate": "G-Belt raised logo plate on the rear-facing wedge face",
    "gbelt-logo-screw": "G-Belt logo plate button-head screw",
    "gbelt-bay-roller": "G-Belt belt-exit bay roller",
    "gbelt-top-screw": "G-Belt top cover screw cap",
    "gbelt-foot": "G-Belt rubber foot",
    "gbelt-tall-fastener": "G-Belt tall-face flush screw and washer",
    "gbelt-port-trim": "G-Belt optional belt-tail exit trim under the logo face",
    "gbelt-cable-grommet": "G-Belt underside O24 x O16 cable-exit grommet (51.2 mm outer pair span)",
    "gbelt-cable": "G-Belt braided cable tail",
    "gbelt-logo-gbelt": "G-Belt raised G-BELT wordmark",
    "gbelt-logo-simxperience": "G-Belt raised SIMXPERIENCE wordmark",
    "gbelt-belt": "G-Belt 72 mm red harness belt tail (fits 75 mm / 3 in maximum belt width)",
    "gbelt-belt-pad": "G-Belt belt label / stitch patch",
    "gbelt-belt-tip": "G-Belt belt folded end tab",
}


def part_display_name(part_key: str) -> str:
    return PART_NAMES.get(part_key, part_key)


def _add(rows: list[AssemblyInstance], name: str, part_key: str, group: str, body) -> None:
    rows.append(AssemblyInstance(name, part_key, group, body))


def build_gs5_instances(spec: Gs5Spec = GS5) -> list[AssemblyInstance]:
    """Every placed GS-5 body in the GS-5 frame."""
    rows: list[AssemblyInstance] = []
    _add(rows, "gs5-shell", "gs5-shell", "gs5_shell", B.build_gs5_shell(spec))

    # mounting pad, reclined rear brackets, skid, pedestals and gussets
    _add(rows, "gs5-mount-pad", "gs5-mount-pad", "gs5_mount", B.build_gs5_mount_pad(spec))
    for side in ("left", "right"):
        _add(rows, f"gs5-rear-bracket-{side}", f"gs5-rear-bracket-{side}", "gs5_mount", B.build_gs5_rear_bracket(spec, side))
    _add(rows, "gs5-floor-skid", "gs5-floor-skid", "gs5_mount", B.build_gs5_floor_skid(spec))
    _add(rows, "gs5-base-beam", "gs5-base-beam", "gs5_mount", B.build_gs5_base_beam(spec))
    for xc in (-spec.pedestal_x_mm, spec.pedestal_x_mm):
        _add(rows, f"gs5-pedestal-{xc:+.0f}", "gs5-pedestal", "gs5_mount", B.build_gs5_pedestal(spec, xc))
    for xc in (-176.0, 176.0):
        _add(rows, f"gs5-gusset-{xc:+.0f}", "gs5-gusset", "gs5_mount", B.build_gs5_gusset(spec, xc))

    # back pressure panels, bosses and screw heads
    for side, tag in ((1, "r"), (-1, "l")):
        _add(rows, f"gs5-back-panel-{tag}", "gs5-back-panel", "gs5_back_panels", B.build_gs5_back_panel(spec, side))
        _add(rows, f"gs5-panel-boss-{tag}", "gs5-panel-boss", "gs5_back_panels", B.build_gs5_panel_boss(spec, side))
        for idx, head in enumerate(B.build_gs5_back_panel_screws(spec, side)):
            _add(rows, f"gs5-back-panel-screw-{tag}-{idx}", "gs5-back-panel-screw", "gs5_back_panels", head)

    # seat-bottom pressure panels and screw heads
    for side, tag in ((1, "r"), (-1, "l")):
        _add(rows, f"gs5-seat-panel-{tag}", "gs5-seat-panel", "gs5_seat_panels", B.build_gs5_seat_panel(spec, side))
        for idx, head in enumerate(B.build_gs5_seat_panel_screws(spec, side)):
            _add(rows, f"gs5-seat-panel-screw-{tag}-{idx}", "gs5-seat-panel-screw", "gs5_seat_panels", head)

    # drive modules, fans, badges, cables and connectors
    for side, tag in ((1, "r"), (-1, "l")):
        _add(rows, f"gs5-drive-upper-{tag}", "gs5-drive-upper", "gs5_drive", B.build_gs5_upper_module(spec, side))
        _add(rows, f"gs5-drive-lower-{tag}", "gs5-drive-lower", "gs5_drive", B.build_gs5_lower_module(spec, side))
        _add(rows, f"gs5-drive-seat-{tag}", "gs5-drive-seat", "gs5_drive", B.build_gs5_seat_module(spec, side))
        _add(rows, f"gs5-fan-{tag}", "gs5-fan", "gs5_drive", B.build_gs5_fan(spec, side))
        _add(rows, f"gs5-module-badge-upper-{tag}", "gs5-module-badge", "gs5_drive", B.build_gs5_module_badge(spec, side, True))
        _add(rows, f"gs5-module-badge-lower-{tag}", "gs5-module-badge", "gs5_drive", B.build_gs5_module_badge(spec, side, False))
    for idx, cable in enumerate(B.build_gs5_cables(spec)):
        _add(rows, f"gs5-cable-{idx + 1}", "gs5-cable", "gs5_drive", cable)
    for idx, connector in enumerate(B.build_gs5_connectors(spec)):
        _add(rows, f"gs5-connector-{idx + 1}", "gs5-connector", "gs5_drive", connector)
    return rows


def build_gbelt_instances(g: GBeltSpec = GBELT) -> list[AssemblyInstance]:
    """Every placed G-Belt body in the G-Belt local frame."""
    rows: list[AssemblyInstance] = []
    _add(rows, "gbelt-hood", "gbelt-hood", "gbelt_housing", B.build_gbelt_hood(g))
    for side, tag in ((1, "right"), (-1, "left")):
        _add(rows, f"gbelt-endcap-{tag}", f"gbelt-endcap-{tag}", "gbelt_housing", B.build_gbelt_endcap(g, side))
    _add(rows, "gbelt-logo-plate", "gbelt-logo-plate", "gbelt_housing", B.build_gbelt_logo_plate(g))
    for x in (-g.logo_screw_x_mm, g.logo_screw_x_mm):
        for dz in (-g.logo_screw_z_offset_mm, g.logo_screw_z_offset_mm):
            z = g.logo_plate_center_z_mm + dz
            _add(rows, f"gbelt-logo-screw-{x:+.0f}-{z:+.0f}", "gbelt-logo-screw", "gbelt_housing", B.build_gbelt_logo_screw(g, x, z))
    for xc in g.bay_centers_x_mm:
        for dz in (-11.5, 11.5):
            _add(rows, f"gbelt-bay-roller-{xc:+.0f}-{dz:+.0f}", "gbelt-bay-roller", "gbelt_housing", B.build_gbelt_bay_roller(g, xc, dz))
    for x in g.top_screw_x_mm:
        _add(rows, f"gbelt-top-screw-{x:+.0f}", "gbelt-top-screw", "gbelt_housing", B.build_gbelt_top_screw(g, x))
    for x in g.foot_x_mm:
        _add(rows, f"gbelt-foot-{x:+.0f}", "gbelt-foot", "gbelt_housing", B.build_gbelt_foot(g, x))
    for x, z in B.GBELT_TALL_FASTENER_POSITIONS:
        _add(rows, f"gbelt-tall-fastener-{x:+.0f}-{z:+.0f}", "gbelt-tall-fastener", "gbelt_housing", B.build_gbelt_tall_fastener(g, x, z))
    for xc in g.cable_centers_x_mm:
        _add(rows, f"gbelt-cable-grommet-{xc:+.0f}", "gbelt-cable-grommet", "gbelt_housing", B.build_gbelt_cable_grommet(g, xc))
    for side, xc in ((1, 14.0), (-1, -14.0)):
        _add(rows, f"gbelt-cable-{side:+d}", "gbelt-cable", "gbelt_housing", B.build_gbelt_cable(g, side))

    # wordmarks
    _add(rows, "gbelt-logo-gbelt", "gbelt-logo-gbelt", "gbelt_logo", B.build_gbelt_logo_gbelt(g))
    _add(rows, "gbelt-logo-simxperience", "gbelt-logo-simxperience", "gbelt_logo", B.build_gbelt_logo_simxperience(g))

    # optional harness tails
    for xc, tag in ((100.0, "r"), (-100.0, "l")):
        _add(rows, f"gbelt-port-trim-{tag}", "gbelt-port-trim", "gbelt_housing", B.build_gbelt_port_trim(g, xc))
        _add(rows, f"gbelt-belt-{tag}", "gbelt-belt", "gbelt_belts", B.build_gbelt_belt(g, xc))
        _add(rows, f"gbelt-belt-pad-{tag}", "gbelt-belt-pad", "gbelt_belts", B.build_gbelt_belt_pad(g, xc))
        _add(rows, f"gbelt-belt-tip-{tag}", "gbelt-belt-tip", "gbelt_belts", B.build_gbelt_belt_tip(g, xc))
    return rows


def build_instances(
    spec: Gs5Spec = GS5,
    gbelt: GBeltSpec = GBELT,
    *,
    assembly: str = "combined",
    include_belts: bool = True,
) -> list[AssemblyInstance]:
    """Placed instances for ``gs5``, ``gbelt`` (local) or ``combined``."""
    if assembly not in ASSEMBLIES:
        raise ValueError(f"unknown assembly {assembly!r}; expected one of {ASSEMBLIES}")
    gs5 = build_gs5_instances(spec)
    gb = build_gbelt_instances(gbelt)
    if not include_belts:
        gb = [inst for inst in gb if inst.group != "gbelt_belts"]
    if assembly == "gs5":
        return gs5
    if assembly == "gbelt":
        return gb
    ox, oy, oz = spec.combined_offset_mm
    placed_gb = [
        AssemblyInstance(inst.name + "-combined", inst.part_key, inst.group, translated(inst.body, ox, oy, oz))
        for inst in gb
    ]
    return gs5 + placed_gb


def build_assembly(
    spec: Gs5Spec = GS5,
    gbelt: GBeltSpec = GBELT,
    *,
    assembly: str = "combined",
    include_belts: bool = True,
) -> Compound:
    """Complete assembly (or one product) as one build123d Compound."""
    insts = build_instances(spec, gbelt, assembly=assembly, include_belts=include_belts)
    return Compound(children=[inst.body for inst in insts], label=f"simxperience-{assembly}")


def build_unique_parts(
    spec: Gs5Spec = GS5,
    gbelt: GBeltSpec = GBELT,
    *,
    include_belts: bool = True,
) -> dict[str, object]:
    """One representative body per unique part key (GS-5 frame / G-Belt local frame)."""
    parts: dict[str, object] = {}
    for inst in build_gs5_instances(spec) + build_gbelt_instances(gbelt):
        if not include_belts and inst.group == "gbelt_belts":
            continue
        parts.setdefault(inst.part_key, inst.body)
    return parts


def bom_from_instances(instances: list[AssemblyInstance]) -> list[dict]:
    """Bill of materials aggregated by part key from placed instances."""
    rows: dict[str, dict] = {}
    for inst in sorted(instances, key=lambda i: (i.part_key, i.group)):
        row = rows.get(inst.part_key)
        if row is None:
            rows[inst.part_key] = {
                "part_key": inst.part_key,
                "name": part_display_name(inst.part_key),
                "group": inst.group,
                "qty": 1,
            }
        else:
            row["qty"] += 1
    return [rows[key] for key in sorted(rows)]


def bom(
    spec: Gs5Spec = GS5,
    gbelt: GBeltSpec = GBELT,
    *,
    assembly: str = "combined",
    include_belts: bool = True,
) -> list[dict]:
    return bom_from_instances(build_instances(spec, gbelt, assembly=assembly, include_belts=include_belts))


def node_part_keys(spec: Gs5Spec = GS5, gbelt: GBeltSpec = GBELT) -> dict[str, list[str]]:
    """Part keys appearing under each viewer/export node."""
    out: dict[str, list[str]] = {node: [] for node in NODE_ORDER}
    for inst in build_gs5_instances(spec) + build_gbelt_instances(gbelt):
        if inst.part_key not in out[inst.group]:
            out[inst.group].append(inst.part_key)
    return {node: sorted(keys) for node, keys in out.items()}


__all__ = [
    "ASSEMBLIES",
    "NODES",
    "NODE_ORDER",
    "PART_NAMES",
    "bom",
    "bom_from_instances",
    "build_assembly",
    "build_gbelt_instances",
    "build_gs5_instances",
    "build_instances",
    "build_unique_parts",
    "node_part_keys",
    "part_display_name",
]
