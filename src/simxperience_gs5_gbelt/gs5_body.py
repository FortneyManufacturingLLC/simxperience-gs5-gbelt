# SPDX-License-Identifier: CERN-OHL-S-2.0
"""SimXperience GS-5 G-Seat geometry: bent sheet-aluminium seat and mounts.

The GS-5 is built on a custom Kirkey Series 47 road-race seat: thin 5052 sheet
aluminium panels cut, bent and bolted together (black coated), not a moulded
composite shell.  This module models the seat the same way - a thin curved back
sheet, separate headrest, bent shoulder-wing sheets, side bolster sheets with
lightening cut-outs, a folded seat pan, overlay spine, bolt-on rear brackets
and a bent, slotted floor bracket - plus the four pressure panels and the drive
modules behind them.

Frame: +X right, +Y rearward, +Z up from the floor, millimetres.  The front of
the seat pan nose is at Y = 0, Z = 151.8, and the tip of the floor bracket at
Y = 544.  Overall depth 667 mm comes from the upper rear drive modules.
"""
from __future__ import annotations

import math

from build123d import (
    Box,
    Circle,
    Compound,
    Cylinder,
    Pos,
    RectangleRounded,
    Rot,
    extrude,
    fillet,
)

from . import font
from .geom import (
    Frame,
    XZ_TO_NEG_Y,
    box,
    cyl_x,
    cyl_y,
    cyl_z,
    prism_xy,
    prism_xz,
    prism_yz,
    rrect,
    slab,
    stack_add,
    tube,
)
from .params import GS5, Gs5Spec

SHEET_T = 3.0  # modelled sheet-aluminium thickness (Kirkey uses .100 / .125 in stock)


def _back_frame(spec: Gs5Spec) -> Frame:
    """Right-handed back-panel frame: u=X, v=up the reclined back, w=forward."""
    nx, ny, nz = spec.back_normal
    return Frame(spec.back_origin, spec.back_right, spec.back_up, (-nx, -ny, -nz))


def _offset_curve(points: list[tuple[float, float]], d: float) -> list[tuple[float, float]]:
    """Offset a 2-D polyline along its left normal; positive d leans toward the driver."""
    out = []
    n = len(points)
    for i, (y, z) in enumerate(points):
        if i == 0:
            ty, tz = points[1][0] - y, points[1][1] - z
        elif i == n - 1:
            ty, tz = y - points[i - 1][0], z - points[i - 1][1]
        else:
            ty, tz = points[i + 1][0] - points[i - 1][0], points[i + 1][1] - points[i - 1][1]
        length = math.hypot(ty, tz)
        ty, tz = ty / length, tz / length
        # forward/driver normal of a rearward-up tangent (ty, tz) is (-tz, ty)
        out.append((y - tz * d, z + ty * d))
    return out


def _strip_yz(
    points: list[tuple[float, float]],
    thickness: float,
    x0: float,
    x1: float,
    *,
    shift_forward: float = 0.0,
    steps: int = 0,
) -> object:
    """Thin sheet strip following a (Y, Z) centreline, extruded along X."""
    pts = _offset_curve(points, shift_forward) if shift_forward else list(points)
    front = _offset_curve(pts, thickness / 2.0)
    rear = _offset_curve(pts, -thickness / 2.0)
    poly = front + list(reversed(rear))
    return prism_yz(poly, x0, x1)


