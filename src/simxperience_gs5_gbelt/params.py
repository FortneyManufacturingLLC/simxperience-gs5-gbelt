# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Every dimension the GS-5 G-Seat and G-Belt reference models depend on.

Units are millimetres unless noted.  Dimensions in the ``published_*`` blocks
come from SimXperience's two dimension sheets (``SX-GS5-ASM.A`` sheet 6/6 and
``SX-SBT ASM.F`` sheet 9/10); the remaining values are this repository's
reconstruction from the parts list, install guides and product photos.  See
``docs/PRODUCT_RESEARCH.md``.

Model frame (shared by all assemblies): +X right seen from the front, +Y
rearward, +Z up from the floor.  The GS-5 seat's front lip is at Y = 0 and the
rear tip of its supplied floor bracket at Y = 667.  G-Belt's local frame has
its tall, seat-facing mounting face at Y = 0, its logo face at Y = 104.4 and
Z = 0 at mid-height of its 151.1 mm overall height.  When the G-Belt is mounted
on the GS-5 its local origin is placed at ``(0, 608.0, 821.9)`` mm
(``combined_offset_mm``): the GS-5 G-Belt hole pair is centred at Z = 818.1 mm,
while the G-Belt's own headrest pair is centred at local Z = -3.8 mm because
its lower hole sits 18.4 mm above the housing bottom, so the local origin is
3.8 mm higher than the bolt-pair centre (818.1 + 3.8 = 821.9 mm).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

IN = 25.4
MM_PER_INCH = 25.4


def _xy(x: float, y: float, z: float = 0.0) -> tuple[float, float, float]:
    return (x, y, z)


