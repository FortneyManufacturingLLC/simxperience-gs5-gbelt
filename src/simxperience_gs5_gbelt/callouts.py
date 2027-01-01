# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Register of every dimension called out on the SimXperience drawings.

Each entry records the callout as printed (metric bracket value and inch
value), the number the model actually uses, and where that number lives.  The
register is checked by :func:`~simxperience_gs5_gbelt.fit.check_gs5_gbelt` and
covered by the test-suite so a callout cannot be silently dropped or drift
away from the geometry.

Notes on drawing quirks retained as printed:

* GS-5 ``4X O0.35 [9] THRU``: 0.35 in = 8.89 mm; the metric bracket rounds to
  9 mm and the model uses 9.0 mm.
* G-Belt ``100.6 [3.96]`` is 100.6 mm / 3.96 in.  The 4/17/20 drill template
  prints the same 100.6 mm metric value with an inch label of 4.0 in
  (4.0 in = 101.6 mm).  The model uses the metric 100.6 mm, which is also the
  G-Belt drawing's own value.
* G-Belt ``425.0 [16.73]`` is the width across the side mounting-hole planes:
  the pair of holes is recessed ``2.0 [0.08]`` from the 429.0 mm cover edges
  (2 x 2.0 mm recess -> 425.0 mm).  The model's 425.0 mm hood is capped by
  2 mm end plates to 429.0 mm and the holes are counterbored back to the
  425.0 mm plane.
* GS-5 ``420.8``, ``48.3`` and ``82.9`` are taken at the rear shell edge /
  bracket top reference: bracket inner edges sit 48.3 mm inboard of the
  420.8 mm rear shell edges (420.8/2 - 48.3 = 162.1 mm), and the bracket top
  is 82.9 mm below the Z = 800 mm rear shell reference.