def _symmetric(half: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """Mirror a half outline that starts and ends on the X = 0 axis."""
    return half + [(-x, z) for x, z in reversed(half[1:-1])]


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


# =====================================================================================
# Kirkey-style sheet-aluminium seat shell
# =====================================================================================

#: Rear-surface centreline of the main back sheet, (Y, Z), from the pan bight to the seam.
BACK_CURVE: tuple[tuple[float, float], ...] = (
    (350.0, 280.0),
    (368.0, 310.0),
    (395.0, 360.0),
    (422.0, 415.0),
    (450.0, 475.0),
    (478.0, 535.0),
    (505.0, 595.0),
    (530.0, 650.0),
    (552.0, 705.0),
    (568.0, 755.0),
    (580.0, 815.0),
    (586.0, 852.0),
)

HEADREST_CURVE: tuple[tuple[float, float], ...] = (
    (578.0, 838.0),
    (582.0, 870.0),
    (586.0, 905.0),
    (590.0, 940.0),
    (593.0, 970.0),
    (594.0, 988.0),
    (592.0, 1000.0),
    (589.0, 1002.0),
)

SPINE_CURVE: tuple[tuple[float, float], ...] = (
    (352.0, 284.0),
    (375.0, 325.0),
    (400.0, 368.0),
    (430.0, 425.0),
    (458.0, 480.0),
    (486.0, 540.0),
    (514.0, 600.0),
    (538.0, 655.0),
    (558.0, 710.0),
    (572.0, 760.0),
    (582.0, 815.0),
    (587.0, 860.0),
    (591.0, 910.0),
    (594.0, 960.0),
    (594.0, 985.0),
)


def build_gs5_back_shell(spec: Gs5Spec = GS5):
    """Thin bent aluminium centre back sheet with harness slots (420.8 mm wide)."""
    blank = _strip_yz(BACK_CURVE, SHEET_T, -260.0, 260.0)
    half = [
        (0.0, 862.0),
        (95.0, 861.0),
        (135.0, 856.0),
        (160.0, 842.0),
        (176.0, 818.0),
        (190.0, 790.0),
        (200.0, 765.0),
        (210.4, 744.0),
        (210.4, 300.0),
        (188.0, 284.0),
        (0.0, 278.0),
    ]
    outline = prism_xz(_symmetric(half), 250.0, 700.0)
    sheet = blank & outline
    zc = spec.belt_centreline_z_mm
    for xc, ang in ((-79.0, 5.0), (79.0, -5.0)):
        slot = Frame((xc, 640.0, zc), (1.0, 0.0, 0.0), (0.0, 0.0, 1.0), (0.0, -1.0, 0.0)).place(
            Rot(0.0, 0.0, ang) * extrude(RectangleRounded(112.0, 56.0, 11.0), amount=360.0)
        )
        sheet = sheet - slot
    return sheet


def build_gs5_harness_trim(spec: Gs5Spec = GS5, side: int = -1):
    """Black rubber edge trim around one harness pass-through slot."""
    xc = side * 79.0
    ang = 5.0 if side < 0 else -5.0
    zc = spec.belt_centreline_z_mm
    outer = RectangleRounded(121.0, 65.0, 15.0)
    inner = RectangleRounded(112.0, 56.0, 11.0)
    ring = outer - inner
    return Frame((xc, 591.0, zc), (1.0, 0.0, 0.0), (0.0, 0.0, 1.0), (0.0, -1.0, 0.0)).place(
        Rot(0.0, 0.0, ang) * extrude(ring, amount=22.0)
    )


def build_gs5_headrest(spec: Gs5Spec = GS5):
    """Separate bolted headrest sheet, top at Z = 1002 mm."""
    blank = _strip_yz(HEADREST_CURVE, SHEET_T, -260.0, 260.0)
    half = [
        (0.0, 1002.0),
        (42.0, 1000.0),
        (65.0, 991.0),
        (80.0, 972.0),
        (92.0, 944.0),
        (102.0, 905.0),
        (114.0, 868.0),
        (128.0, 848.0),
        (148.0, 838.0),
        (155.0, 836.0),
        (0.0, 836.0),
    ]
    outline = prism_xz(_symmetric(half), 480.0, 700.0)
    return blank & outline


def build_gs5_spine(spec: Gs5Spec = GS5):
    """Centre overlay sheet running from the pan bight to the headrest."""
    blank = _strip_yz(SPINE_CURVE, SHEET_T, -34.0, 34.0, shift_forward=2.2)
    outline = prism_xz(
        [(-32.0, 284.0), (32.0, 284.0), (32.0, 970.0), (22.0, 990.0), (-22.0, 990.0), (-32.0, 970.0)],
        250.0,
        700.0,
    )
    spine = blank & outline
    for z in (884.0, 844.0):
        spine = spine - cyl_y(0.0, z, 7.0, 250.0, 700.0)
    return spine


def build_gs5_seat_pan(spec: Gs5Spec = GS5):
    """Folded sheet-aluminium seat pan skin: nose + top skin + bottom skin, hollow inside."""
    top_curve = [
        (0.0, 151.8),
        (3.0, 190.0),
        (8.0, 235.0),
        (14.0, 264.0),
        (22.0, 272.0),
        (48.0, 274.5),
        (85.0, 275.0),
        (330.0, 276.0),
        (338.0, 272.0),
    ]
    bottom_curve = [
        (0.0, 154.0),
        (25.0, 131.0),
        (60.0, 110.0),
        (100.0, 100.0),
        (300.0, 98.0),
        (332.0, 104.0),
    ]
    plan = prism_xy(
        [(-177.0, 0.0), (177.0, 0.0), (195.0, 8.0), (212.5, 30.0), (212.5, 338.0), (-212.5, 338.0), (-212.5, 30.0), (-195.0, 8.0)],
        80.0,
        300.0,
    )
    top = _strip_yz(top_curve, 3.0, -212.5, 212.5) & plan
    bottom = _strip_yz(bottom_curve, 3.0, -212.5, 212.5) & plan
    return stack_add([top, bottom])


def _bolster_outline() -> list[tuple[float, float]]:
    return [
        (72.0, 132.0),
        (68.0, 248.0),
        (96.0, 272.0),
        (300.0, 285.0),
        (360.0, 380.0),
        (420.0, 500.0),
        (430.0, 560.0),
        (436.0, 566.0),
        (432.0, 500.0),
        (438.0, 300.0),
        (424.0, 180.0),
        (380.0, 150.0),
        (300.0, 110.0),
        (210.0, 100.0),
        (110.0, 98.0),
    ]


def _chamfer_triangle(a: tuple[float, float], b: tuple[float, float], c: tuple[float, float], f: float = 0.22):
    """Hexagon following A -> B -> C with each corner cut back by fraction f."""
    def mix(p, q):
        return (p[0] + f * (q[0] - p[0]), p[1] + f * (q[1] - p[1]))

    return [mix(a, b), mix(b, a), mix(b, c), mix(c, b), mix(c, a), mix(a, c)]


def build_gs5_side_bolster(spec: Gs5Spec = GS5, side: int = 1):
    """Lower side rib / bolster sheet with the signature triangular lightening cut-out."""
    x0, x1 = (213.0, 216.0) if side > 0 else (-216.0, -213.0)
    plate = prism_yz(_bolster_outline(), x0, x1)
    hole = _chamfer_triangle((304.0, 275.0), (392.0, 300.0), (352.0, 190.0), 0.20)
    plate = plate - prism_yz(hole, x0 - 1.0, x1 + 1.0)
    return plate


_WING_KNOTS: tuple[tuple[float, float, float], ...] = (
    # s along the bent wing sheet (mm), Z bottom, Z top
    (0.0, 603.0, 772.0),
    (25.0, 590.0, 779.0),
    (67.0, 586.0, 779.0),
    (100.0, 596.0, 775.0),
    (130.0, 620.0, 762.0),
    (155.0, 648.0, 746.0),
    (174.0, 674.0, 722.0),
    (179.0, 684.0, 712.0),
)


def _wing_z(s: float) -> tuple[float, float]:
    ks = _WING_KNOTS
    if s <= ks[0][0]:
        return ks[0][1], ks[0][2]
    for (s0, l0, h0), (s1, l1, h1) in zip(ks[:-1], ks[1:]):
        if s <= s1:
            t = (s - s0) / (s1 - s0)
            return l0 + t * (l1 - l0), h0 + t * (h1 - h0)
    return ks[-1][1], ks[-1][2]


def _wing_plan(side: int, s: float) -> tuple[float, float]:
    """Plan position (X, Y) along the two-segment bent shoulder wing (right side)."""
    root_x, root_y = 205.0, 560.0
    s1 = 67.0
    if s <= s1:
        dx = s * math.cos(math.radians(30.0))
        dy = -s * math.sin(math.radians(30.0))
    else:
        dx = s1 * math.cos(math.radians(30.0)) + (s - s1) * math.cos(math.radians(55.0))
        dy = -s1 * math.sin(math.radians(30.0)) - (s - s1) * math.sin(math.radians(55.0))
    return side * (root_x + dx), root_y + dy


def build_gs5_wing(spec: Gs5Spec = GS5, side: int = 1, segment: str = "inner"):
    """One flat bent-sheet segment of a swept shoulder wing (inner or outer)."""
    if segment == "inner":
        theta = math.radians(30.0)
        s0, s1 = 0.0, 70.0  # 3 mm overlap into the outer segment
    else:
        theta = math.radians(55.0)
        s0, s1 = 67.0, 179.0
    steps = max(6, int((s1 - s0) / 6.0))
    lower = []
    upper = []
    for i in range(steps + 1):
        s = s0 + (s1 - s0) * i / steps
        zl, zh = _wing_z(s)
        lower.append((s - s0, zl))
        upper.append((s - s0, zh))
    face_pts = lower + list(reversed(upper))
    # build the right wing, then mirror it exactly for the left side
    x_start, y_start = _wing_plan(1, s0)
    angle_x = math.cos(theta)
    ex = (angle_x, -math.sin(theta), 0.0)
    ey = (0.0, 0.0, 1.0)
    ez = (-math.sin(theta), -math.cos(theta), 0.0)  # ex x ey, points inboard
    frame = Frame((x_start, y_start, 0.0), ex, ey, ez)
    from build123d import Plane, mirror
    from .geom import polygon

    wing = frame.slab(polygon(face_pts), 0.0, SHEET_T)
    return wing if side > 0 else mirror(wing, about=Plane.YZ)


# =====================================================================================
# Mounts, brackets, floor skid, rear pad
# =====================================================================================


def build_gs5_floor_bracket(spec: Gs5Spec = GS5):
    """Supplied bent L-channel mounting bracket with three long adjustment slots per side.

    Floor flange Z = 0..4 from Y = 85 to 544; upright side walls top out at Z = 71.5.
    """
    hw = 150.0
    wall = 4.0
    ff = spec.floor_bracket_front_y_mm
    fr = spec.floor_bracket_rear_y_mm
    plan = [
        (-hw, ff),
        (hw, ff),
        (hw, 390.0),
        (120.0, 512.0),
        (70.0, fr),
        (-70.0, fr),
        (-120.0, 512.0),
        (-hw, 390.0),
    ]
    body = prism_xy(plan, 0.0, 4.0)
    profile = [
        (ff + 5.0, 3.0),
        (ff + 20.0, 71.5),
        (392.0, 71.5),
        (fr, 3.0),
    ]
    for xc in (-hw - wall / 2.0, hw + wall / 2.0):
        body = body + prism_yz(profile, xc - wall / 2.0, xc + wall / 2.0)
    # three long adjustment slots through each upright wall
    for xc in (-hw - wall / 2.0, hw + wall / 2.0):
        for zc in (19.0, 31.0, 43.0):
            slot = Frame((0.0, 244.5, zc), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0), (1.0, 0.0, 0.0)).slab(
                RectangleRounded(203.0, 7.0, 3.4), -1.0, wall + 1.0
            )
            body = body - Pos(xc - wall / 2.0, 0.0, 0.0) * slot
        # round fastener holes fore and aft of the slots
        for y, z, dia in ((125.0, 53.0, 11.0), (410.0, 31.0, 11.0), (475.0, 16.0, 9.0)):
            body = body - cyl_x(xc - 4.0, xc + 4.0, y, z, dia)
    # floor mounting holes
    for x in (-100.0, 100.0):
        for y in (112.0, 470.0):
            body = body - cyl_z(x, y, 11.0, -1.0, 5.0)
        body = body - cyl_z(x * 0.7, 520.0, 9.0, -1.0, 5.0)
    return body


