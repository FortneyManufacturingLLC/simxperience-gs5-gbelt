# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Published-spec checks, envelopes and datums for the GS-5 G-Seat and G-Belt.

:func:`envelopes` exposes the boxes and hole patterns a rig, seat or mount
design needs.  :func:`check_gs5_gbelt` probes the built geometry against the
two SimXperience dimension sheets, the G-Belt / GS-5 drill template and the
combined mount (G-Belt bolted to the GS-5's centreline holes).
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.gp import gp_Pnt
from OCP.TopAbs import TopAbs_IN, TopAbs_ON, TopAbs_OUT

from . import body as B
from . import gs5_body as G5
from .callouts import callout_register
from .geom import Frame
from .model import build_instances
from .params import GBELT, GS5, GBeltSpec, Gs5Spec

_TAIL_KEYS = frozenset({"gbelt-belt", "gbelt-belt-pad", "gbelt-belt-tip", "gbelt-cable"})


@dataclass(frozen=True)
class FitCheck:
    """One pass/fail published-spec check."""

    name: str
    ok: bool
    detail: str


@dataclass(frozen=True)
class FitReport:
    """Result of checking the built models against the published specs."""

    spec_key: str
    checks: tuple[FitCheck, ...]
    envelopes_mm: dict
    datums_mm: dict

    @property
    def ok(self) -> bool:
        return all(c.ok for c in self.checks)

    @property
    def errors(self) -> list[FitCheck]:
        return [c for c in self.checks if not c.ok]

    def to_dict(self) -> dict:
        return {
            "case": self.spec_key,
            "ok": self.ok,
            "checks": [{"name": c.name, "ok": c.ok, "detail": c.detail} for c in self.checks],
            "envelopes_mm": self.envelopes_mm,
            "datums_mm": self.datums_mm,
        }


def _state(shape, x: float, y: float, z: float) -> str:
    """Classify a point against a solid: 'in', 'out' or 'on'."""
    clf = BRepClass3d_SolidClassifier(shape.wrapped)
    clf.Perform(gp_Pnt(float(x), float(y), float(z)), 1e-6)
    state = clf.State()
    if state == TopAbs_IN:
        return "in"
    if state == TopAbs_OUT:
        return "out"
    if state == TopAbs_ON:
        return "on"
    return "out"


def _open(shape, p: tuple[float, float, float]) -> bool:
    """True when a point is not inside material (a through/blind hole centre)."""
    return _state(shape, *p) != "in"


def _solid(shape, p: tuple[float, float, float]) -> bool:
    return _state(shape, *p) == "in"


def _box(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> dict:
    return {
        "min": [round(v, 3) for v in (x0, y0, z0)],
        "max": [round(v, 3) for v in (x1, y1, z1)],
    }


def _bounds(instances) -> tuple[list[float], list[float]]:
    boxes = []
    for inst in instances:
        bb = inst.body.bounding_box()
        boxes.append(((bb.min.X, bb.min.Y, bb.min.Z), (bb.max.X, bb.max.Y, bb.max.Z)))
    mins = [min(b[0][i] for b in boxes) for i in range(3)]
    maxs = [max(b[1][i] for b in boxes) for i in range(3)]
    return mins, maxs


def _close(a: list[float], b: list[float], tol: float = 0.05) -> bool:
    return all(abs(x - y) <= tol for x, y in zip(a, b))


def _size(mins: list[float], maxs: list[float]) -> list[float]:
    return [maxs[i] - mins[i] for i in range(3)]


def _fmt(v: list[float]) -> str:
    return "(" + ", ".join(f"{x:.2f}" for x in v) + ")"


def _bf(spec: Gs5Spec) -> Frame:
    nx, ny, nz = spec.back_normal
    return Frame(spec.back_origin, spec.back_right, spec.back_up, (-nx, -ny, -nz))


def envelopes(spec: Gs5Spec = GS5, gbelt: GBeltSpec = GBELT) -> dict:
    """Boxes and hole datums in the shared / local frames, millimetres."""
    ox, oy, oz = spec.combined_offset_mm
    hw, hh = gbelt.width_mm / 2.0, gbelt.height_mm / 2.0
    shell_h = gbelt.housing_half_height_mm
    dev_z0, dev_z1 = oz - hh, oz + hh
    model = {
        "gs5_overall": _box(-spec.width_max_mm / 2.0, spec.width_max_mm / 2.0, 0.0, spec.depth_mm, 0.0, spec.height_mm),
        "gs5_shell": _box(-spec.width_max_mm / 2.0, spec.width_max_mm / 2.0, 0.0, 600.0, 95.0, spec.height_mm),
        "gs5_floor_bracket": _box(-spec.floor_bracket_half_width_mm - 2.0, spec.floor_bracket_half_width_mm + 2.0, spec.floor_bracket_front_y_mm, spec.floor_bracket_rear_y_mm, 0.0, spec.floor_bracket_top_z_mm),
        "gs5_front_bracket": _box(spec.front_bracket_x_mm - 60.0, spec.front_bracket_x_mm + 60.0, 88.0, 198.0, 3.5, spec.front_bracket_top_z_mm),
        "gs5_rear_brackets": _box(
            -spec.bracket_plate_outer_x_mm,
            spec.bracket_plate_outer_x_mm,
            427.8,
            592.1,
            spec.rear_bracket_bottom_z_mm,
            spec.rear_bracket_top_z_mm,
        ),
        "gs5_back_panel": _box(-184.0, -34.0, 354.2, 512.8, 313.2, 737.8),
        "gs5_seat_panel": _box(16.0, 166.0, spec.seat_panel_front_y_mm, spec.seat_panel_front_y_mm + spec.seat_panel_length_mm, spec.seat_panel_top_z_mm - spec.seat_panel_thickness_mm, spec.seat_panel_top_z_mm),
        "gs5_gbelt_mount_pad": _box(
            -spec.rear_mount_pad_width_mm / 2.0,
            spec.rear_mount_pad_width_mm / 2.0,
            spec.gbelt_mount_plane_y_mm - 28.0,
            spec.gbelt_mount_plane_y_mm,
            733.0,
            950.0,
        ),
        "gbelt_device_local": _box(-hw, hw, 0.0, gbelt.depth_mm, -hh, hh),
        "gbelt_shell_local": _box(-hw, hw, 0.0, gbelt.front_face_y_mm, -shell_h, shell_h),
        "gbelt_tails_local": _box(-136.0, 136.0, gbelt.cable_y_mm, gbelt.depth_mm, -38.0 - gbelt.belt_tail_length_mm, -38.0),
        "gbelt_with_tails_local": _box(-hw, hw, 0.0, gbelt.depth_mm, -38.0 - gbelt.belt_tail_length_mm, hh),
        "gbelt_device_combined": _box(-hw, hw, oy, oy + gbelt.depth_mm, dev_z0, dev_z1),
        "gbelt_tails_combined": _box(-136.0, 136.0, oy + gbelt.cable_y_mm, oy + gbelt.depth_mm, oz - 38.0 - gbelt.belt_tail_length_mm, oz - 38.0),
        "combined_overall": _box(-spec.width_max_mm / 2.0, spec.width_max_mm / 2.0, 0.0, oy + gbelt.depth_mm, 0.0, spec.height_mm),
        "gs5_mount_holes_world": {k: [round(c, 3) for c in v] for k, v in spec.main_hole_world().items()},
        "gs5_secondary_holes_world": {k: [round(c, 3) for c in v] for k, v in spec.secondary_hole_world().items()},
        "gs5_centreline_holes_world": [[0.0, spec.gbelt_mount_plane_y_mm, round(z, 3)] for z in spec.gbelt_mount_hole_z_mm],
        "gbelt_side_holes_local": [[round(c, 3) for c in p] for p in gbelt.side_hole_positions],
        "gbelt_headrest_holes_local": [[round(c, 3) for c in p] for p in gbelt.headrest_hole_positions],
        "gbelt_mount_offset_mm": [round(v, 3) for v in spec.combined_offset_mm],
    }
    return model


def _datums(spec: Gs5Spec, gbelt: GBeltSpec) -> dict:
    lower, middle, upper = spec.gbelt_mount_hole_z_mm
    ox, oy, oz = spec.combined_offset_mm
    return {
        "frame": "+X right seen from the front, +Y rearward, +Z up from the GS-5 floor; mm",
        "gs5": {
            "published_envelope_mm": [spec.width_max_mm, spec.depth_mm, spec.height_mm],
            "published_envelope_in": [25.77, 26.26, 39.45],
            "lower_shell_width_mm": spec.lower_shell_width_mm,
            "rear_shell_width_mm": spec.rear_shell_width_mm,
            "rear_shell_top_z_mm": spec.rear_shell_top_z_mm,
            "bracket_top_gap_mm": spec.bracket_top_gap_mm,
            "bracket_length_mm": spec.rear_bracket_length_mm,
            "bracket_top_z_mm": round(spec.rear_bracket_top_z_mm, 3),
            "bracket_bottom_z_mm": round(spec.rear_bracket_bottom_z_mm, 3),
            "recline_deg": spec.recline_deg,
            "recline_note": "Rear bracket hole patterns and bracket height are in-plane dimensions on the 20 deg reclined back plane.",
            "mount_holes": {
                "count": 4,
                "dia_mm": spec.mount_hole_dia_mm,
                "dia_in": 0.35,
                "pattern_mm": [spec.mount_hole_pitch_x_mm, spec.mount_hole_pitch_v_mm],
                "pattern_in": [13.58, 10.63],
                "centres_world_mm": {k: [round(c, 3) for c in v] for k, v in spec.main_hole_world().items()},
            },
            "secondary_holes": {
                "count": 4,
                "dia_mm": spec.secondary_hole_dia_mm,
                "pattern_mm": [spec.secondary_hole_pitch_x_mm, spec.secondary_hole_pitch_v_mm],
                "pattern_in": [14.0, 9.94],
                "centres_world_mm": {k: [round(c, 3) for c in v] for k, v in spec.secondary_hole_world().items()},
            },
            "plate_width_mm": [round(spec.bracket_plate_outer_x_mm - spec.bracket_plate_inner_x_mm, 3)] * 2,
            "rear_shell_width_mm": spec.rear_shell_width_mm,
            "bracket_inner_inset_from_rear_shell_mm": round(spec.rear_shell_width_mm / 2.0 - spec.bracket_plate_inner_x_mm, 3),
            "bracket_inner_x_mm": round(spec.bracket_plate_inner_x_mm, 3),
            "bracket_outer_x_mm": round(spec.bracket_plate_outer_x_mm, 3),
            "sheet_construction": {
                "material": "5052 sheet aluminium, black coated",
                "modelled_sheet_thickness_mm": spec.seat_sheet_thickness_mm,
                "pan_front_lower_z_mm": spec.pan_front_lower_z_mm,
                "floor_bracket_top_z_mm": spec.floor_bracket_top_z_mm,
                "pan_top_z_mm": spec.pan_top_z_mm,
                "pan_bottom_z_mm": spec.pan_bottom_z_mm,
                "floor_bracket_y_range_mm": [spec.floor_bracket_front_y_mm, spec.floor_bracket_rear_y_mm],
            },
            "panel_sizes_mm": {
                "back": [spec.back_panel_width_mm, spec.back_panel_length_mm, spec.back_panel_thickness_mm],
                "seat": [spec.seat_panel_width_mm, spec.seat_panel_length_mm, spec.seat_panel_thickness_mm],
            },
            "pressure_panels": 4,
            "drive_modules": {"upper_rear": 2, "lower_rear": 2, "under_seat": 2},
            "centreline_holes": {
                "zs_mm": [round(lower, 3), round(middle, 3), round(upper, 3)],
                "gbelt_pair_pitch_mm": round(middle - lower, 3),
                "extra_pair_pitch_mm": round(upper - middle, 3),
                "lowest_below_belt_centreline_mm": round(spec.belt_centreline_z_mm - lower, 3),
                "belt_centreline_z_mm": spec.belt_centreline_z_mm,
                "dia_mm": spec.centreline_hole_dia_mm,
                "drill_note": "5/16 in (7.94 mm) or 8 mm drilled clearance holes per the drill template; modelled 8.0 mm through the pad.",
                "note": "G-Belt bolts to the middle + lowest holes (100.6 mm apart); the upper hole is 50.8 mm above the middle one.",
            },
            "product_weight_lb": spec.product_weight_lb,
            "shipping_weight_lb": spec.shipping_weight_lb,
            "update_rate_hz": spec.update_rate_hz,
            "price_usd": spec.price_usd,
        },
        "gbelt": {
            "published_envelope_mm": [gbelt.width_mm, gbelt.depth_mm, gbelt.height_mm],
            "published_envelope_in": [16.89, 4.11, 5.95],
            "shell_height_mm": gbelt.housing_height_mm,
            "cover_edge_width_mm": gbelt.core_width_mm,
            "side_hole_recess_mm": gbelt.endcap_thickness_mm,
            "depth_buildup_mm": {
                "tall_face_y": 0.0,
                "front_face_y": gbelt.front_face_y_mm,
                "logo_plate_face_y": round(gbelt.front_face_y_mm + gbelt.logo_plate_thickness_mm, 3),
                "overall_y": gbelt.depth_mm,
            },
            "side_holes": {
                "count": 4,
                "per_end": 2,
                "thread": "M6 x 1",
                "max_insertion_mm": gbelt.side_hole_thread_depth_mm,
                "y_from_tall_face_mm": gbelt.side_hole_y_mm,
                "pitch_z_mm": gbelt.side_hole_pitch_z_mm,
                "lower_above_shell_bottom_mm": gbelt.side_hole_lower_above_bottom_mm,
                "centres_local_mm": [[round(c, 3) for c in p] for p in gbelt.side_hole_positions],
            },
            "headrest_holes": {
                "count": 2,
                "thread": "M6 x 1",
                "tap_drill_mm": gbelt.headrest_hole_dia_mm,
                "max_insertion_mm": gbelt.headrest_hole_thread_depth_mm,
                "pitch_z_mm": gbelt.headrest_hole_pitch_mm,
                "pitch_in": 3.96,
                "lower_above_bottom_mm": gbelt.headrest_lower_above_bottom_mm,
                "pair_center_local_z_mm": round(gbelt.headrest_hole_pair_center_z_mm, 3),
                "centres_local_mm": [[round(c, 3) for c in p] for p in gbelt.headrest_hole_positions],
            },
            "belt": {
                "exit_count": 2,
                "belt_exit_above_bottom_mm": gbelt.belt_exit_above_bottom_mm,
                "belt_exit_local_z_mm": round(gbelt.belt_exit_local_z_mm, 3),
                "bay_centres_x_mm": list(gbelt.bay_centers_x_mm),
                "bay_size_mm": [gbelt.bay_width_mm, gbelt.bay_height_mm, gbelt.bay_depth_mm],
                "optional_tail_port_centres_x_mm": list(gbelt.belt_port_centers_x_mm),
                "optional_tail_port_width_mm": gbelt.belt_port_width_mm,
                "suggested_exit_x_mm": list(gbelt.belt_exit_x_mm),
                "max_belt_width_mm": gbelt.max_belt_width_mm,
                "modelled_belt_width_mm": gbelt.belt_width_mm,
                "tail_length_mm": gbelt.belt_tail_length_mm,
            },
            "cable_exits": {
                "count": 2,
                "centres_x_mm": list(gbelt.cable_centers_x_mm),
                "y_from_tall_face_mm": gbelt.cable_exit_y_from_tall_face_mm,
                "grommet_od_mm": gbelt.cable_grommet_od_mm,
                "grommet_id_mm": gbelt.cable_grommet_id_mm,
                "overall_width_mm": gbelt.cable_exit_overall_width_mm,
                "modelled_outer_span_mm": round(gbelt.cable_exit_outer_span_mm, 3),
                "tail_length_mm": gbelt.cable_tail_length_mm,
            },
            "product_weight_lb": gbelt.product_weight_lb,
            "motors": gbelt.motors,
            "update_rate_hz": gbelt.update_rate_hz,
            "price_usd": gbelt.price_usd,
        },
        "combined": {
            "gbelt_origin_mm": [round(v, 3) for v in spec.combined_offset_mm],
            "gbelt_origin_note": "G-Belt local (0, 0, 0) sits on the GS-5 rear mounting pad centreline, facing rearward.",
            "bolt_pattern": "G-Belt 100.6 mm centreline pair = GS-5 middle + lowest centreline holes.",
            "gs5_centreline_holes_world_mm": [[0.0, spec.gbelt_mount_plane_y_mm, round(z, 3)] for z in spec.gbelt_mount_hole_z_mm],
            "gbelt_headrest_holes_world_mm": [
                [0.0, round(spec.gbelt_mount_plane_y_mm, 3), round(oz + z, 3)]
                for z in gbelt.headrest_hole_z_mm
            ],
            "gbelt_device_z_range_world_mm": [
                round(oz - gbelt.height_mm / 2.0, 3),
                round(oz + gbelt.height_mm / 2.0, 3),
            ],
            "overall_depth_mm": round(spec.gbelt_mount_plane_y_mm + gbelt.depth_mm, 3),
        },
        "drawing_callouts": callout_register(spec, gbelt),
    }


def check_gs5_gbelt(
    spec: Gs5Spec = GS5,
    gbelt: GBeltSpec = GBELT,
    instances=None,
) -> FitReport:
    """Check the built models against the published drawings and mount datums."""
    insts = instances if instances is not None else build_instances(spec, gbelt, assembly="combined", include_belts=True)
    by_group: dict[str, list] = {}
    for inst in insts:
        by_group.setdefault(inst.group, []).append(inst)

    gs5_insts = [i for i in insts if not i.part_key.startswith("gbelt-")]
    gbelt_insts = [i for i in insts if i.part_key.startswith("gbelt-")]
    device_insts = [i for i in gbelt_insts if i.part_key not in _TAIL_KEYS]
    ox, oy, oz = spec.combined_offset_mm
    checks: list[FitCheck] = []

    # --- GS-5 published overall envelope -----------------------------------------------
    mins, maxs = _bounds(gs5_insts)
    size = _size(mins, maxs)
    ok = _close(mins, [-spec.width_max_mm / 2.0, 0.0, 0.0]) and _close(
        maxs, [spec.width_max_mm / 2.0, spec.depth_mm, spec.height_mm]
    ) and _close(size, [spec.width_max_mm, spec.depth_mm, spec.height_mm])
    checks.append(
        FitCheck(
            "gs5_published_envelope_654.5x667x1002",
            ok,
            f"GS-5 bbox {_fmt(mins)} .. {_fmt(maxs)}, size {_fmt(size)} mm; expected 654.5 x 667.0 x 1002.0 mm.",
        )
    )

    # --- GS-5 bent-sheet shell: 420.8 back sheet, wings to 654.5, headrest 1002 ---------
    shell_group = [i for i in gs5_insts if i.group == "gs5_shell"]
    shell_mins, shell_maxs = _bounds(shell_group)
    back_inst = next(i for i in gs5_insts if i.part_key == "gs5-back-shell")
    bb_back = back_inst.body.bounding_box()
    back_w = bb_back.max.X - bb_back.min.X
    head_inst = next(i for i in gs5_insts if i.part_key == "gs5-headrest")
    hb_head = head_inst.body.bounding_box()
    shell_w = shell_maxs[0] - shell_mins[0]
    ok = (
        abs(back_w - spec.rear_shell_width_mm) < 0.05
        and abs(shell_w - spec.width_max_mm) < 0.05
        and abs(hb_head.max.Z - spec.height_mm) < 0.05
        and abs(shell_mins[2] - 96.5) < 0.2
    )
    checks.append(
        FitCheck(
            "gs5_sheet_shell_420.8_back_654.5_wings_1002",
            ok,
            f"Thin bent-sheet seat: back shell {back_w:.2f} mm wide (420.8), wings span {shell_w:.2f} mm (654.5), "
            f"headrest top Z = {hb_head.max.Z:.2f} mm (1002), shell underside Z = {shell_mins[2]:.1f} mm; "
            f"{len(shell_group)} sheet/bolt bodies, {spec.seat_sheet_thickness_mm:.0f} mm sheet.",
        )
    )

    # --- GS-5 rear mounting hole patterns (345 x 270 main, 355.6 x 252.4 secondary) ----
    bf = _bf(spec)
    brackets = {
        "right": next(i.body for i in gs5_insts if i.part_key == "gs5-rear-bracket-right"),
        "left": next(i.body for i in gs5_insts if i.part_key == "gs5-rear-bracket-left"),
    }
    inner_xs = []
    for side_name, plate in brackets.items():
        pbb = plate.bounding_box()
        inner_xs.append(abs(pbb.min.X) if side_name == "right" else abs(pbb.max.X))
    inner_inset = spec.rear_shell_width_mm / 2.0 - min(inner_xs)
    checks.append(
        FitCheck(
            "gs5_rear_420.8_and_48.3_inset",
            abs(inner_inset - 48.3) < 0.05
            and abs(spec.bracket_plate_inner_x_mm - 162.1) < 0.05
            and spec.rear_shell_width_mm == 420.8,
            f"Bracket plate inner edges at X = +/-{min(inner_xs):.1f} mm, {inner_inset:.1f} mm inboard of the 420.8 mm rear shell edges "
            f"(420.8/2 - 48.3 = 162.1 mm).",
        )
    )
    main_rows = spec.main_hole_rows_v_mm
    sec_rows = spec.secondary_hole_rows_v_mm
    main_ok = True
    sec_ok = True
    for side_name, sign in (("right", 1.0), ("left", -1.0)):
        plate = brackets[side_name]
        for v in main_rows:
            u = sign * spec.mount_hole_pitch_x_mm / 2.0
            mid_w = -spec.bracket_plate_thickness_mm / 2.0
            main_ok &= _open(plate, bf.point(u, v, mid_w))
            # O9 hole: open at radius 4.0, solid at 4.7; solid all round at 6 mm
            for du, dv in ((4.0, 0.0), (-4.0, 0.0), (0.0, 4.0), (0.0, -4.0)):
                main_ok &= _open(plate, bf.point(u + du, v + dv, mid_w))
            for du, dv in ((4.7, 0.0), (-4.7, 0.0), (0.0, 4.7), (0.0, -4.7)):
                main_ok &= _solid(plate, bf.point(u + du, v + dv, mid_w))
        for v in sec_rows:
            u = sign * spec.secondary_hole_pitch_x_mm / 2.0
            mid_w = -spec.bracket_plate_thickness_mm / 2.0
            sec_ok &= _open(plate, bf.point(u, v, mid_w))
            # O8 hole: open at radius 3.6, solid at 4.3
            for du, dv in ((3.6, 0.0), (-3.6, 0.0), (0.0, 3.6), (0.0, -3.6)):
                sec_ok &= _open(plate, bf.point(u + du, v + dv, mid_w))
            for du, dv in ((4.3, 0.0), (-4.3, 0.0), (0.0, 4.3), (0.0, -4.3)):
                sec_ok &= _solid(plate, bf.point(u + du, v + dv, mid_w))
    main_dx = spec.mount_hole_pitch_x_mm
    main_dv = main_rows[1] - main_rows[0]
    checks.append(
        FitCheck(
            "gs5_mounting_holes_4x9_345x270",
            main_ok and abs(main_dx - 345.0) < 1e-6 and abs(main_dv - 270.0) < 1e-6 and spec.mount_hole_dia_mm == 9.0,
            f"4X O{spec.mount_hole_dia_mm:.1f} THRU probed in both bracket plates; in-plane pattern {main_dx:.1f} x {main_dv:.1f} mm "
            f"(13.58 x 10.63 in) on the {spec.recline_deg:.0f} deg reclined back plane.",
        )
    )
    sec_dx = spec.secondary_hole_pitch_x_mm
    sec_dv = sec_rows[1] - sec_rows[0]
    checks.append(
        FitCheck(
            "gs5_secondary_holes_355.6x252.4",
            sec_ok and abs(sec_dx - 355.6) < 1e-6 and abs(sec_dv - 252.4) < 1e-6,
            f"Secondary hole pattern {sec_dx:.1f} x {sec_dv:.1f} mm (14.00 x 9.94 in) probed: 2X O{spec.secondary_hole_dia_mm:.1f} per plate.",
        )
    )

    # --- GS-5 bracket vertical datums (82.9 + 458.4, top at 717.1) ---------------------
    plate_heights = []
    top_z = []
    bottom_z = []
    for plate in brackets.values():
        pb = plate.bounding_box()
        top_z.append(pb.max.Z)
        bottom_z.append(pb.min.Z)
    in_plane_height = spec.bracket_top_v_mm - spec.bracket_bottom_v_mm
    ok = (
        abs(in_plane_height - 458.4) < 0.02
        and abs(max(top_z) - 717.1) < 0.1
        and abs(spec.bracket_top_gap_mm - 82.9) < 1e-6
    )
    checks.append(
        FitCheck(
            "gs5_bracket_458.4_long_top_at_717.1",
            ok,
            f"Bracket in-plane length {in_plane_height:.2f} mm, world Z {min(bottom_z):.2f} .. {max(top_z):.2f} mm; "
            f"82.9 mm below the Z = 800 mm rear shell reference (tilted back plane puts the lower edge at world Z {min(bottom_z):.1f} mm).",
        )
    )

    # --- GS-5 mounting bracket top Z 71.5 and seat pan front lip Z 151.8 ----------------
    floor_inst = next(i for i in gs5_insts if i.part_key == "gs5-floor-bracket")
    fb = floor_inst.body.bounding_box()
    front_br = [i.body.bounding_box() for i in gs5_insts if i.part_key == "gs5-front-bracket"]
    pan_inst = next(i for i in gs5_insts if i.part_key == "gs5-seat-pan")
    pan_body = pan_inst.body
    pan_bb = pan_body.bounding_box()
    pan_ok = (
        _open(pan_body, (0.0, 1.0, 150.0))
        and _solid(pan_body, (0.0, 1.0, 153.5))
        and abs(pan_bb.min.Y) < 0.02
        and abs(pan_bb.min.Z - (spec.pan_bottom_z_mm + 1.5)) < 0.3
    )
    ok = (
        abs(fb.min.Z) < 0.02
        and abs(fb.max.Z - 71.5) < 0.02
        and abs(fb.max.Y - 544.0) < 0.05
        and len(front_br) == 2
        and all(abs(b.max.Z - 71.5) < 0.02 for b in front_br)
        and pan_ok
    )
    checks.append(
        FitCheck(
            "gs5_brackets_71.5_and_pan_nose_151.8",
            ok,
            f"Supplied floor bracket Y {fb.min.Y:.0f}..{fb.max.Y:.0f} mm, walls to Z {fb.max.Z:.2f} mm; both front brackets top out at "
            f"Z {front_br[0].max.Z:.2f} mm; seat pan leading lower edge at Y = {pan_bb.min.Y:.1f} mm, Z 151.8 mm.",
        )
    )

    # --- GS-5 centreline G-Belt / headrest holes ----------------------------------------
    pad = G5.build_gs5_mount_pad(spec)
    y_pad_mid = spec.gbelt_mount_plane_y_mm - 14.0
    pad_ok = True
    for z in spec.gbelt_mount_hole_z_mm:
        # O8 clearance hole per template: open at radius 0 and 3.5, solid at 5.0 and 6.0
        pad_ok &= _open(pad, (0.0, y_pad_mid, z))
        pad_ok &= _open(pad, (3.5, y_pad_mid, z)) and _open(pad, (-3.5, y_pad_mid, z))
        pad_ok &= _solid(pad, (5.0, y_pad_mid, z)) and _solid(pad, (6.0, y_pad_mid, z)) and _solid(pad, (-6.0, y_pad_mid, z))
    lower, middle, upper = spec.gbelt_mount_hole_z_mm
    ok = (
        pad_ok
        and abs((middle - lower) - 100.6) < 1e-6
        and abs((upper - middle) - 50.8) < 1e-6
        and abs((spec.belt_centreline_z_mm - lower) - 36.5) < 1e-6
    )
    checks.append(
        FitCheck(
            "gs5_centreline_holes_50.8_100.6_36.5",
            ok,
            f"Three O{spec.centreline_hole_dia_mm:.1f} clearance holes (5/16 in or 8 mm drill per the template) probed at "
            f"Z = {lower:.1f}, {middle:.1f}, {upper:.1f} mm; belt-exit centreline Z = {spec.belt_centreline_z_mm:.1f} mm sits "
            f"36.5 mm above the lowest hole; 100.6 mm G-Belt pair (lowest + middle), 50.8 mm to the upper hole.",
        )
    )

    # --- GS-5 pressure panels and drive modules present ---------------------------------
    back_panels = [i for i in gs5_insts if i.part_key == "gs5-back-panel"]
    seat_panels = [i for i in gs5_insts if i.part_key == "gs5-seat-panel"]
    panel_ok = len(back_panels) == 2 and len(seat_panels) == 2
    for inst in back_panels + seat_panels:
        panel_ok &= inst.body.volume > 100_000.0 and len(inst.body.solids()) == 1
    checks.append(
        FitCheck(
            "gs5_four_pressure_panels",
            panel_ok,
            f"{len(back_panels)} back panels ({spec.back_panel_width_mm:.0f} x {spec.back_panel_length_mm:.0f} x {spec.back_panel_thickness_mm:.0f} mm) "
            f"+ {len(seat_panels)} seat panels ({spec.seat_panel_width_mm:.0f} x {spec.seat_panel_length_mm:.0f} x {spec.seat_panel_thickness_mm:.0f} mm).",
        )
    )
    counts = {k: sum(1 for i in gs5_insts if i.part_key == k) for k in ("gs5-drive-upper", "gs5-drive-lower", "gs5-drive-seat", "gs5-fan", "gs5-cable")}
    ok = counts == {"gs5-drive-upper": 2, "gs5-drive-lower": 2, "gs5-drive-seat": 2, "gs5-fan": 2, "gs5-cable": 4}
    checks.append(
        FitCheck(
            "gs5_drive_modules_and_cables",
            ok,
            f"Upper rear modules {counts['gs5-drive-upper']}, lower rear {counts['gs5-drive-lower']}, under-seat {counts['gs5-drive-seat']}, "
            f"fans {counts['gs5-fan']}, looms {counts['gs5-cable']}.",
        )
    )

    # --- G-Belt published device envelope ------------------------------------------------
    dmin, dmax = _bounds(device_insts)
    local_min = [dmin[0], dmin[1] - oy, dmin[2] - oz]
    local_max = [dmax[0], dmax[1] - oy, dmax[2] - oz]
    hh = gbelt.height_mm / 2.0
    ok = _close(local_min, [-gbelt.width_mm / 2.0, 0.0, -hh]) and _close(
        local_max, [gbelt.width_mm / 2.0, gbelt.depth_mm, hh]
    ) and _close(_size(local_min, local_max), [gbelt.width_mm, gbelt.depth_mm, gbelt.height_mm])
    checks.append(
        FitCheck(
            "gbelt_published_envelope_429x104.4x151.1",
            ok,
            f"G-Belt device (belts/cable tails excluded) local bbox {_fmt(local_min)} .. {_fmt(local_max)}, "
            f"size {_fmt(_size(local_min, local_max))} mm; expected 429.0 x 104.4 x 151.1 mm.",
        )
    )

    # --- G-Belt core / end caps / side hole recess -------------------------------------
    hood = B.build_gbelt_hood(gbelt)
    hb = hood.bounding_box()
    core_w = hb.max.X - hb.min.X
    cap_r = B.build_gbelt_endcap(gbelt, 1)
    cap_l = B.build_gbelt_endcap(gbelt, -1)
    caps_ok = True
    for cap, side in ((cap_r, 1.0), (cap_l, -1.0)):
        cb = cap.bounding_box()
        caps_ok &= abs(abs(cb.max.X if side > 0 else cb.min.X) - gbelt.width_mm / 2.0) < 0.02
        for z in gbelt.side_hole_z_mm:
            # 2 mm deep O12 counterbore at the outer face, closed back by the O6.5 tap hole in the hood
            x_probe = side * (gbelt.width_mm / 2.0 - 0.4)
            caps_ok &= _open(cap, (x_probe, gbelt.side_hole_y_mm, z))
            caps_ok &= _solid(cap, (x_probe, gbelt.side_hole_y_mm, z + 7.5))
    ok = (
        abs(core_w - gbelt.core_width_mm) < 0.02
        and caps_ok
        and abs(gbelt.width_mm - gbelt.core_width_mm - 2.0 * gbelt.endcap_thickness_mm) < 1e-6
        and abs((hb.max.Z - hb.min.Z) - gbelt.housing_height_mm) < 0.02
    )
    checks.append(
        FitCheck(
            "gbelt_425_cover_429_overall_2mm_recess",
            ok,
            f"Core width {core_w:.2f} mm, overall {gbelt.width_mm:.1f} mm, 2 mm end caps with O12 x 2 mm recessed side holes.",
        )
    )

    # --- G-Belt side bracket holes (4X M6, 39.2 / 111.8 / 16.6) ------------------------
    side_ok = True
    for side in (1.0, -1.0):
        for z in gbelt.side_hole_z_mm:
            x_mid = side * (gbelt.width_mm / 2.0 - 10.0)  # inside the blind M6 tap hole
            side_ok &= _open(hood, (x_mid, gbelt.side_hole_y_mm, z))
            side_ok &= _open(hood, (x_mid, gbelt.side_hole_y_mm, z + 2.8))
            side_ok &= _solid(hood, (x_mid, gbelt.side_hole_y_mm, z + 4.0))
            side_ok &= _solid(hood, (x_mid, gbelt.side_hole_y_mm, z + 5.0))
            # 12 mm blind tap depth measured from the recessed 425.0 mm hole plane (cap_x - 12)
            side_ok &= _open(hood, (side * (gbelt.core_width_mm / 2.0 - 11.5), gbelt.side_hole_y_mm, z))
            side_ok &= _solid(hood, (side * (gbelt.core_width_mm / 2.0 - 12.5), gbelt.side_hole_y_mm, z))
    zl, zh = gbelt.side_hole_z_mm
    ok = (
        side_ok
        and abs((zh - zl) - 111.8) < 1e-6
        and abs(zl - (-gbelt.housing_half_height_mm + 16.6)) < 1e-6
        and abs(gbelt.side_hole_y_mm - 39.2) < 1e-6
    )
    checks.append(
        FitCheck(
            "gbelt_side_holes_4xM6_39.2_111.8",
            ok,
            f"Four O{gbelt.side_hole_dia_mm:.1f} blind holes probed in the hood (Y = {gbelt.side_hole_y_mm:.1f} mm, Z = {zl:.1f} / {zh:.1f} mm, "
            f"pitch {zh - zl:.1f} mm, lower hole {zl + gbelt.housing_half_height_mm:.1f} mm above shell bottom).",
        )
    )

    # --- G-Belt headrest holes (2X M6, 100.6 pitch, lower hole 18.4 above bottom) ------
    head_ok = True
    for z in gbelt.headrest_hole_z_mm:
        head_ok &= _open(hood, (0.0, 6.0, z))
        head_ok &= _open(hood, (2.8, 6.0, z)) and _open(hood, (-2.8, 6.0, z))
        head_ok &= _solid(hood, (4.0, 6.0, z)) and _solid(hood, (-4.0, 6.0, z))
        head_ok &= _solid(hood, (6.0, 6.0, z))
        # 12 mm blind depth from the Y = 0 tall face
        head_ok &= _open(hood, (0.0, 11.5, z)) and _solid(hood, (0.0, 12.5, z))
    hzl, hzh = gbelt.headrest_hole_z_mm
    lower_gap = hzl - (-gbelt.housing_half_height_mm)
    ok = (
        head_ok
        and abs((hzh - hzl) - 100.6) < 1e-6
        and abs(lower_gap - 18.4) < 1e-6
    )
    checks.append(
        FitCheck(
            "gbelt_headrest_holes_2xM6_100.6_18.4",
            ok,
            f"Two O{gbelt.headrest_hole_dia_mm:.1f} blind holes probed at Y = 6 mm (12 mm deep), Z = {hzl:.1f} / {hzh:.1f} mm; "
            f"pitch {hzh - hzl:.1f} mm (3.96 in) and lower hole {lower_gap:.1f} mm above the housing bottom (18.4 [0.72] callout).",
        )
    )

    # --- G-Belt belt-exit bays on the tall face: 54.9 mm above the bottom --------------
    bay_ok = True
    for xc in gbelt.bay_centers_x_mm:
        bay_ok &= _open(hood, (xc, 6.0, gbelt.bay_center_z_mm))
        bay_ok &= _solid(hood, (xc, 6.0, gbelt.bay_center_z_mm + gbelt.bay_height_mm / 2.0 + 4.0))
        bay_ok &= _solid(hood, (xc + gbelt.bay_width_mm / 2.0 + 4.0, 6.0, gbelt.bay_center_z_mm))
    bay_gap = gbelt.bay_center_z_mm - (-gbelt.housing_half_height_mm)
    ok = (
        bay_ok
        and abs(bay_gap - 54.9) < 1e-6
        and abs(gbelt.bay_center_z_mm - gbelt.belt_exit_local_z_mm) < 1e-6
        and abs(gbelt.bay_width_mm - 78.7) < 0.05
        and abs(gbelt.bay_height_mm - 45.7) < 0.05
        and tuple(gbelt.bay_centers_x_mm) == (-80.0, 80.0)
    )
    checks.append(
        FitCheck(
            "gbelt_belt_exits_54.9_above_bottom",
            ok,
            f"Two {gbelt.bay_width_mm:.1f} x {gbelt.bay_height_mm:.1f} mm belt-exit bays on the tall face at X = +/-80 mm, "
            f"Z = {gbelt.bay_center_z_mm:.1f} mm = {bay_gap:.1f} mm above the housing bottom (54.9 [2.16] callout); 4 rollers fitted.",
        )
    )

    # --- G-Belt optional belt-tail ports and 75 mm belt width limit --------------------
    port_ok = True
    for xc in gbelt.belt_port_centers_x_mm:
        port_ok &= _open(hood, (xc, 66.0, -60.0))   # inside the optional tail shaft
        port_ok &= _solid(hood, (xc + 55.0, 66.0, -60.0))  # wall between port and outside
    belt_insts = [i for i in gbelt_insts if i.part_key == "gbelt-belt"]
    belt_widths = [i.body.bounding_box().max.X - i.body.bounding_box().min.X for i in belt_insts]
    ok = (
        port_ok
        and len(belt_insts) == 2
        and all(abs(w - gbelt.belt_width_mm) < 0.02 for w in belt_widths)
        and gbelt.belt_width_mm <= gbelt.max_belt_width_mm
        and gbelt.belt_port_width_mm > gbelt.belt_width_mm
        and gbelt.bay_width_mm > gbelt.belt_width_mm
    )
    checks.append(
        FitCheck(
            "gbelt_optional_belt_tails_within_75mm_limit",
            ok,
            f"Optional belt tails modelled at {max(belt_widths):.1f} mm wide, under the 75 mm / 3 in limit and the 78.7 mm belt-exit bays; "
            f"two display tail slots probed under the logo face.",
        )
    )

    # --- G-Belt underside cable exits: 51.2 overall width, 42.6 from tall face ---------
    cable_ok = True
    for xc in gbelt.cable_centers_x_mm:
        cable_ok &= _open(hood, (xc, gbelt.cable_y_mm, -60.0))
        cable_ok &= _solid(hood, (xc + 11.5, gbelt.cable_y_mm, -60.0))
        cable_ok &= _solid(hood, (xc - 11.5, gbelt.cable_y_mm, -60.0))
    cable_span = max(gbelt.cable_centers_x_mm) - min(gbelt.cable_centers_x_mm) + gbelt.cable_grommet_od_mm
    grommets = [i.body.bounding_box() for i in gbelt_insts if i.part_key == "gbelt-cable-grommet"]
    grommet_span = (max(b.max.X for b in grommets) - min(b.min.X for b in grommets)) if len(grommets) == 2 else 0.0
    grommet_y = ((max(b.max.Y for b in grommets) + min(b.min.Y for b in grommets)) / 2.0 - oy) if len(grommets) == 2 else -1.0
    ok = (
        cable_ok
        and len(grommets) == 2
        and abs(grommet_span - 51.2) < 0.05
        and abs(grommet_y - 42.6) < 0.05
        and abs(gbelt.cable_y_mm - 42.6) < 1e-6
        and abs(cable_span - 51.2) < 1e-6
        and abs(gbelt.cable_exit_y_from_tall_face_mm - 42.6) < 1e-6
        and abs(gbelt.cable_exit_overall_width_mm - 51.2) < 1e-6
    )
    checks.append(
        FitCheck(
            "gbelt_cable_exits_51.2_wide_42.6_from_face",
            ok,
            f"Two O{gbelt.cable_hole_dia_mm:.1f} cable holes at Y = {gbelt.cable_y_mm:.1f} mm from the tall face (42.6 [1.68] callout); "
            f"O{gbelt.cable_grommet_od_mm:.1f} grommets on {gbelt.cable_centers_x_mm} mm centres give {cable_span:.1f} mm outer width (51.2 [2.02] callout).",
        )
    )

    # --- G-Belt logo face and depth stackup --------------------------------------------
    plate = next(i.body for i in gbelt_insts if i.part_key == "gbelt-logo-plate")
    logo = next(i.body for i in gbelt_insts if i.part_key == "gbelt-logo-gbelt")
    word = next(i.body for i in gbelt_insts if i.part_key == "gbelt-logo-simxperience")
    pb, lb, wb = plate.bounding_box(), logo.bounding_box(), word.bounding_box()
    ok = (
        abs((pb.min.Y - oy) - gbelt.front_face_y_mm) < 0.02
        and abs((lb.max.Y - oy) - gbelt.depth_mm) < 0.02
        and abs((pb.max.Y - oy) - (gbelt.front_face_y_mm + gbelt.logo_plate_thickness_mm)) < 0.02
        and wb.min.Y - oy >= gbelt.front_face_y_mm - 0.02
        and wb.max.Y - oy <= gbelt.depth_mm + 0.02
    )
    checks.append(
        FitCheck(
            "gbelt_logo_depth_stackup_to_104.4",
            ok,
            f"Front face Y = {gbelt.front_face_y_mm:.1f}, logo plate Y = {gbelt.front_face_y_mm:.1f}..{gbelt.front_face_y_mm + gbelt.logo_plate_thickness_mm:.1f}, "
            f"G-BELT lettering to Y = {lb.max.Y - oy:.1f} mm = published 104.4 mm overall depth.",
        )
    )

    # --- combined G-Belt-on-GS-5 mounting ----------------------------------------------
    gb_dev_combined = [i for i in device_insts]
    cmin, cmax = _bounds(gb_dev_combined)
    headrest_world = [
        (0.0, oy, oz + z) for z in gbelt.headrest_hole_z_mm
    ]
    gs5_pair_world = [(0.0, oy, lower), (0.0, oy, middle)]
    matches = all(
        abs(a[0] - b[0]) < 1e-6 and abs(a[1] - b[1]) < 1e-6 and abs(a[2] - b[2]) < 1e-6
        for a, b in zip(sorted(headrest_world, key=lambda p: p[2]), sorted(gs5_pair_world, key=lambda p: p[2]))
    )
    all_min, all_max = _bounds(insts)
    ok = (
        matches
        and abs(cmin[1] - spec.gbelt_mount_plane_y_mm) < 0.05
        and abs(cmax[1] - (spec.gbelt_mount_plane_y_mm + gbelt.depth_mm)) < 0.05
        and _close(all_max, [spec.width_max_mm / 2.0, spec.gbelt_mount_plane_y_mm + gbelt.depth_mm, spec.height_mm])
        and _close(all_min, [-spec.width_max_mm / 2.0, 0.0, 0.0])
    )
    checks.append(
        FitCheck(
            "combined_gbelt_on_gs5_alignment_and_overall",
            ok,
            f"G-Belt headrest holes {[[round(v, 2) for v in p] for p in headrest_world]} align with the GS-5 middle + lowest holes; "
            f"combined overall {_fmt(all_min)} .. {_fmt(all_max)} mm ({all_max[1]:.1f} mm deep).",
        )
    )

    # --- unique-part / BOM bookkeeping --------------------------------------------------
    unique = {i.part_key for i in insts}
    ok = len(unique) == 42 and len(insts) == 131 and len(gs5_insts) == 90 and len(gbelt_insts) == 41
    checks.append(
        FitCheck(
            "assembly_counts_131_instances_42_parts",
            ok,
            f"Combined assembly with optional belt tails: {len(gs5_insts)} GS-5 bodies + {len(gbelt_insts)} G-Belt bodies = "
            f"{len(insts)} instances, {len(unique)} unique parts.",
        )
    )

    # --- every dimension callout on the sheets and drill template ----------------------
    callouts = callout_register(spec, gbelt)
    checks.append(
        FitCheck(
            "drawing_callout_register_35_of_35",
            callouts["ok"] and callouts["count"] == 35 and not callouts["failed"],
            f"{callouts['count'] - len(callouts['failed'])} of {callouts['count']} printed dimension callouts match the model: "
            f"GS-5 sheet 15, G-Belt sheet 16, drill template 4; worst delta "
            f"{max(abs(c['delta_mm']) for c in callouts['callouts']):.3f} mm"
            + ("; failures: " + ", ".join(c["callout"] for c in callouts["failed"]) if callouts["failed"] else "."),
        )
    )

    # --- published product facts recorded ----------------------------------------------
    ok = (
        spec.product_weight_lb == 75.0
        and spec.shipping_weight_lb == 85.0
        and spec.update_rate_hz == 4000
        and gbelt.motors == 2
        and gbelt.update_rate_hz == 2000
        and gbelt.max_belt_width_mm == 75.0
        and gbelt.product_weight_lb == 22.0
    )
    checks.append(
        FitCheck(
            "published_product_specs_recorded",
            ok,
            "GS-5 75 lb (shipping 85 lb), 4,000 Hz, 4 pressure panels; G-Belt 2 motors, 2,000 Hz, 75 mm max belt width, ~22 lb.",
        )
    )

    env = envelopes(spec, gbelt)
    env["actual_bounds"] = {
        "gs5": {"min": [round(v, 3) for v in mins], "max": [round(v, 3) for v in maxs]},
        "gbelt_device_local": {"min": [round(v, 3) for v in local_min], "max": [round(v, 3) for v in local_max]},
        "gbelt_device_combined": {"min": [round(v, 3) for v in cmin], "max": [round(v, 3) for v in cmax]},
        "combined": {"min": [round(v, 3) for v in all_min], "max": [round(v, 3) for v in all_max]},
    }
    return FitReport(
        spec_key="simxperience-gs5-gbelt",
        checks=tuple(checks),
        envelopes_mm=env,
        datums_mm=_datums(spec, gbelt),
    )


__all__ = ["FitCheck", "FitReport", "check_gs5_gbelt", "envelopes"]