"""
from __future__ import annotations

from dataclasses import dataclass

from .params import GBELT, GS5, GBeltSpec, Gs5Spec


@dataclass(frozen=True)
class Callout:
    drawing: str
    callout: str
    role: str
    metric_mm: float
    inch: float | None
    modelled_mm: float
    tolerance_mm: float = 0.05

    @property
    def delta_mm(self) -> float:
        return round(self.modelled_mm - self.metric_mm, 4)

    @property
    def ok(self) -> bool:
        return abs(self.modelled_mm - self.metric_mm) <= self.tolerance_mm + 1e-9

    def to_dict(self) -> dict:
        return {
            "drawing": self.drawing,
            "callout": self.callout,
            "role": self.role,
            "metric_mm": self.metric_mm,
            "inch": self.inch,
            "modelled_mm": round(self.modelled_mm, 4),
            "delta_mm": self.delta_mm,
            "tolerance_mm": self.tolerance_mm,
            "ok": self.ok,
        }


def gs5_callouts(spec: Gs5Spec = GS5) -> list[Callout]:
    """Every dimension callout on GS-5 drawing SX-GS5-ASM.A sheet 6 of 6."""
    d = "GS-5 sheet 6/6 (SX-GS5-ASM.A)"
    inner_inset = spec.rear_shell_width_mm / 2.0 - spec.bracket_plate_inner_x_mm
    return [
        Callout(d, "1002 [39.45]", "overall height, floor to headrest top", 1002.0, 39.45, spec.height_mm),
        Callout(d, "667 [26.26]", "overall depth, front lip to skid/bracket rear tip", 667.0, 26.26, spec.depth_mm),
        Callout(d, "654.5 [25.77]", "overall width across the swept shoulder wings", 654.5, 25.77, spec.width_max_mm),
        Callout(d, "480.2 [18.91]", "lower / main shell width", 480.2, 18.91, spec.lower_shell_width_mm),
        Callout(d, "420.8 [16.57]", "rear shell width at shoulder/bracket reference", 420.8, 16.57, spec.rear_shell_width_mm),
        Callout(d, "48.3 [1.90]", "rear shell edge to bracket plate inner edge (420.8/2 - 48.3 = 162.1)", 48.3, 1.90, inner_inset),
        Callout(d, "345 [13.58]", "4X O9 main mounting-hole horizontal pitch (in bracket plane)", 345.0, 13.58, spec.mount_hole_pitch_x_mm),
        Callout(d, "270 [10.63]", "4X O9 main mounting-hole vertical pitch (in bracket plane)", 270.0, 10.63, spec.mount_hole_pitch_v_mm),
        Callout(d, "355.6 [14.00]", "secondary hole horizontal pitch (in bracket plane)", 355.6, 14.00, spec.secondary_hole_pitch_x_mm),
        Callout(d, "252.4 [9.94]", "secondary hole vertical pitch (in bracket plane)", 252.4, 9.94, spec.secondary_hole_pitch_v_mm),
        Callout(d, "4X O0.35 [9] THRU", "main mounting holes (metric bracket 9 mm rounded; 0.35 in = 8.89 mm)", 9.0, 0.35, spec.mount_hole_dia_mm, 0.15),
        Callout(d, "82.9 [3.26]", "rear shell reference to bracket top", 82.9, 3.26, spec.bracket_top_gap_mm),
        Callout(d, "458.4 [18.05]", "bracket length in the reclined bracket plane", 458.4, 18.05, spec.rear_bracket_length_mm),
        Callout(d, "151.8 [5.98]", "front view: floor to seat pan leading lower edge", 151.8, 5.98, spec.pan_front_lower_z_mm),
        Callout(d, "71.5 [2.81]", "front view: floor to top of supplied floor bracket / front brackets", 71.5, 2.81, spec.floor_bracket_top_z_mm),
    ]


def gbelt_callouts(g: GBeltSpec = GBELT) -> list[Callout]:
    """Every dimension callout on G-Belt drawing SX-SBT ASM.F sheet 9 of 10."""
    d = "G-Belt sheet 9/10 (SX-SBT ASM.F)"
    zl, zh = g.headrest_hole_z_mm
    sl, sh = g.side_hole_z_mm
    return [
        Callout(d, "429.0 [16.89]", "overall width", 429.0, 16.89, g.width_mm),
        Callout(d, "104.4 [4.11]", "overall depth, tall face to rear logo face", 104.4, 4.11, g.depth_mm),
        Callout(d, "151.1 [5.95]", "overall height including top caps and feet", 151.1, 5.95, g.height_mm),
        Callout(d, "425.0 [16.73]", "width across side mounting-hole planes (holes recessed from 429 cover edges)", 425.0, 16.73, g.core_width_mm),
        Callout(d, "2.0 [0.08]", "side hole recess from the cover edges / end-cap thickness", 2.0, 0.08, g.endcap_thickness_mm),
        Callout(d, "39.2 [1.54]", "side mounting-hole centreline from the tall face", 39.2, 1.54, g.side_hole_y_mm),
        Callout(d, "111.8 [4.40]", "4X M6 side mounting-hole vertical pitch", 111.8, 4.40, sh - sl),
        Callout(d, "16.6 [0.65]", "lower side mounting hole above the housing bottom", 16.6, 0.65, sl - (-g.housing_half_height_mm)),
        Callout(d, "18.4 [0.72]", "lower headrest mounting hole above the housing bottom", 18.4, 0.72, zl - (-g.housing_half_height_mm)),
        Callout(d, "100.6 [3.96]", "2X M6 headrest mounting-hole vertical pitch", 100.6, 3.96, zh - zl),
        Callout(d, "54.9 [2.16]", "approximate perpendicular belt exit location above the housing bottom", 54.9, 2.16, g.belt_exit_local_z_mm - (-g.housing_half_height_mm)),
        Callout(d, "42.6 [1.68]", "cable exit centreline from the tall face", 42.6, 1.68, g.cable_y_mm),
        Callout(d, "51.2 [2.02]", "cable exit outer width across the two grommets", 51.2, 2.02, g.cable_exit_outer_span_mm),
        Callout(d, "12 mm max depth", "2X M6 headrest hole maximum screw insertion depth", 12.0, None, g.headrest_hole_thread_depth_mm, 0.01),
        Callout(d, "12 mm max depth", "4X M6 side bracket hole maximum screw insertion depth", 12.0, None, g.side_hole_thread_depth_mm, 0.01),
        Callout(d, "3 in [75 mm]", "maximum belt width; modelled optional belt is 72 mm", 75.0, None, g.max_belt_width_mm),
    ]


def template_callouts(spec: Gs5Spec = GS5, g: GBeltSpec = GBELT) -> list[Callout]:
    """Every dimension callout on the G-Belt / GS-5 headrest drill template (4/17/20)."""
    d = "G-Belt / GS-5 headrest drill template (4/17/20)"
    lo, mid, _ = spec.gbelt_mount_hole_z_mm
    return [
        Callout(d, "50.8 [2.00]", "upper to middle existing centreline hole", 50.8, 2.00, spec.extra_hole_pitch_mm),
        Callout(d, "100.6 [4.0]", "G-Belt mounting-hole pair, middle to lowest (metric 100.6 mm; 4.0 in label = 101.6 mm)", 100.6, 4.0, mid - lo, 0.05),
        Callout(d, "36.5 [1.44]", "belt-exit centreline above the lowest hole", 36.5, 1.44, spec.belt_centreline_z_mm - lo),
        Callout(d, "5/16 in or 8 mm dia", "three centreline clearance holes in the GS-5 (5/16 in = 7.94 mm)", 8.0, None, spec.centreline_hole_dia_mm, 0.1),
    ]


def callout_register(spec: Gs5Spec = GS5, g: GBeltSpec = GBELT) -> dict:
    """All callouts grouped by source drawing with pass/fail and summary."""
    groups = {
        "gs5_sheet": gs5_callouts(spec),
        "gbelt_sheet": gbelt_callouts(g),
        "drill_template": template_callouts(spec, g),
    }
    rows = [c for group in groups.values() for c in group]
    return {
        "ok": all(c.ok for c in rows),
        "count": len(rows),
        "groups": {name: [c.to_dict() for c in group] for name, group in groups.items()},
        "callouts": [c.to_dict() for c in rows],
        "failed": [c.to_dict() for c in rows if not c.ok],
    }


__all__ = [
    "Callout",
    "callout_register",
    "gbelt_callouts",
    "gs5_callouts",
    "template_callouts",
]