def build_gs5_front_bracket(spec: Gs5Spec = GS5, side: int = 1):
    """One formed sheet-metal front pedestal bracket (71.5 mm tall) with outer slotted ear."""
    xc = side * spec.front_bracket_x_mm
    ztop = 71.5
    # hollow trapezoid pod open front-to-back
    outer = prism_xz(
        [(xc - 54.0, 8.0), (xc + 54.0, 8.0), (xc + 48.0, ztop), (xc - 48.0, ztop)],
        92.0,
        196.0,
    )
    inner = prism_xz(
        [(xc - 44.0, 14.0), (xc + 44.0, 14.0), (xc + 39.0, ztop - 5.0), (xc - 39.0, ztop - 5.0)],
        88.0,
        200.0,
    )
    pod = outer - inner
    foot = box(xc - 54.0, xc + 54.0, 88.0, 198.0, 3.5, 8.0)
    top = box(xc - 46.0, xc + 46.0, 94.0, 186.0, ztop - 4.0, ztop)
    for y in (118.0, 162.0):
        top = top - cyl_z(xc, y, 9.0, ztop - 5.0, ztop + 1.0)
    body = stack_add([pod, foot, top])
    # outer slotted ear plate (YZ plane at the outboard side, 6 mm thick)
    x_out = side * 225.0
    ear_frame = Frame((x_out, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0), (1.0, 0.0, 0.0))
    ear = ear_frame.slab(rrect(140.0, 196.0, 7.0, ztop, 5.0), 0.0, 6.0) if side > 0 else ear_frame.slab(
        rrect(140.0, 196.0, 7.0, ztop, 5.0), -6.0, 0.0
    )
    for zc in (27.0, 54.0):
        slot = Frame((x_out - 12.0, 152.0, zc), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0), (1.0, 0.0, 0.0)).slab(
            RectangleRounded(38.0, 8.0, 3.7), 0.0, 24.0
        )
        ear = ear - slot
    for y, z in ((165.0, 39.0),):
        ear = ear - cyl_x(x_out - 12.0, x_out + 12.0, y, z, 8.0)
    return stack_add([body, ear])


