# SPDX-License-Identifier: CERN-OHL-S-2.0
"""G-Belt geometry for the SimXperience GS-5 G-Seat + G-Belt reference models.

The G-Belt builders work in the G-Belt local frame: tall seat-facing mounting
face at Y = 0, logo face at Y = 104.4, mid-height at Z = 0, millimetres.
model.build_instances places these bodies at (0, 608.0, 821.9) mm for the
combined stack.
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
    extrude,
    fillet,
    scale,
)

from . import font
from .geom import (
    Frame,
    XZ_TO_NEG_Y,
    box,
    cyl_x,
    cyl_y,
    cyl_z,
    polygon,
    prism_xy,
    prism_yz,
    rrect,
    slab,
    stack_add,
    try_fillet,
    tube,
)
from .params import GBELT, GBeltSpec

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
]
