# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Geometry for the SimXperience GS-5 G-Seat and G-Belt reference models.

Every builder returns build123d solids in the shared model frame unless noted:
+X right seen from the front, +Y rearward, +Z up, millimetres.  G-Belt builders
work in the G-Belt local frame (tall mounting face at Y = 0, logo face at
Y = 104.4, mid-height at Z = 0); :func:`simxperience_gs5_gbelt.model.build_instances`
places them behind the GS-5 for the combined assembly.
"""
from __future__ import annotations

import math

from build123d import (
    Axis,
    Box,
    Circle,
    Compound,
    Cylinder,
    Plane,
    Pos,
    RectangleRounded,
    Rot,
    extrude,
    fillet,
    mirror,
    scale,
)

from . import font
from .geom import (
    Frame,
    XZ_TO_NEG_Y,
    bolt_head,
    box,
    circle,
    cyl_x,
    cyl_y,
    cyl_z,
    polygon,
    prism_xy,
    prism_xz,
    prism_yz,
    rrect,
    slab,
    stack_add,
    try_fillet,
    tube,
)
from .params import GBELT, GS5, GBeltSpec, Gs5Spec

# =====================================================================================
# GS-5 G-Seat
# =====================================================================================


def _back_frame(spec: Gs5Spec) -> Frame:
    """Right-handed frame on the back: u=X, v=up the reclined back, w=forward.

    The local plane w = 0 lies on the rear shell surface; w = +shell_thickness
    is the driver-facing backrest surface and negative w is rearward.
    """
    nx, ny, nz = spec.back_normal
    return Frame(spec.back_origin, spec.back_right, spec.back_up, (-nx, -ny, -nz))


def _front_silhouette() -> list[tuple[float, float]]:
    """Main bucket outline in XZ (without the shoulder wings), mm."""
    half = [
        (0.0, 1002.0),
        (42.0, 1001.0),
        (68.0, 994.0),
        (86.0, 979.0),
        (98.0, 955.0),
        (108.0, 918.0),
        (117.0, 876.0),
        (126.0, 840.0),
        (137.0, 813.0),
        (152.0, 794.0),
        (170.0, 782.0),
        (188.0, 765.0),
        (200.0, 750.0),
        (207.0, 742.0),
        (210.4, 730.0),  # 420.8 mm rear shell width callout, Z 690..730 mm
        (210.4, 690.0),
        (218.0, 666.0),
        (231.0, 636.0),
        (238.5, 610.0),
        (240.1, 588.0),  # 480.2 mm lower shell width
        (240.1, 560.0),
        (237.0, 500.0),
        (231.0, 430.0),
        (225.0, 360.0),
        (219.0, 295.0),
        (215.0, 235.0),
        (211.0, 180.0),
        (203.0, 140.0),
        (188.0, 112.0),
        (164.0, 99.0),
        (130.0, 94.0),
    ]
    left = [(-x, z) for x, z in reversed(half[:-1])]
    return half + left


def _seat_side_profile(spec: Gs5Spec) -> list[tuple[float, float]]:
    """Closed YZ side silhouette of the main bucket (wings added separately)."""
    front = [
        (0.0, 268.0),
        (14.0, 288.0),
        (45.0, 299.0),
        (110.0, 302.0),
        (200.0, 302.0),
        (285.0, 300.0),
        (330.0, 300.0),
    ]
    # reclined backrest front face from the bight to the shoulder line
    for v in (230.0, 300.0, 380.0, 470.0, 560.0, 640.0, 720.0):
        x, y, z = spec.back_point(0.0, v, -spec.shell_thickness_mm)
        front.append((y, z))
    # neck / headrest front and rounded top, then the rear of the headrest
    front += [
        (554.0, 806.0),
        (560.0, 850.0),
        (566.0, 905.0),
        (571.0, 955.0),
        (576.0, 986.0),
        (582.0, 998.0),
        (590.0, 1002.0),
        (597.0, 998.0),
        (601.0, 968.0),
        (604.0, 920.0),
        (605.5, 860.0),
    ]
    # reclined back rear face back down to the lower back, then the pan underside
    for v in (720.0, 640.0, 560.0, 470.0, 380.0, 300.0, 220.0, 140.0, 60.0, 0.0):
        x, y, z = spec.back_point(0.0, v, 0.0)
        front.append((y, z))
    front += [
        (338.0, 97.0),
        (300.0, 94.0),
        (150.0, 102.0),
        (60.0, 115.0),
        (18.0, 140.0),
        (2.0, 178.0),
        (0.0, 220.0),
    ]
    return front


def _wing_side_profile() -> list[tuple[float, float]]:
    """YZ outline of the forward-swept shoulder wing (right side)."""
    return [
        (576.0, 604.0),
        (520.0, 610.0),
        (476.0, 628.0),
        (448.0, 660.0),
        (437.0, 700.0),
        (446.0, 730.0),
        (470.0, 753.0),
        (512.0, 768.0),
        (562.0, 774.0),
        (578.0, 740.0),
    ]


def _wing_front_outline(spec: Gs5Spec) -> list[tuple[float, float]]:
    """XZ outline of the right shoulder wing."""
    xm = spec.shoulder_wing_max_x_mm
    return [
        (202.0, 792.0),
        (238.0, 782.0),
        (276.0, 763.0),
        (304.0, 740.0),
        (322.0, 716.0),
        (xm, 695.0),
        (322.0, 674.0),
        (305.0, 648.0),
        (278.0, 623.0),
        (246.0, 607.0),
        (202.0, 600.0),
    ]


def build_gs5_shell(spec: Gs5Spec = GS5):
    """GS-5 monocoque shell: pan, reclined back, headrest, wings, harness slots."""
    side = prism_yz(_seat_side_profile(spec), -330.0, 330.0)
    front = prism_xz(_front_silhouette(), -5.0, 640.0)
    bucket = side & front

    # shoulder wings: intersection of a side-profile slab and the front outline
    wing_front = prism_xz(_wing_front_outline(spec), 420.0, 600.0)
    wing_side = prism_yz(_wing_side_profile(), 195.0, 335.0)
    wing_r = wing_front & wing_side
    wing_l = mirror(wing_r, about=Plane.YZ)

    # centre spine on the driver-facing backrest
    bf = _back_frame(spec)
    spine_pts = [
        (-32.0, 250.0),
        (32.0, 250.0),
        (32.0, 700.0),
        (22.0, 716.0),
        (-22.0, 716.0),
        (-32.0, 700.0),
    ]
    spine = bf.poly_prism(spine_pts, 54.0, 70.0)

    # lower side tabs / belt-guide winglets seen in the front view
    tab_r = bf.box(221.0, 251.0, 74.0, 214.0, 50.0, 66.0)
    tab_l = mirror(tab_r, about=Plane.YZ)

    shell = stack_add([bucket, wing_l, wing_r, spine, tab_r, tab_l])

    # harness pass-through slots, centred on the belt-exit centreline
    zc = spec.belt_centreline_z_mm
    for xc, ang in ((-79.0, 5.0), (79.0, -5.0)):
        slot = Frame((xc, 640.0, zc), (1.0, 0.0, 0.0), (0.0, 0.0, 1.0), (0.0, -1.0, 0.0)).place(
            Rot(0.0, 0.0, ang) * extrude(RectangleRounded(112.0, 56.0, 11.0), amount=330.0)
        )
        shell = shell - slot

    # vertical slots in the lower side tabs
    for xc in (-236.0, 236.0):
        shell = shell - prism_xz(
            [(xc - 6.0, 206.0), (xc + 6.0, 206.0), (xc + 6.0, 294.0), (xc - 6.0, 294.0)],
            300.0,
            430.0,
        )
    # tidy outer edges where OCCT allows it
    try:
        shell = fillet(shell.edges().filter_by_position(Axis.Z, 990.0, 1010.0), 10.0)
    except Exception:
        pass
    return shell


# =====================================================================================
# GS-5 accessories, panels, drive modules and mounting hardware
# =====================================================================================


def _text_rear_on_back(
    spec: Gs5Spec,
    text: str,
    height: float,
    thickness: float,
    u_center: float,
    v_bottom: float,
    w_rear: float,
    *,
    italic: float = 0.12,
    spacing: float = 0.62,
):
    """Raised lettering on a rear-facing (negative-w) back-frame surface."""
    width = font.text_width(text, height, spacing=spacing, italic=italic)
    local = font.text_solid(
        text,
        height=height,
        origin_u=0.0,
        origin_z=0.0,
        thickness=thickness,
        italic=italic,
        spacing=spacing,
        stroke=0.19 * height,
        fuse=True,
    )
    bf = _back_frame(spec)
    origin = bf.point(u_center + width / 2.0, v_bottom, w_rear)
    return Frame(origin, (-1.0, 0.0, 0.0), spec.back_up, spec.back_normal).place(local)


def build_gs5_rear_bracket(spec: Gs5Spec = GS5, side: str = "right"):
    """One rear vertical mounting bracket plate with the 4 published holes.

    4X O9 THRU main holes on a 345 x 270 mm pattern, plus 4X O8 secondary
    holes on a 355.6 x 252.4 mm pattern, all in the reclined bracket plane.
    """
    sign = 1.0 if side == "right" else -1.0
    bf = _back_frame(spec)
    u0, u1 = sorted((sign * spec.bracket_plate_inner_x_mm, sign * spec.bracket_plate_outer_x_mm))
    v0, v1 = spec.bracket_bottom_v_mm, spec.bracket_top_v_mm
    thick = spec.bracket_plate_thickness_mm
    plate = bf.slab(rrect(u0, u1, v0, v1, spec.bracket_plate_corner_r_mm), -thick, 0.0)

    main_rows = spec.main_hole_rows_v_mm
    sec_rows = spec.secondary_hole_rows_v_mm
    cuts = []
    for v in main_rows:
        cuts.append(bf.cylinder(sign * spec.mount_hole_pitch_x_mm / 2.0, v, -thick - 1.5, 1.5, spec.mount_hole_dia_mm))
    for v in sec_rows:
        cuts.append(
            bf.cylinder(sign * spec.secondary_hole_pitch_x_mm / 2.0, v, -thick - 1.5, 1.5, spec.secondary_hole_dia_mm)
        )
    for c in cuts:
        plate = plate - c

    # raised bosses around the two primary O9 holes on the rear face
    for v in main_rows:
        boss = bf.cylinder(sign * spec.mount_hole_pitch_x_mm / 2.0, v, -thick - 3.0, -thick + 0.2, 18.0)
        boss -= bf.cylinder(sign * spec.mount_hole_pitch_x_mm / 2.0, v, -thick - 4.0, -thick + 1.0, spec.mount_hole_dia_mm)
        plate = plate + boss
    return plate


def build_gs5_mount_pad(spec: Gs5Spec = GS5):
    """Flat rear pad carrying the three centreline G-Belt / headrest holes."""
    y = spec.gbelt_mount_plane_y_mm
    pad = box(
        -spec.rear_mount_pad_width_mm / 2.0,
        spec.rear_mount_pad_width_mm / 2.0,
        y - 16.0,
        y,
        733.0,
        950.0,
    )
    # soften the four rear corners in plan (vertical edges along Y)
    rear_edges = [e for e in pad.edges().filter_by(Axis.Y) if abs(e.center().Y - y) < 0.5 and abs(e.center().X) > 40.0]
    pad = try_fillet(pad, rear_edges, 10.0)
    # 45-degree top chamfers on the outer edges
    top_edges = [e for e in pad.edges().filter_by(Axis.X) if abs(e.center().Z - 950.0) < 0.5 and abs(e.center().Y - y) < 0.5]
    if top_edges:
        try:
            pad = _chamfer(pad, top_edges, 6.0)
        except Exception:
            pass
    for z in spec.gbelt_mount_hole_z_mm:
        pad = pad - cyl_y(0.0, z, spec.centreline_hole_dia_mm, y - 17.0, y + 1.0)
    return pad


def _chamfer(shape, edges, length: float):
    from build123d import chamfer

    return chamfer(edges, length)


def build_gs5_floor_skid(spec: Gs5Spec = GS5):
    """Supplied aluminium floor bracket / skid with five long adjustment slots."""
    yf, yr = spec.skid_front_y_mm, spec.skid_rear_y_mm
    hw, rhw = spec.skid_width_mm / 2.0, 188.0
    t = spec.skid_thickness_mm
    pts = [
        (-hw, yf + 20.0),
        (-hw + 20.0, yf),
        (hw - 20.0, yf),
        (hw, yf + 20.0),
        (hw, yr - 35.0),
        (rhw, yr),
        (-rhw, yr),
        (-hw, yr - 35.0),
    ]
    body = prism_xy(pts, 0.0, t)
    # rounded outside corners in plan
    plan_edges = [e for e in body.edges().filter_by(Axis.Z) if abs(e.center().Z) < 0.5 or abs(e.center().Z - t) < 0.5]
    # five long slots along Y
    xs = [-140.0 + 70.0 * i for i in range(spec.skid_slot_count)]
    yc = spec.skid_slot_front_y_mm + spec.skid_slot_length_mm / 2.0
    for x in xs:
        sk = Frame((x, yc, -1.0), (1, 0, 0), (0, 1, 0), (0, 0, 1)).place(
            extrude(RectangleRounded(spec.skid_slot_width_mm, spec.skid_slot_length_mm, 4.5), amount=t + 2.0)
        )
        body = body - sk
    # four floor fixing holes
    for x, y in ((-160.0, 78.0), (160.0, 78.0), (-150.0, 530.0), (150.0, 530.0)):
        body = body - cyl_z(x, y, 13.0, -1.0, t + 1.0)
    # small edge chamfer on top perimeter is skipped where OCCT rejects it
    top_edges = [e for e in body.edges().filter_by(Axis.Z) if abs(e.center().Z - t) < 0.5]
    try:
        body = fillet(top_edges, 1.5)
    except Exception:
        pass
    return body


def build_gs5_pedestal(spec: Gs5Spec = GS5, xc: float = 170.0):
    """One front floor pedestal pod, 71.5 mm tall, with a lightening window."""
    yf, yb = spec.pedestal_y_front_mm, spec.pedestal_y_back_mm
    hw = spec.pedestal_width_mm / 2.0
    zb, zt = spec.skid_thickness_mm, spec.pedestal_top_z_mm
    pod = box(xc - hw, xc + hw, yf, yb, zb, zt)
    zc = 0.5 * (zb + zt)
    window = Frame((xc, yb + 6.0, zc), (1, 0, 0), (0, 0, 1), (0, -1, 0)).place(
        extrude(RectangleRounded(62.0, 38.0, 8.0), amount=(yb - yf) + 12.0)
    )
    pod = pod - window
    # soften the upper outer corners with a light chamfer in XZ at the front face
    try:
        front_top = [e for e in pod.edges().filter_by(Axis.X) if abs(e.center().Y - yb) < 0.5 and abs(e.center().Z - zt) < 0.5]
        if front_top:
            pod = _chamfer(pod, front_top, 4.0)
    except Exception:
        pass
    return pod


def build_gs5_base_beam(spec: Gs5Spec = GS5):
    """Front base crossmember: Z = 71.5 .. 151.8 mm (the sheet's 71.5 / 151.8 callouts)."""
    beam = box(
        -spec.base_beam_half_width_mm,
        spec.base_beam_half_width_mm,
        spec.base_beam_y_front_mm,
        spec.base_beam_y_back_mm,
        spec.base_beam_bottom_z_mm,
        spec.base_beam_top_z_mm,
    )
    # three lightening / fastener holes on the centreline, as drawn in the front view
    for x in (-45.0, 0.0, 45.0):
        beam = beam - cyl_y(x, spec.base_beam_bottom_z_mm + 0.62 * (spec.base_beam_top_z_mm - spec.base_beam_bottom_z_mm), 13.0, spec.base_beam_y_front_mm - 1.0, spec.base_beam_y_back_mm + 1.0)
    # round the front vertical ends in plan
    try:
        front_edges = [e for e in beam.edges().filter_by(Axis.Z) if abs(e.center().Y - spec.base_beam_y_front_mm) < 0.5]
        if front_edges:
            beam = fillet(front_edges, 8.0)
    except Exception:
        pass
    return beam


def build_gs5_gusset(spec: Gs5Spec = GS5, xc: float = 176.0):
    """Rear triangular gusset rising from the skid to the seat rear bracket."""
    pts = [
        (spec.gusset_base_y_mm, spec.skid_thickness_mm),
        (spec.gusset_base_y_mm, spec.gusset_top_z_mm),
        (spec.skid_rear_y_mm, spec.skid_thickness_mm),
    ]
    return prism_yz(pts, xc - spec.gusset_thickness_mm / 2.0, xc + spec.gusset_thickness_mm / 2.0)


def _back_panel_outline(uc: float, vc: float) -> list[tuple[float, float]]:
    return [
        (uc - 52.0, vc - 225.0),
        (uc + 52.0, vc - 225.0),
        (uc + 75.0, vc - 202.0),
        (uc + 75.0, vc + 196.0),
        (uc + 53.0, vc + 225.0),
        (uc - 53.0, vc + 225.0),
        (uc - 75.0, vc + 196.0),
        (uc - 75.0, vc - 202.0),
    ]


def _back_panel_center(spec: Gs5Spec) -> tuple[float, float]:
    return (spec.back_panel_inner_x_mm + spec.back_panel_width_mm / 2.0, spec.back_panel_bottom_v_mm + spec.back_panel_length_mm / 2.0)


def build_gs5_back_panel(spec: Gs5Spec = GS5, side: int = 1):
    """One rear pressure panel (two identical parts; ±X placed)."""
    bf = _back_frame(spec)
    uc, vc = _back_panel_center(spec)
    uc *= side
    face = polygon(_back_panel_outline(uc, vc))
    w0 = spec.shell_thickness_mm + spec.back_panel_standoff_mm
    return bf.slab(face, w0, w0 + spec.back_panel_thickness_mm)


def build_gs5_panel_boss(spec: Gs5Spec = GS5, side: int = 1):
    """Raised circular boss / hub on the top of each rear pressure panel."""
    bf = _back_frame(spec)
    uc = (spec.back_panel_inner_x_mm + spec.back_panel_width_mm / 2.0) * side
    vc = spec.back_panel_boss_v_mm
    w0 = spec.shell_thickness_mm + spec.back_panel_standoff_mm + spec.back_panel_thickness_mm
    w1 = w0 + spec.back_panel_boss_height_mm
    r_out = spec.back_panel_boss_dia_mm / 2.0
    r_in = r_out - 9.0
    ring = bf.cylinder(uc, vc, w0 - 0.2, w1, 2.0 * r_out) - bf.cylinder(uc, vc, w0 - 1.0, w1 + 1.0, 2.0 * r_in)
    hub = bf.cylinder(uc, vc, w0 - 0.2, w1 - 2.0, 2.0 * (r_in - 6.0))
    # four cardinal spokes join hub and ring into one solid
    spokes = []
    for du, dv, su, sv in ((r_in - 3.0, 0.0, 10.0, 7.0), (-(r_in - 3.0), 0.0, 10.0, 7.0), (0.0, r_in - 3.0, 7.0, 10.0), (0.0, -(r_in - 3.0), 7.0, 10.0)):
        spokes.append(bf.box(uc + du - su / 2.0, uc + du + su / 2.0, vc + dv - sv / 2.0, vc + dv + sv / 2.0, w0, w1 - 1.5))
    return stack_add([ring, hub, *spokes])


def build_gs5_back_panel_screws(spec: Gs5Spec = GS5, side: int = 1) -> list[object]:
    """Black button-head fasteners on one rear pressure panel."""
    bf = _back_frame(spec)
    uc, vc = _back_panel_center(spec)
    uc *= side
    w0 = spec.shell_thickness_mm + spec.back_panel_standoff_mm + spec.back_panel_thickness_mm
    screws = []
    # four large face bolts in two pairs
    for du, dv in ((-36.0, 112.0), (36.0, 112.0), (-36.0, -42.0), (36.0, -42.0)):
        head = bf.cylinder(uc + du, vc + dv, w0 - 0.2, w0 + 4.2, 11.5)
        screws.append(head)
    # small fasteners around the boss
    for ang_deg in (30.0, 90.0, 150.0, 210.0, 270.0, 330.0):
        a = math.radians(ang_deg)
        u = uc + (spec.back_panel_boss_dia_mm / 2.0 + 13.0) * math.cos(a)
        v = spec.back_panel_boss_v_mm + (spec.back_panel_boss_dia_mm / 2.0 + 13.0) * math.sin(a)
        screws.append(bf.cylinder(u, v, w0 - 0.2, w0 + 2.5, 6.0))
    return screws


def build_gs5_seat_panel(spec: Gs5Spec = GS5, side: int = 1):
    """One lower (seat bottom) pressure panel, with two shallow flutes."""
    sf = Frame((0.0, 0.0, spec.seat_panel_top_z_mm - spec.seat_panel_thickness_mm), (1, 0, 0), (0, 1, 0), (0, 0, 1))
    uc = side * (spec.seat_panel_inner_x_mm + spec.seat_panel_width_mm / 2.0)
    vc = spec.seat_panel_front_y_mm + spec.seat_panel_length_mm / 2.0
    rel = [
        (-52.0, -160.0),
        (52.0, -160.0),
        (75.0, -137.0),
        (75.0, 137.0),
        (52.0, 160.0),
        (-52.0, 160.0),
        (-75.0, 137.0),
        (-75.0, -137.0),
    ]
    face = polygon([(uc + du, vc + dv) for du, dv in rel])
    panel = sf.slab(face, 0.0, spec.seat_panel_thickness_mm)
    # two shallow longitudinal flutes pressed into the top face
    for dx in (-24.0, 24.0):
        cut = sf.place(
            Pos(uc + dx, vc, -0.5)
            * extrude(RectangleRounded(9.0, 190.0, 4.0), amount=spec.seat_panel_thickness_mm + 0.5 - 2.0)
        )
        panel = panel - cut
    return panel


def build_gs5_seat_panel_screws(spec: Gs5Spec = GS5, side: int = 1) -> list[object]:
    sf = Frame((0.0, 0.0, spec.seat_panel_top_z_mm), (1, 0, 0), (0, 1, 0), (0, 0, 1))
    uc = side * (spec.seat_panel_inner_x_mm + spec.seat_panel_width_mm / 2.0)
    vc = spec.seat_panel_front_y_mm + spec.seat_panel_length_mm / 2.0
    heads = []
    for du, dv in ((-38.0, -118.0), (38.0, -118.0), (-38.0, 106.0), (38.0, 106.0)):
        heads.append(sf.cylinder(uc + du, vc + dv, -0.2, 4.0, 11.0))
    return heads


def build_gs5_upper_module(spec: Gs5Spec = GS5, side: int = 1):
    """One upper rear actuator / drive module box (rear face at negative w)."""
    bf = _back_frame(spec)
    uc = side * spec.upper_module_offset_x_mm
    vc = spec.upper_module_v_mm
    hu, hv = spec.upper_module_w_mm / 2.0, spec.upper_module_h_mm / 2.0
    w_front = -4.0
    w_rear = w_front - spec.upper_module_d_mm
    body = bf.slab(rrect(uc - hu, uc + hu, vc - hv, vc + hv, 14.0), w_rear, w_front)
    # fan recess + vent slots cut into the rear face
    vfan = vc + 18.0
    body = body - bf.cylinder(uc, vfan, w_rear - 2.0, w_rear + 9.0, 74.0)
    for dv in (-57.0, -69.0):
        body = body - bf.place(
            Pos(uc, vc + dv, w_rear - 1.0) * extrude(RectangleRounded(84.0, 5.0, 2.0), amount=4.0)
        )
    return body


def build_gs5_fan(spec: Gs5Spec = GS5, side: int = 1):
    """Fan grille / hub / blades seated in an upper drive module's rear recess."""
    bf = _back_frame(spec)
    uc = side * spec.upper_module_offset_x_mm
    vc = spec.upper_module_v_mm + 18.0
    w_rear = -4.0 - spec.upper_module_d_mm
    ff = Frame(bf.point(uc, vc, w_rear), spec.back_right, spec.back_up, bf.ez)
    ring = ff.cylinder(0.0, 0.0, -6.5, 0.2, spec.fan_dia_mm) - ff.cylinder(0.0, 0.0, -7.5, 1.2, spec.fan_dia_mm - 11.0)
    shroud = ff.cylinder(0.0, 0.0, -0.2, 9.0, spec.fan_dia_mm - 12.0) - ff.cylinder(0.0, 0.0, -1.0, 10.0, spec.fan_dia_mm - 20.0)
    hub = ff.cylinder(0.0, 0.0, -9.5, -1.5, 25.0)
    blades = []
    for k in range(7):
        ang = k * 360.0 / 7.0
        blades.append(ff.place(Rot(0.0, 0.0, ang) * Pos(29.0, 0.0, -4.0) * Box(36.0, 13.0, 2.6)))
    return stack_add([ring, shroud, hub, *blades])


def build_gs5_lower_module(spec: Gs5Spec = GS5, side: int = 1):
    """One lower rear drive module box."""
    bf = _back_frame(spec)
    uc = side * spec.lower_module_offset_x_mm
    vc = spec.lower_module_v_mm
    hu, hv = spec.lower_module_w_mm / 2.0, spec.lower_module_h_mm / 2.0
    w_front = -4.0
    w_rear = w_front - spec.lower_module_d_mm
    body = bf.slab(rrect(uc - hu, uc + hu, vc - hv, vc + hv, 13.0), w_rear, w_front)
    for dv in (-30.0, -18.0, 28.0, 38.0):
        body = body - bf.place(
            Pos(uc, vc + dv, w_rear - 1.0) * extrude(RectangleRounded(88.0, 4.0, 1.8), amount=3.5)
        )
    return body


def build_gs5_seat_module(spec: Gs5Spec = GS5, side: int = 1):
    """One under-seat drive module box."""
    xc = side * spec.seat_module_offset_x_mm
    yc = spec.seat_module_y_mm
    z0 = 54.0
    z1 = z0 + spec.seat_module_h_mm
    sf = Frame((0.0, 0.0, z0), (1, 0, 0), (0, 1, 0), (0, 0, 1))
    body = sf.slab(
        rrect(xc - spec.seat_module_w_mm / 2.0, xc + spec.seat_module_w_mm / 2.0, yc - spec.seat_module_d_mm / 2.0, yc + spec.seat_module_d_mm / 2.0, 12.0),
        0.0,
        z1 - z0,
    )
    for dx in (-30.0, 0.0, 30.0):
        body = body - sf.place(
            Pos(xc + dx, yc, z1 - 2.0) * extrude(RectangleRounded(8.0, 86.0, 3.5), amount=3.0)
        )
    return body


def build_gs5_module_badge(spec: Gs5Spec = GS5, side: int = 1, upper: bool = True):
    """Raised 'GS-5' lettering on a rear drive module."""
    if upper:
        v_bottom = spec.upper_module_v_mm - 78.0
        w_rear = -4.0 - spec.upper_module_d_mm
        height = 19.0
    else:
        v_bottom = spec.lower_module_v_mm - 11.0
        w_rear = -4.0 - spec.lower_module_d_mm
        height = 21.0
    uc = side * (spec.upper_module_offset_x_mm if upper else spec.lower_module_offset_x_mm)
    return _text_rear_on_back(spec, "GS-5", height, 1.8, uc, v_bottom, w_rear)


def build_gs5_cables(spec: Gs5Spec = GS5) -> list[object]:
    """Four flexible cable looms running down the rear of the seat."""
    bf = _back_frame(spec)
    w_up_rear = -4.0 - spec.upper_module_d_mm + 2.0
    w_lo_rear = -4.0 - spec.lower_module_d_mm + 2.0
    cables = []
    for side in (-1.0, 1.0):
        up = [
            (side * 70.0, 486.0, w_up_rear),
            (side * 54.0, 452.0, w_up_rear - 12.0),
            (side * 40.0, 410.0, w_up_rear - 8.0),
            (side * 30.0, 320.0, -62.0),
            (side * 25.0, 200.0, -58.0),
            (side * 18.0, 98.0, -46.0),
        ]
        lo = [
            (side * 104.0, 268.0, w_lo_rear),
            (side * 72.0, 238.0, w_lo_rear - 12.0),
            (side * 48.0, 190.0, -66.0),
            (side * 32.0, 130.0, -60.0),
            (side * 18.0, 88.0, -46.0),
        ]
        cables.append(bf.place(tube(up, 10.0)))
        cables.append(bf.place(tube(lo, 10.0)))
    return cables


def build_gs5_connectors(spec: Gs5Spec = GS5) -> list[object]:
    """Four inline connector blocks where the looms meet at the rear hub."""
    bf = _back_frame(spec)
    blocks = []
    for i, (u, v) in enumerate(((-24.0, 70.0), (24.0, 70.0), (-9.0, 104.0), (9.0, 104.0))):
        w0, w1 = -54.0, -38.0
        blocks.append(bf.slab(rrect(u - 11.0, u + 11.0, v - 15.0, v + 15.0, 4.0), w0, w1))
    return blocks


# =====================================================================================
# G-Belt
# =====================================================================================


def _gbelt_profile(g: GBeltSpec, inset: float = 0.0) -> list[tuple[float, float]]:
    """Closed (Y, Z) side profile of the G-Belt wedge housing."""
    h = g.housing_half_height_mm - inset
    yf = g.front_face_y_mm - inset
    yr = inset
    return [
        (yr, -h),
        (59.5, -h),
        (82.0 - inset, -56.0 + inset),
        (97.0 - inset, -48.0 + inset),
        (yf, -44.0 + inset),
        (yf, 44.0 - inset),
        (97.0 - inset, 48.0 - inset),
        (82.0 - inset, 56.0 - inset),
        (59.5, h),
        (yr, h),
    ]


#: (X, Z) positions of the eight flush fasteners on the tall / seat-facing face.
GBELT_TALL_FASTENER_POSITIONS: tuple[tuple[float, float], ...] = (
    (-132.0, 52.0),
    (132.0, 52.0),
    (-132.0, -58.0),
    (132.0, -58.0),
    (-40.0, 18.0),
    (40.0, 18.0),
    (-40.0, -60.0),
    (40.0, -60.0),
)


def build_gbelt_hood(g: GBeltSpec = GBELT):
    """G-Belt wedge housing core (425 mm hole-plane width, 145 mm shell height)."""
    hood = prism_yz(_gbelt_profile(g), -g.core_width_mm / 2.0, g.core_width_mm / 2.0)
    # flush counterbores for the eight tall-face fasteners (keeps the mounting face at Y = 0)
    for x, z in GBELT_TALL_FASTENER_POSITIONS:
        hood = hood - cyl_y(x, z, 14.4, -1.0, 2.2)
    # M6 headrest mounting holes on the centreline, 100.6 mm apart (12 mm deep)
    for z in g.headrest_hole_z_mm:
        hood = hood - cyl_y(0.0, z, g.headrest_hole_dia_mm, -1.0, g.headrest_hole_thread_depth_mm)
    # M6 side-bracket holes: 39.2 mm from the tall face, 111.8 mm apart, 12 mm deep
    # measured from the 2 mm-recessed hole plane (X = +/-212.5 -> bottom at +/-200.5)
    cap_x = g.width_mm / 2.0
    for side in (-1.0, 1.0):
        for z in g.side_hole_z_mm:
            x_outer = side * (cap_x + 0.5)
            x_inner = side * (g.core_width_mm / 2.0 - g.side_hole_thread_depth_mm)
            hood = hood - cyl_x(min(x_outer, x_inner), max(x_outer, x_inner), g.side_hole_y_mm, z, g.side_hole_dia_mm)
    # two belt-exit bays on the tall / seat-facing face (54.9 mm above the bottom)
    for xc in g.bay_centers_x_mm:
        cut = slab(
            RectangleRounded(g.bay_width_mm, g.bay_height_mm, g.bay_corner_r_mm),
            XZ_TO_NEG_Y,
            (xc, g.bay_depth_mm, g.bay_center_z_mm),
            g.bay_depth_mm + 1.0,
        )
        hood = hood - cut
    # vertical belt shafts opening through the bottom, just behind the logo face
    gy = Frame((0.0, 0.0, -76.0), (1, 0, 0), (0, 1, 0), (0, 0, 1))
    for xc in g.belt_port_centers_x_mm:
        face = rrect(
            xc - g.belt_port_width_mm / 2.0,
            xc + g.belt_port_width_mm / 2.0,
            g.belt_port_y_mm - g.belt_port_height_mm / 2.0,
            g.belt_port_y_mm + g.belt_port_height_mm / 2.0,
            8.0,
        )
        hood = hood - gy.slab(face, 0.0, 38.0)
    # cable exits through the underside flat, 42.6 mm behind the tall face
    for xc in g.cable_centers_x_mm:
        hood = hood - cyl_z(xc, g.cable_y_mm, g.cable_hole_dia_mm, -77.0, -34.0)
    # three shallow top cover seams / heat-sink grooves
    for y in (18.0, 48.0):
        hood = hood - box(-150.0, 150.0, y - 0.9, y + 0.9, g.housing_half_height_mm - 1.3, g.housing_half_height_mm + 1.0)
    return hood


def build_gbelt_endcap(g: GBeltSpec = GBELT, side: int = 1):
    """One 2 mm end cap with the two recessed M6 side bracket holes."""
    xc = g.core_width_mm / 2.0  # 212.5
    x0, x1 = (xc, g.width_mm / 2.0) if side > 0 else (-g.width_mm / 2.0, -xc)
    cap = prism_yz(_gbelt_profile(g, inset=1.4), x0, x1)
    for z in g.side_hole_z_mm:
        if side > 0:
            cap = cap - cyl_x(xc - 0.3, x1 + 0.5, g.side_hole_y_mm, z, 12.0)  # 2 mm deep recess
            cap = cap - cyl_x(xc - 14.0, x1 + 0.5, g.side_hole_y_mm, z, g.side_hole_dia_mm)
        else:
            cap = cap - cyl_x(x0 - 0.5, -xc + 0.3, g.side_hole_y_mm, z, 12.0)
            cap = cap - cyl_x(x0 - 0.5, -xc + 14.0, g.side_hole_y_mm, z, g.side_hole_dia_mm)
    return cap


def build_gbelt_logo_plate(g: GBeltSpec = GBELT):
    """Raised logo plate on the rear-facing wedge face."""
    zc = g.logo_plate_center_z_mm
    face = rrect(
        -g.logo_plate_width_mm / 2.0,
        g.logo_plate_width_mm / 2.0,
        zc - g.logo_plate_height_mm / 2.0,
        zc + g.logo_plate_height_mm / 2.0,
        g.logo_plate_corner_r_mm,
    )
    y1 = g.front_face_y_mm + g.logo_plate_thickness_mm
    return slab(face, XZ_TO_NEG_Y, (0.0, y1, 0.0), g.logo_plate_thickness_mm)


def _rear_text_centered(
    text: str,
    width: float,
    height: float,
    thickness: float,
    y: float,
    z_center: float,
    *,
    italic: float = 0.16,
    spacing: float = 0.62,
    stroke_frac: float = 0.21,
):
    """Raised rear-facing (+Y) lettering, horizontally fitted to ``width``."""
    local = font.text_solid(
        text,
        height=height,
        origin_u=0.0,
        origin_z=0.0,
        thickness=thickness,
        italic=italic,
        spacing=spacing,
        stroke=height * stroke_frac,
        fuse=True,
    )
    natural = font.text_width(text, height, spacing=spacing, italic=italic)
    if width > 0 and natural > 0:
        local = scale(local, by=(width / natural, 1.0, 1.0))
        width = width
    else:
        width = natural
    return font.place_rear(local, x=width / 2.0, y=y, z=z_center - height / 2.0)


def build_gbelt_logo_gbelt(g: GBeltSpec = GBELT):
    y = g.front_face_y_mm + g.logo_plate_thickness_mm
    return _rear_text_centered(
        "G-BELT",
        g.logo_width_mm,
        g.logo_height_mm,
        g.logo_letter_thickness_mm,
        y,
        g.logo_center_z_mm,
        italic=0.20,
        spacing=0.75,
        stroke_frac=0.24,
    )


def build_gbelt_logo_simxperience(g: GBeltSpec = GBELT):
    return _rear_text_centered(
        "SIMXPERIENCE",
        g.wordmark_width_mm,
        g.wordmark_height_mm,
        g.logo_letter_thickness_mm,
        g.front_face_y_mm,
        g.wordmark_center_z_mm,
        italic=0.24,
        spacing=0.55,
        stroke_frac=0.22,
    )


def build_gbelt_logo_screw(g: GBeltSpec = GBELT, x: float = 0.0, z: float = 0.0):
    y0 = g.front_face_y_mm + g.logo_plate_thickness_mm - 0.2
    head = cyl_y(x, z, 10.0, y0, g.depth_mm)
    # slot across the button head
    head = head - box(x - 4.6, x + 4.6, g.depth_mm - 1.3, g.depth_mm + 1.0, z - 1.0, z + 1.0)
    return head


def build_gbelt_top_screw(g: GBeltSpec = GBELT, x: float = 0.0):
    z0 = g.housing_half_height_mm
    z1 = z0 + g.top_screw_height_mm
    head = cyl_z(x, g.top_screw_y_mm, g.top_screw_dia_mm, z0 - 0.2, z1)
    # shallow hex-socket dimple
    head = head - cyl_z(x, g.top_screw_y_mm, 5.6, z1 - 1.1, z1 + 1.0)
    return head


def build_gbelt_foot(g: GBeltSpec = GBELT, x: float = 0.0):
    z1 = -g.housing_half_height_mm
    z0 = z1 - g.foot_height_mm
    foot = cyl_z(x, g.foot_y_mm, g.foot_dia_mm, z0, z1 + 0.2)
    foot = try_fillet(foot, [e for e in foot.edges() if abs(e.center().Z - z0) < 0.5], 3.0)
    return foot


def build_gbelt_tall_fastener(g: GBeltSpec = GBELT, x: float = 0.0, z: float = 0.0):
    """Flush black screw + steel washer recessed into the tall / seat-facing face."""
    washer = cyl_y(x, z, 14.0, 0.0, 1.0)
    head = cyl_y(x, z, 9.0, 0.0, 2.2)
    return stack_add([washer, head])


def build_gbelt_bay_roller(g: GBeltSpec = GBELT, xc: float = 96.0, dz: float = 0.0):
    y = 11.0  # keeps the flanges inside the 12 mm belt-exit bay recess (no protrusion past Y = 0)
    zc = g.bay_center_z_mm + dz
    roller = cyl_x(xc - 34.0, xc + 34.0, y, zc, 16.0)
    for s in (-1.0, 1.0):
        flange = cyl_x(xc + s * 34.0 - 2.0, xc + s * 34.0 + 2.0, y, zc, 20.0)
        roller = roller + flange
    return roller


def build_gbelt_port_trim(g: GBeltSpec = GBELT, xc: float = 100.0):
    """Black grommet frame around one belt exit slot."""
    gf = Frame((0.0, 0.0, -71.5), (1, 0, 0), (0, 1, 0), (0, 0, 1))
    yc = g.belt_port_y_mm
    outer = polygon(
        [
            (xc - 45, yc - 12), (xc + 45, yc - 12), (xc + 45, yc + 12),
            (xc + 40, yc + 16), (xc - 40, yc + 16), (xc - 45, yc + 12),
        ]
    )
    inner = polygon(
        [
            (xc - 40, yc - 8), (xc + 40, yc - 8), (xc + 40, yc + 8),
            (xc + 36, yc + 11), (xc - 36, yc + 11), (xc - 40, yc + 8),
        ]
    )
    ring = gf.slab(outer, 0.0, 4.5) - gf.slab(inner, -1.0, 6.0)
    return ring


def _belt_centerline(g: GBeltSpec, t: float) -> tuple[float, float]:
    z = -38.0 + (-(g.belt_tail_length_mm)) * t
    y = g.belt_port_y_mm + 7.5 * t + 6.0 * t * t
    return y, z


def _belt_ribbon(g: GBeltSpec, xc: float, half_width: float, t0: float, t1: float, y_offset: float, half_thick: float, steps: int = 22):
    top = []
    bottom = []
    for i in range(steps + 1):
        t = t0 + (t1 - t0) * i / steps
        y, z = _belt_centerline(g, t)
        top.append((y + y_offset + half_thick, z))
        bottom.append((y + y_offset - half_thick, z))
    poly = top + list(reversed(bottom))
    return prism_yz(poly, xc - half_width, xc + half_width)


def build_gbelt_belt(g: GBeltSpec = GBELT, xc: float = 100.0):
    """One 72 mm seat-belt webbing tail emerging from the belt port."""
    return _belt_ribbon(g, xc, g.belt_width_mm / 2.0, 0.0, 1.0, 0.0, g.belt_thickness_mm / 2.0)


def build_gbelt_belt_pad(g: GBeltSpec = GBELT, xc: float = 100.0):
    """Black stitched label patch on the upper part of each belt tail."""
    return _belt_ribbon(g, xc, 29.0, 0.24, 0.40, 1.2, 0.85, steps=8)


def build_gbelt_belt_tip(g: GBeltSpec = GBELT, xc: float = 100.0):
    """Black folded end tab at the tail of each belt."""
    return _belt_ribbon(g, xc, g.belt_width_mm / 2.0 + 0.6, 0.91, 1.0, 0.9, 0.8, steps=4)


def build_gbelt_cable(g: GBeltSpec = GBELT, side: int = 1):
    """One braided cable tail leaving the underside exit at Y = 42.6 mm, X = +/-13.6 mm."""
    x = side * abs(g.cable_centers_x_mm[0])
    y = g.cable_y_mm
    pts = [
        (x, y, -34.0),
        (x, y, -52.0),
        (x, y, -74.0),
        (x, y + 0.2, -92.0),
        (x * 0.80, y + 2.4, -118.0),
        (x * 0.38, y + 7.4, -152.0),
        (-x * 0.28, y + 13.4, -192.0),
        (-x * 0.66, y + 17.4, -228.0),
    ]
    return tube(pts, g.cable_dia_mm)


def build_gbelt_cable_grommet(g: GBeltSpec = GBELT, xc: float = 13.6):
    """O24 x O16 grommet collar around one underside cable exit (51.2 mm outer span for the pair)."""
    ring = (
        cyl_z(xc, g.cable_y_mm, g.cable_grommet_od_mm, -73.6, -69.0)
        - cyl_z(xc, g.cable_y_mm, g.cable_grommet_id_mm, -74.6, -68.0)
    )
    return ring


__all__ = [
    "build_gbelt_bay_roller",
    "build_gbelt_belt",
    "build_gbelt_belt_pad",
    "build_gbelt_belt_tip",
    "build_gbelt_cable",
    "build_gbelt_cable_grommet",
    "build_gbelt_endcap",
    "build_gbelt_foot",
    "build_gbelt_hood",
    "build_gbelt_logo_gbelt",
    "build_gbelt_logo_plate",
    "build_gbelt_logo_screw",
    "build_gbelt_logo_simxperience",
    "build_gbelt_port_trim",
    "build_gbelt_tall_fastener",
    "build_gbelt_top_screw",
    "build_gs5_back_panel",
    "build_gs5_base_beam",
    "build_gs5_back_panel_screws",
    "build_gs5_cables",
    "build_gs5_connectors",
    "build_gs5_fan",
    "build_gs5_floor_skid",
    "build_gs5_gusset",
    "build_gs5_lower_module",
    "build_gs5_module_badge",
    "build_gs5_mount_pad",
    "build_gs5_panel_boss",
    "build_gs5_pedestal",
    "build_gs5_rear_bracket",
    "build_gs5_seat_module",
    "build_gs5_seat_panel",
    "build_gs5_seat_panel_screws",
    "build_gs5_shell",
    "build_gs5_upper_module",
]