def build_gs5_rear_bracket(spec: Gs5Spec = GS5, side: str = "right"):
    """One rear vertical mounting bracket plate with the published hole patterns."""
    sign = 1.0 if side == "right" else -1.0
    bf = _back_frame(spec)
    u0, u1 = sorted((sign * spec.bracket_plate_inner_x_mm, sign * spec.bracket_plate_outer_x_mm))
    v0, v1 = spec.bracket_bottom_v_mm, spec.bracket_top_v_mm
    thick = spec.bracket_plate_thickness_mm
    plate = bf.slab(rrect(u0, u1, v0, v1, spec.bracket_plate_corner_r_mm), -thick, 0.0)
    for v in spec.main_hole_rows_v_mm:
        u = sign * spec.mount_hole_pitch_x_mm / 2.0
        plate = plate - bf.cylinder(u, v, -thick - 1.5, 1.5, spec.mount_hole_dia_mm)
        boss = bf.cylinder(u, v, -thick - 3.0, -thick + 0.2, 18.0) - bf.cylinder(u, v, -thick - 4.0, -thick + 1.0, spec.mount_hole_dia_mm)
        plate = plate + boss
    for v in spec.secondary_hole_rows_v_mm:
        u = sign * spec.secondary_hole_pitch_x_mm / 2.0
        plate = plate - bf.cylinder(u, v, -thick - 1.5, 1.5, spec.secondary_hole_dia_mm)
    return plate