@dataclass(frozen=True)
class Gs5Spec:
    """Dimensions and datums of the SimXperience GS-5 G-Seat."""

    key: str = "gs5-gseat"
    name: str = "SimXperience GS-5 G-Seat"

    # --- published overall dimensions (SX-GS5-ASM.A, sheet 6 of 6) ---------------
    width_max_mm: float = 654.5  # across the shoulder wings (25.77 in)
    depth_mm: float = 667.0  # front lip to rear bracket tip (26.26 in)
    height_mm: float = 1002.0  # floor to headrest top (39.45 in)
    lower_shell_width_mm: float = 480.2  # across the main shell (18.91 in)
    rear_shell_width_mm: float = 420.8  # across the rear shell (16.57 in)
    rear_shell_top_z_mm: float = 800.0
    bracket_top_gap_mm: float = 82.9  # rear shell top reference to bracket top
    rear_bracket_length_mm: float = 458.4
    rear_bracket_top_z_mm: float = 800.0 - 82.9  # 717.1
    rear_bracket_bottom_z_mm: float = 800.0 - 82.9 - 458.4  # 258.7

    # --- rear mounting bracket (4X O0.35 [9] THRU; pattern 345 x 270) ------------
    mount_hole_pitch_x_mm: float = 345.0  # 13.58 in
    mount_hole_pitch_v_mm: float = 270.0  # 10.63 in, in the tilted bracket plane
    mount_hole_dia_mm: float = 9.0  # 0.35 in
    secondary_hole_pitch_x_mm: float = 355.6  # 14.00 in
    secondary_hole_pitch_v_mm: float = 252.4  # 9.94 in
    secondary_hole_dia_mm: float = 8.0
    upper_main_hole_from_top_mm: float = 26.7
    lower_main_hole_from_top_mm: float = 296.7
    upper_secondary_hole_from_top_mm: float = 58.3
    # 48.3 mm inset from the 420.8 mm rear shell edge to the inner edge of each bracket plate
    bracket_plate_inner_x_mm: float = 420.8 / 2.0 - 48.3  # 162.1
    bracket_plate_outer_x_mm: float = 230.0
    bracket_plate_thickness_mm: float = 8.0
    bracket_plate_corner_r_mm: float = 16.0

    # --- back frame: recline of the main back shell --------------------------------
    recline_deg: float = 20.0
    back_origin_y_mm: float = 360.0  # rear shell surface at the bight centre
    back_origin_z_mm: float = 100.0
    shell_thickness_mm: float = 62.0  # front face is 62 mm ahead of rear face

    # --- centreline G-Belt / headrest holes (drill template 4/17/20) ---------------
    # Centreline holes read from SX-GS5-ASM.A: top hole Z = 919.2 mm, middle
    # 868.4 mm (50.8 mm below the top hole) and lowest 767.8 mm (100.6 mm below
    # the middle one).  The drill template puts the belt-exit centreline 36.5 mm
    # above the lowest hole, i.e. Z = 804.3 mm, 50.8 + 100.6 - 36.5 above it.
    belt_centreline_z_mm: float = 804.3
    gbelt_hole_above_belt_mm: float = 36.5  # lowest hole is 36.5 mm below the belt centreline
    gbelt_mount_hole_pitch_mm: float = 100.6  # 3.96 in on SX-SBT ASM.F; drill template prints [100.6] / 4.0 in
    extra_hole_pitch_mm: float = 50.8  # 2.00 in
    gbelt_mount_plane_y_mm: float = 608.0
    #: Local Z of the midpoint of the G-Belt headrest-hole pair (18.4 mm above
    #: the G-Belt housing bottom -> -72.5 + 18.4 + 100.6/2 = -3.8 mm).
    gbelt_headrest_pair_center_z_mm: float = -3.8
    centreline_hole_dia_mm: float = 8.0  # 5/16 in or 8 mm drilled clearance per the drill template
    gbelt_hole_thread_depth_mm: float = 12.0  # G-Belt M6 thread depth (not the GS-5 clearance hole)
    rear_mount_pad_width_mm: float = 96.0

    # --- seat shell / pan side profile in (Y, Z), reconstructed --------------------
    seat_front_lip_y_mm: float = 0.0
    seat_lip_top_z_mm: float = 270.0
    seat_top_z_mm: float = 302.0
    seat_pan_bottom_front_z_mm: float = 150.0
    seat_pan_bottom_z_mm: float = 95.0
    bight_y_mm: float = 330.0
    bight_z_mm: float = 300.0
    shoulder_top_z_mm: float = 760.0
    headrest_top_half_width_mm: float = 78.0
    headrest_mid_half_width_mm: float = 122.0
    shoulder_wing_max_x_mm: float = 327.25  # 654.5 / 2
    shoulder_wing_z_mm: float = 700.0
    shoulder_wing_top_z_mm: float = 775.0
    shoulder_wing_bottom_z_mm: float = 605.0
    torso_half_width_mm: float = 240.1  # 480.2 / 2
    lower_shell_bottom_z_mm: float = 100.0

    # --- pressure panels (2 lower + 2 back; reconstructed proportions) ------------
    back_panel_width_mm: float = 150.0
    back_panel_length_mm: float = 450.0
    back_panel_inner_x_mm: float = 34.0
    back_panel_bottom_v_mm: float = 200.0
    back_panel_thickness_mm: float = 5.0
    back_panel_standoff_mm: float = 12.0
    back_panel_boss_dia_mm: float = 70.0
    back_panel_boss_height_mm: float = 7.0
    back_panel_boss_v_mm: float = 606.0
    seat_panel_width_mm: float = 150.0
    seat_panel_length_mm: float = 320.0
    seat_panel_inner_x_mm: float = 16.0
    seat_panel_front_y_mm: float = 35.0
    seat_panel_top_z_mm: float = 282.0
    seat_panel_thickness_mm: float = 5.0

    # --- drive modules (four motors: two upper, two lower, two under-seat) --------
    upper_module_offset_x_mm: float = 94.0
    upper_module_v_mm: float = 524.0  # rear face reaches world Y = 667 at its top corner
    upper_module_w_mm: float = 120.0
    upper_module_h_mm: float = 175.0
    upper_module_d_mm: float = 99.25  # tuning so the top rear corner lands at Y = 667.0 mm
    lower_module_offset_x_mm: float = 94.0
    lower_module_v_mm: float = 300.0
    lower_module_w_mm: float = 120.0
    lower_module_h_mm: float = 100.0
    lower_module_d_mm: float = 46.0
    seat_module_offset_x_mm: float = 96.0
    seat_module_y_mm: float = 225.0
    seat_module_w_mm: float = 128.0
    seat_module_h_mm: float = 42.0
    seat_module_d_mm: float = 132.0
    fan_dia_mm: float = 84.0

    # --- supplied mounting bracket and front pedestal brackets (reconstructed) ----
    # Bent L-channel floor bracket: floor flange Y 85..544, upright walls top Z = 71.5
    floor_bracket_half_width_mm: float = 150.0
    floor_bracket_wall_thickness_mm: float = 4.0
    floor_bracket_front_y_mm: float = 85.0
    floor_bracket_rear_y_mm: float = 544.0
    floor_bracket_top_z_mm: float = 71.5  # callout 71.5 [2.81], also front bracket top
    floor_bracket_floor_thickness_mm: float = 4.0
    floor_bracket_slot_z_mm: tuple[float, ...] = (19.0, 31.0, 43.0)
    floor_bracket_slot_length_mm: float = 203.0
    floor_bracket_slot_height_mm: float = 7.0
    # Formed-sheet front pedestal brackets under the seat pan's front corners
    front_bracket_x_mm: float = 177.0
    front_bracket_top_z_mm: float = 71.5
    front_bracket_y_front_mm: float = 92.0
    front_bracket_y_back_mm: float = 196.0
    # Seat pan nose / skirt: lower leading edge at the 151.8 [5.98] callout
    pan_front_lower_z_mm: float = 151.8
    pan_top_z_mm: float = 274.0
    pan_bottom_z_mm: float = 95.0
    seat_sheet_thickness_mm: float = 3.0

    # --- published product facts (not geometry checks) -----------------------------
    product_weight_lb: float = 75.0
    shipping_weight_lb: float = 85.0
    update_rate_hz: int = 4000
    price_usd: float = 2999.00

    source_dimension_sheet: str = (
        "https://simx.venuechief.com/files/imported/gs-5-g-seat-dimensions.pdf"
    )
    source_mounting_sheet: str = (
        "https://simx.venuechief.com/files/imported/gs-5-g-seat-mounting-stage-series-simulators.pdf"
    )
    source_drill_template: str = (
        "https://simx.venuechief.com/files/imported/g-belt-drill-template.pdf"
    )
    source_quick_start: str = (
        "https://simx.venuechief.com/files/imported/gs-5-quick-start-guide.pdf"
    )
    notes: tuple[str, ...] = field(
        default=(
            "Overall 654.5 x 667 x 1002 mm (25.77 x 26.26 x 39.45 in): SX-GS5-ASM.A sheet 6/6.",
            "Mounting bracket: 4X O0.35 in [9 mm] THRU holes on 345 x 270 mm; secondary "
            "hole pattern 355.6 x 252.4 mm; 48.3 mm inset from the 420.8 mm rear shell edge; "
            "82.9 and 458.4 mm vertical datums. Hole pattern lies in the tilted bracket plane.",
            "Front view datums: 71.5 mm is the top of the supplied floor bracket / front brackets; 151.8 mm is the seat pan leading lower edge at Y = 0.",
            "G-Belt / GS-5 headrest holes: centreline clearance holes 50.8, 100.6 and 36.5 mm datums "
            "from the G-Belt / GS-5 Drill Template dated 4/17/20; hole diameter 5/16 in or 8 mm.",
            "Shell contours, wing sweep, panel sizes, modules, skid/gussets, G-Belt housing profile, "
            "logo plate, lettering, cabling and belt tails are reconstructed.",
        )
    )

    # --- derived ------------------------------------------------------------------
    @property
    def recline_rad(self) -> float:
        return math.radians(self.recline_deg)

    @property
    def back_up(self) -> tuple[float, float, float]:
        """Unit vector up along the reclined back (local +v)."""
        t = self.recline_rad
        return (0.0, math.sin(t), math.cos(t))

    @property
    def back_normal(self) -> tuple[float, float, float]:
        """Unit vector normal to the back, pointing rearward (local +n)."""
        t = self.recline_rad
        return (0.0, math.cos(t), -math.sin(t))

    @property
    def back_right(self) -> tuple[float, float, float]:
        return (1.0, 0.0, 0.0)

    @property
    def back_origin(self) -> tuple[float, float, float]:
        return (0.0, self.back_origin_y_mm, self.back_origin_z_mm)

    def back_point(self, u: float = 0.0, v: float = 0.0, n: float = 0.0) -> tuple[float, float, float]:
        """Map back-frame (u right, v up the back, n rearward) to world mm."""
        t = self.recline_rad
        return (
            u,
            self.back_origin_y_mm + v * math.sin(t) + n * math.cos(t),
            self.back_origin_z_mm + v * math.cos(t) - n * math.sin(t),
        )

    def back_v_for_world_z(self, z: float, n: float = 0.0) -> float:
        """Back-frame v of the point on the n-offset plane at world height z."""
        return (z - self.back_origin_z_mm + n * math.sin(self.recline_rad)) / math.cos(
            self.recline_rad
        )

    @property
    def bracket_top_v_mm(self) -> float:
        z = self.rear_bracket_top_z_mm
        return (z - self.back_origin_z_mm) / math.cos(self.recline_rad)

    @property
    def bracket_bottom_v_mm(self) -> float:
        return self.bracket_top_v_mm - self.rear_bracket_length_mm

    @property
    def main_hole_rows_v_mm(self) -> tuple[float, float]:
        top = self.bracket_top_v_mm
        return (
            top - self.lower_main_hole_from_top_mm,
            top - self.upper_main_hole_from_top_mm,
        )

    @property
    def secondary_hole_rows_v_mm(self) -> tuple[float, float]:
        top = self.bracket_top_v_mm
        return (
            top - (self.upper_secondary_hole_from_top_mm + self.secondary_hole_pitch_v_mm),
            top - self.upper_secondary_hole_from_top_mm,
        )

    def bracket_hole_world(self, u: float, v: float, n: float = 0.0) -> tuple[float, float, float]:
        return self.back_point(u, v, n)

    @property
    def gbelt_mount_hole_z_mm(self) -> tuple[float, float, float]:
        """Centreline holes (lowest, middle, top) in world Z; G-Belt uses lowest + middle.

        From the G-Belt / GS-5 drill template: the lowest hole sits 36.5 mm below
        the belt-exit centreline, the G-Belt pair 100.6 mm apart (lowest + middle)
        and the extra upper hole 50.8 mm above the middle one.
        """
        lower = self.belt_centreline_z_mm - self.gbelt_hole_above_belt_mm
        middle = lower + self.gbelt_mount_hole_pitch_mm
        upper = middle + self.extra_hole_pitch_mm
        return (lower, middle, upper)

    @property
    def gbelt_mount_center_z_mm(self) -> float:
        lower, middle, _ = self.gbelt_mount_hole_z_mm
        return 0.5 * (lower + middle)

    @property
    def gbelt_mount_holes_world(self) -> tuple[tuple[float, float, float], tuple[float, float, float]]:
        lower, middle, upper = self.gbelt_mount_hole_z_mm
        y = self.gbelt_mount_plane_y_mm
        return (
            (0.0, y, lower),
            (0.0, y, middle),
            (0.0, y, upper),
        )

    @property
    def combined_offset_mm(self) -> tuple[float, float, float]:
        """G-Belt local origin in the GS-5 frame (also the viewer scene frame).

        The GS-5 G-Belt hole pair is centred at ``gbelt_mount_center_z_mm``
        (= 818.1 mm); the G-Belt pair is centred at local Z = -3.8 mm because
        its lower headrest hole sits 18.4 mm above its housing bottom.  The
        local origin is therefore 3.8 mm higher: 821.9 mm.
        """
        return (
            0.0,
            self.gbelt_mount_plane_y_mm,
            self.gbelt_mount_center_z_mm - self.gbelt_headrest_pair_center_z_mm,
        )

    def main_hole_world(self) -> dict[str, tuple[float, float, float]]:
        v_low, v_high = self.main_hole_rows_v_mm
        hx = self.mount_hole_pitch_x_mm / 2.0
        n = self.bracket_plate_thickness_mm / 2.0
        return {
            "lower_left": self.back_point(-hx, v_low, n),
            "lower_right": self.back_point(hx, v_low, n),
            "upper_left": self.back_point(-hx, v_high, n),
            "upper_right": self.back_point(hx, v_high, n),
        }

    def secondary_hole_world(self) -> dict[str, tuple[float, float, float]]:
        v_low, v_high = self.secondary_hole_rows_v_mm
        hx = self.secondary_hole_pitch_x_mm / 2.0
        n = self.bracket_plate_thickness_mm / 2.0
        return {
            "lower_left": self.back_point(-hx, v_low, n),
            "lower_right": self.back_point(hx, v_low, n),
            "upper_left": self.back_point(-hx, v_high, n),
            "upper_right": self.back_point(hx, v_high, n),
        }