def build_gs5_mount_pad(spec: Gs5Spec = GS5):
    """Rear mounting pad (Y = 580..608) with the three O8 centreline holes."""
    y = spec.gbelt_mount_plane_y_mm
    pad = box(-spec.rear_mount_pad_width_mm / 2.0, spec.rear_mount_pad_width_mm / 2.0, y - 28.0, y, 733.0, 950.0)
    for z in spec.gbelt_mount_hole_z_mm:
        pad = pad - cyl_y(0.0, z, spec.centreline_hole_dia_mm, y - 29.0, y + 1.0)
    return pad


# =====================================================================================
# Pressure panels (flat coated aluminium plates with circular AST puck knock-outs)
# =====================================================================================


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
    """One flat 5 mm aluminium back pressure plate with circular puck knockout groove."""
    bf = _back_frame(spec)
    uc, vc = _back_panel_center(spec)
    uc *= side
    face = polygon_abs(_back_panel_outline(uc, vc))
    w0 = spec.shell_thickness_mm + spec.back_panel_standoff_mm
    w1 = w0 + spec.back_panel_thickness_mm
    panel = bf.slab(face, w0, w1)
    # circular score / knockout groove (1 mm wide, 0.8 mm deep)
    vk = spec.back_panel_boss_v_mm
    ring = bf.cylinder(uc, vk, w1 - 0.8, w1 + 1.0, 79.0) - bf.cylinder(uc, vk, w1 - 0.8, w1 + 1.0, 77.0)
    panel = panel - (ring & bf.cylinder(uc, vk, w1 - 0.85, w1 + 0.1, 80.0))
    # two small puck-lead holes inside the knock-out
    for dv in (-22.0, 22.0):
        panel = panel - bf.cylinder(uc, vk + dv, w0 - 1.0, w1 + 1.0, 5.0)
    return panel


def polygon_abs(pts: list[tuple[float, float]]):
    from build123d import Polyline, make_face

    return make_face(Polyline(*pts, close=True))


def build_gs5_back_panel_screws(spec: Gs5Spec = GS5, side: int = 1) -> list[object]:
    """Black button-head screws on one back pressure plate."""
    bf = _back_frame(spec)
    uc, vc = _back_panel_center(spec)
    uc *= side
    w0 = spec.shell_thickness_mm + spec.back_panel_standoff_mm + spec.back_panel_thickness_mm
    screws = []
    for du, dv in ((-34.0, 92.0), (34.0, 92.0), (-34.0, -118.0), (34.0, -118.0)):
        screws.append(bf.cylinder(uc + du, vc + dv, w0 - 0.2, w0 + 3.0, 9.5))
    for dv in (-29.0, 29.0):
        screws.append(bf.cylinder(uc, spec.back_panel_boss_v_mm + dv, w0 - 0.2, w0 + 2.4, 6.0))
    return screws


def build_gs5_seat_panel(spec: Gs5Spec = GS5, side: int = 1):
    """One flat 5 mm aluminium seat-bottom pressure plate with circular puck knockout."""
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
    face = polygon_abs([(uc + du, vc + dv) for du, dv in rel])
    panel = sf.slab(face, 0.0, spec.seat_panel_thickness_mm)
    # circular AST puck knock-out near the rear (bight) end of the seat plate
    yk = 300.0
    w1 = spec.seat_panel_thickness_mm
    ring = sf.cylinder(uc, yk, w1 - 0.8, w1 + 1.0, 79.0) - sf.cylinder(uc, yk, w1 - 0.8, w1 + 1.0, 77.0)
    panel = panel - (ring & sf.cylinder(uc, yk, w1 - 0.85, w1 + 0.1, 80.0))
    for dv in (-22.0, 22.0):
        panel = panel - sf.cylinder(uc, yk + dv, -1.0, w1 + 1.0, 5.0)
    return panel


def build_gs5_seat_panel_screws(spec: Gs5Spec = GS5, side: int = 1) -> list[object]:
    sf = Frame((0.0, 0.0, spec.seat_panel_top_z_mm), (1, 0, 0), (0, 1, 0), (0, 0, 1))
    uc = side * (spec.seat_panel_inner_x_mm + spec.seat_panel_width_mm / 2.0)
    vc = spec.seat_panel_front_y_mm + spec.seat_panel_length_mm / 2.0
    heads = []
    for du, dv in ((-36.0, -105.0), (36.0, -105.0), (-36.0, 75.0), (36.0, 75.0)):
        heads.append(sf.cylinder(uc + du, vc + dv, -0.2, 3.0, 9.5))
    for dy in (-29.0, 29.0):
        heads.append(sf.cylinder(uc, 300.0 + dy, -0.2, 2.4, 6.0))
    return heads


# =====================================================================================
# Drive modules, fans, badges, looms, connectors
# =====================================================================================


def build_gs5_upper_module(spec: Gs5Spec = GS5, side: int = 1):
    """One upper rear actuator / drive module box (rear face at negative w)."""
    bf = _back_frame(spec)
    uc = side * spec.upper_module_offset_x_mm
    vc = spec.upper_module_v_mm
    hu, hv = spec.upper_module_w_mm / 2.0, spec.upper_module_h_mm / 2.0
    w_front = -4.0
    w_rear = w_front - spec.upper_module_d_mm
    body = bf.slab(rrect(uc - hu, uc + hu, vc - hv, vc + hv, 14.0), w_rear, w_front)
    vfan = vc + 28.0
    body = body - bf.cylinder(uc, vfan, w_rear - 2.0, w_rear + 9.0, 74.0)
    for dv in (-78.0, -68.0, -58.0, 82.0):
        body = body - bf.place(Pos(uc, vc + dv, w_rear - 1.0) * extrude(RectangleRounded(84.0, 5.0, 2.0), amount=4.0))
    return body


def build_gs5_fan(spec: Gs5Spec = GS5, side: int = 1):
    """Fan grille / hub / blades seated in an upper drive module's rear recess."""
    bf = _back_frame(spec)
    uc = side * spec.upper_module_offset_x_mm
    vc = spec.upper_module_v_mm + 28.0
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
        body = body - bf.place(Pos(uc, vc + dv, w_rear - 1.0) * extrude(RectangleRounded(88.0, 4.0, 1.8), amount=3.5))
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
        body = body - sf.place(Pos(xc + dx, yc, z1 - 2.0) * extrude(RectangleRounded(8.0, 86.0, 3.5), amount=3.0))
    return body