@dataclass(frozen=True)
class GBeltSpec:
    """Dimensions and datums of the SimXperience G-Belt (SX-SBT ASM.F)."""

    key: str = "gbelt"
    name: str = "SimXperience G-Belt"

    # --- published overall dimensions (SX-SBT ASM.F, sheet 9 of 10) ---------------
    width_mm: float = 429.0  # 16.89 in
    depth_mm: float = 104.4  # 4.11 in
    height_mm: float = 151.1  # 5.95 in, including top caps and feet
    housing_height_mm: float = 145.0  # 16.6 + 111.8 + 16.6
    housing_half_height_mm: float = 72.5
    core_width_mm: float = 425.0  # 16.73 in, cover edge to cover edge
    endcap_thickness_mm: float = 2.0  # 429.0 - 425.0 = 2 x 2 mm side hole recess
    top_flat_depth_mm: float = 60.0
    front_face_z_top_mm: float = 42.0
    front_face_z_bottom_mm: float = -42.0
    shoulder_radius_mm: float = 9.0
    front_face_y_mm: float = 100.8  # logo plate + raised lettering add 3.6 mm to 104.4 overall
    endcap_corner_r_mm: float = 12.0

    # --- side mounting holes (4X M6, 2 per end cap) --------------------------------
    side_hole_y_mm: float = 39.2  # 1.54 in from tall / seat-facing face
    side_hole_pitch_z_mm: float = 111.8  # 4.40 in
    side_hole_lower_above_bottom_mm: float = 16.6  # 0.65 in
    side_hole_dia_mm: float = 6.5  # M6 x 1 modelled as tap drill
    side_hole_thread_depth_mm: float = 12.0

    # --- headrest mounting holes (2X M6 on the centreline) -------------------------
    # The lowest hole is 18.4 mm above the bottom edge of the 145 mm housing:
    # Z = -72.5 + 18.4 = -54.1 mm; the upper hole is 100.6 mm (3.96 in) above it
    # at Z = +46.5 mm (26.0 mm below the top edge; the sheet's 25.4 mm top gap
    # plus 100.6 + 18.4 gives 144.4 mm of drawn housing height).
    headrest_lower_above_bottom_mm: float = 18.4
    headrest_hole_pitch_mm: float = 100.6  # 3.96 in on SX-SBT ASM.F; template prints [100.6] / 4.0
    headrest_hole_dia_mm: float = 6.5  # M6 x 1 modelled as a 6.5 mm tap drill
    headrest_hole_thread_depth_mm: float = 12.0

    # --- front face / logo plate (install logo on either surface as desired) ------
    logo_plate_width_mm: float = 330.0
    logo_plate_height_mm: float = 62.0
    logo_plate_thickness_mm: float = 2.2
    logo_letter_thickness_mm: float = 1.4
    logo_plate_corner_r_mm: float = 12.0
    logo_plate_center_z_mm: float = -6.0
    logo_width_mm: float = 250.0
    logo_height_mm: float = 30.0
    logo_center_z_mm: float = -6.0
    wordmark_width_mm: float = 205.0
    wordmark_height_mm: float = 13.0
    wordmark_center_z_mm: float = 33.5
    logo_screw_x_mm: float = 145.0
    logo_screw_z_offset_mm: float = 20.0

    # --- belt exit bays on the tall / seat-facing face -----------------------------
    # "Approximate perpendicular belt exit location [54.9] 2.16" is a height above
    # the housing bottom: Z = -72.5 + 54.9 = -17.6 mm.  The two rounded-rectangle
    # openings scale from the sheet at 78.7 x 45.7 mm on +/-80 mm centres.
    belt_exit_above_bottom_mm: float = 54.9
    bay_centers_x_mm: tuple[float, float] = (-80.0, 80.0)
    bay_center_z_mm: float = -72.5 + 54.9  # -17.6
    bay_width_mm: float = 78.7
    bay_height_mm: float = 45.7
    bay_depth_mm: float = 12.0
    bay_corner_r_mm: float = 10.0
    # Optional belt tails (not included) are shown leaving through separate slots
    # under the logo face, as in the G-Belt product photo.
    belt_port_centers_x_mm: tuple[float, float] = (-100.0, 100.0)
    belt_port_width_mm: float = 80.0
    belt_port_height_mm: float = 24.0
    belt_port_y_mm: float = 76.0  # port centre, measured rearward from the tall face
    belt_width_mm: float = 72.0  # max belt width 3 in (75 mm)
    belt_thickness_mm: float = 2.2
    belt_tail_length_mm: float = 290.0
    # --- cable exits in the underside flat ------------------------------------------
    # "CABLE EXIT [42.6] 1.68" = centreline 42.6 mm behind the tall face;
    # "CABLE EXIT WIDTH [51.2] 2.02" = outer-to-outer width across the two
    # O24 grommet bosses (centres +/-13.6 mm).
    cable_centers_x_mm: tuple[float, float] = (-13.6, 13.6)
    cable_y_mm: float = 42.6
    cable_grommet_od_mm: float = 24.0
    cable_grommet_id_mm: float = 16.0
    cable_hole_dia_mm: float = 16.0
    cable_dia_mm: float = 7.0
    cable_exit_overall_width_mm: float = 51.2  # 2.02 in, callout
    cable_exit_y_from_tall_face_mm: float = 42.6  # 1.68 in, callout
    cable_tail_length_mm: float = 170.0
    top_screw_x_mm: tuple[float, ...] = (-121.0, 0.0, 121.0)
    top_screw_y_mm: float = 31.0
    top_screw_dia_mm: float = 13.0
    top_screw_height_mm: float = 3.05
    foot_x_mm: tuple[float, ...] = (-158.0, -52.0, 52.0, 158.0)
    foot_y_mm: float = 29.0
    foot_dia_mm: float = 18.0
    foot_height_mm: float = 3.05
    endcap_screw_dia_mm: float = 10.0

    # --- published product facts (not geometry checks) -----------------------------
    product_weight_lb: float = 22.0  # owner reports / forum Q&A, approximate
    motors: int = 2
    update_rate_hz: int = 2000
    price_usd: float = 1299.00
    max_belt_width_mm: float = 75.0  # 3 in

    source_dimension_sheet: str = (
        "https://simx.venuechief.com/files/imported/g-belt-mounting-dimensions.pdf"
    )
    source_quick_start: str = (
        "https://simx.venuechief.com/files/imported/g-belt-quick-start-guide.pdf"
    )
    source_universal_mount: str = (
        "https://simx.venuechief.com/files/imported/g-belt-universal-seat-mount-installation.pdf"
    )
    source_stage_mount: str = (
        "https://simx.venuechief.com/files/imported/stage-series-g-belt-mount-installation.pdf"
    )
    notes: tuple[str, ...] = field(
        default=(
            "Overall 429.0 x 104.4 x 151.1 mm (16.89 x 4.11 x 5.95 in): SX-SBT ASM.F sheet 9/10.",
            "Side mounting holes: 4X M6 x 1 thread, 39.2 mm from the tall face, 111.8 mm vertical pitch, "
            "16.6 mm above the housing bottom, holes recessed 2.0 mm from the 429.0 mm cover edges, so the "
            "recessed hole planes span 425.0 mm. 2 per end cap.",
            "Headrest mounting holes: 2X M6 x 1 on the centreline, 100.6 mm = 3.96 in pitch, lower hole "
            "18.4 mm above the housing bottom, maximum screw insertion depth 12 mm.",
            "Approximate perpendicular belt exit location is 54.9 mm above the housing bottom on the tall face; "
            "modelled belt-exit bays 78.7 x 45.7 mm at X +/-80 mm, Z = -17.6 mm.",
            "Cable exits: centreline 42.6 mm behind the tall face, outer width 51.2 mm across two O24 grommets "
            "at X +/-13.6 mm; max belt width 75 mm (3 in).",
            "Housing wedge profile, logo plate, wordmark lettering, optional belt tails and cable tails are reconstructed.",
        )
    )

    # --- derived ------------------------------------------------------------------
    @property
    def side_hole_z_mm(self) -> tuple[float, float]:
        lower = -self.housing_half_height_mm + self.side_hole_lower_above_bottom_mm
        return (lower, lower + self.side_hole_pitch_z_mm)

    @property
    def headrest_hole_z_mm(self) -> tuple[float, float]:
        lower = -self.housing_half_height_mm + self.headrest_lower_above_bottom_mm
        return (lower, lower + self.headrest_hole_pitch_mm)

    @property
    def belt_exit_local_z_mm(self) -> float:
        return -self.housing_half_height_mm + self.belt_exit_above_bottom_mm

    @property
    def belt_exit_x_mm(self) -> tuple[float, float]:
        """X centres of the two belt exit bays on the tall face."""
        return self.bay_centers_x_mm

    @property
    def headrest_hole_pair_center_z_mm(self) -> float:
        z0, z1 = self.headrest_hole_z_mm
        return 0.5 * (z0 + z1)

    @property
    def cable_exit_outer_span_mm(self) -> float:
        return max(self.cable_centers_x_mm) - min(self.cable_centers_x_mm) + self.cable_grommet_od_mm

    @property
    def side_hole_positions(self) -> tuple[tuple[float, float, float], ...]:
        """(x, y, z) centres of the four M6 side bracket holes."""
        tx = self.width_mm / 2.0
        zl, zh = self.side_hole_z_mm
        return (
            (-tx, self.side_hole_y_mm, zl),
            (-tx, self.side_hole_y_mm, zh),
            (tx, self.side_hole_y_mm, zl),
            (tx, self.side_hole_y_mm, zh),
        )

    @property
    def headrest_hole_positions(self) -> tuple[tuple[float, float, float], ...]:
        zl, zh = self.headrest_hole_z_mm
        return ((0.0, 0.0, zl), (0.0, 0.0, zh))


GS5 = Gs5Spec()
SPEC = GS5  # backward-friendly alias for the primary product
GBELT = GBeltSpec()


def combined_offset_mm(spec: Gs5Spec = GS5) -> tuple[float, float, float]:
    """G-Belt local origin in the GS-5 frame."""
    return spec.combined_offset_mm


__all__ = [
    "GBELT",
    "GS5",
    "IN",
    "MM_PER_INCH",
    "SPEC",
    "GBeltSpec",
    "Gs5Spec",
    "combined_offset_mm",
]