def build_gs5_module_badge(spec: Gs5Spec = GS5, side: int = 1, upper: bool = True):
    """Raised 'GS-5' lettering on a rear drive module."""
    if upper:
        v_bottom = spec.upper_module_v_mm - 104.0
        w_rear = -4.0 - spec.upper_module_d_mm
        height = 22.0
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
            (side * 64.0, 445.0, w_up_rear),
            (side * 50.0, 420.0, w_up_rear - 10.0),
            (side * 38.0, 380.0, w_up_rear - 5.0),
            (side * 30.0, 310.0, -64.0),
            (side * 25.0, 200.0, -60.0),
            (side * 18.0, 98.0, -48.0),
        ]
        lo = [
            (side * 104.0, 268.0, w_lo_rear),
            (side * 72.0, 238.0, w_lo_rear - 12.0),
            (side * 48.0, 190.0, -66.0),
            (side * 32.0, 130.0, -60.0),
            (side * 18.0, 88.0, -48.0),
        ]
        cables.append(bf.place(tube(up, 10.0)))
        cables.append(bf.place(tube(lo, 10.0)))
    return cables


def build_gs5_connectors(spec: Gs5Spec = GS5) -> list[object]:
    """Four inline connector blocks where the looms meet at the rear hub."""
    bf = _back_frame(spec)
    blocks = []
    for u, v in ((-24.0, 70.0), (24.0, 70.0), (-9.0, 104.0), (9.0, 104.0)):
        blocks.append(bf.slab(rrect(u - 11.0, u + 11.0, v - 15.0, v + 15.0, 4.0), -56.0, -40.0))
    return blocks


# =====================================================================================
# Sheet fasteners
# =====================================================================================


def build_gs5_sheet_bolts(spec: Gs5Spec = GS5) -> list[tuple[str, object]]:
    """Visible black button-head bolts holding the bolted sheet seat together."""
    bolts: list[tuple[str, object]] = []
    # headrest seam (six bolts across the width, on the overlap band Z 836..862)
    for i, x in enumerate((-100.0, -60.0, -20.0, 20.0, 60.0, 100.0)):
        head = cyl_y(x, 851.0, 10.0, 580.0, 589.0)
        bolts.append((f"headrest-{i + 1}", head))
    # side bolster bolts on each flank (outside the 3 mm bolster sheet)
    for side, tag in ((1, "r"), (-1, "l")):
        for j, (y, z) in enumerate(((92.0, 250.0), (70.0, 170.0), (302.0, 279.0), (386.0, 352.0), (436.0, 505.0), (252.0, 119.0))):
            x0, x1 = (215.0, 222.0) if side > 0 else (-222.0, -215.0)
            bolts.append((f"bolster-{tag}-{j + 1}", cyl_x(x0, x1, y, z, 11.0)))
        for j, z in enumerate((626.0, 685.0, 743.0)):
            x0, x1 = (210.0, 216.0) if side > 0 else (-216.0, -210.0)
            bolts.append((f"wing-{tag}-{j + 1}", cyl_x(x0, x1, 552.0, z, 11.0)))
    return bolts


__all__ = [
    "BACK_CURVE",
    "HEADREST_CURVE",
    "SHEET_T",
    "SPINE_CURVE",
    "build_gs5_back_panel",
    "build_gs5_back_panel_screws",
    "build_gs5_back_shell",
    "build_gs5_cables",
    "build_gs5_connectors",
    "build_gs5_fan",
    "build_gs5_floor_bracket",
    "build_gs5_front_bracket",
    "build_gs5_harness_trim",
    "build_gs5_headrest",
    "build_gs5_lower_module",
    "build_gs5_module_badge",
    "build_gs5_mount_pad",
    "build_gs5_rear_bracket",
    "build_gs5_seat_module",
    "build_gs5_seat_pan",
    "build_gs5_seat_panel",
    "build_gs5_seat_panel_screws",
    "build_gs5_sheet_bolts",
    "build_gs5_side_bolster",
    "build_gs5_spine",
    "build_gs5_upper_module",
    "build_gs5_wing",
]
