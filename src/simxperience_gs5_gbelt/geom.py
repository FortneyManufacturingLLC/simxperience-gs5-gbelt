# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Small first-party build123d helpers for the GS-5 / G-Belt models.

The shared model frame is +X right (seen from the front), +Y rearward and +Z
up.  Dimensions are millimetres.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import reduce
from operator import add

from build123d import (
    Axis,
    Box,
    Circle,
    Compound,
    Cylinder,
    Edge,
    Face,
    Location,
    Plane,
    Polyline,
    Pos,
    Rectangle,
    RectangleRounded,
    Rot,
    Sketch,
    Solid,
    Spline,
    Wire,
    extrude,
    fillet,
    make_face,
    sweep,
)
from OCP.gp import gp_Trsf
from OCP.TopLoc import TopLoc_Location


@dataclass(frozen=True)
class AssemblyInstance:
    """One placed body of an assembly, grouped for export and the viewer."""

    name: str
    part_key: str
    group: str
    body: object


#: Local sketch (u, v) -> world (X, Z); local +z -> world -Y.
XZ_TO_NEG_Y = ((1.0, 0.0, 0.0), (0.0, 0.0, 1.0), (0.0, -1.0, 0.0))
#: Local sketch (u, v) -> world (Y, Z); local +z -> world +X.
YZ_TO_X = ((0.0, 1.0, 0.0), (0.0, 0.0, 1.0), (1.0, 0.0, 0.0))
#: Identity: local (u, v) -> world (X, Y); local +z -> world +Z.
XY_TO_Z = ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))


def place(shape, origin, ex, ey, ez):
    """Move ``shape`` by the rigid frame (origin, ex, ey, ez)."""
    trsf = gp_Trsf()
    trsf.SetValues(
        ex[0], ey[0], ez[0], origin[0],
        ex[1], ey[1], ez[1], origin[1],
        ex[2], ey[2], ez[2], origin[2],
    )
    return shape.moved(Location(TopLoc_Location(trsf)))


def moved(shape, cx: float, cy: float):
    return Pos(cx, cy) * shape


def translated(shape, dx: float = 0.0, dy: float = 0.0, dz: float = 0.0):
    """Translate a shape in world coordinates."""
    return Pos(dx, dy, dz) * shape


def rrect(x0: float, x1: float, y0: float, y1: float, radius: float = 0.0) -> Sketch:
    """Rounded rectangle in a 2-D sketch plane, given corner extents."""
    w, h = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    r = max(0.0, min(radius, w / 2.0 - 1e-6, h / 2.0 - 1e-6))
    shape = RectangleRounded(w, h, r) if r > 0 else Rectangle(w, h)
    return moved(shape, cx, cy)


def circle(cx: float, cy: float, diameter: float) -> Sketch:
    return moved(Circle(diameter / 2.0), cx, cy)


def polygon(pts: list[tuple[float, float]]) -> Face:
    """A filled closed 2-D polygon in the sketch plane."""
    return make_face(Polyline(*pts, close=True))


def slab(face, plane: tuple, origin: tuple[float, float, float], thickness: float):
    """Extrude a 2-D face along the plane's local +z from ``origin``."""
    return place(extrude(face, amount=thickness), origin, *plane)


def slab_centered(face, plane: tuple, origin: tuple[float, float, float], thickness: float):
    """Extrude a 2-D face symmetrically about the plane origin along local z."""
    return place(
        extrude(face, amount=thickness / 2.0, both=True), origin, *plane
    )


def box(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float):
    """Axis-aligned box from corner extents."""
    return Pos((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0) * Box(
        x1 - x0, y1 - y0, z1 - z0
    )


def cyl_x(x0: float, x1: float, y: float, z: float, diameter: float):
    return Pos((x0 + x1) / 2.0, y, z) * Rot(0, 90, 0) * Cylinder(diameter / 2.0, x1 - x0)


def cyl_y(x: float, z: float, diameter: float, y0: float, y1: float):
    return Pos(x, (y0 + y1) / 2.0, z) * Rot(-90, 0, 0) * Cylinder(diameter / 2.0, y1 - y0)


def cyl_z(x: float, y: float, diameter: float, z0: float, z1: float):
    return Pos(x, y, (z0 + z1) / 2.0) * Cylinder(diameter / 2.0, z1 - z0)


def ring_x(x0: float, x1: float, y: float, z: float, od: float, id_: float):
    return cyl_x(x0, x1, y, z, od) - cyl_x(x0 - 1.0, x1 + 1.0, y, z, id_)


def ring_y(x: float, z: float, od: float, id_: float, y0: float, y1: float):
    return cyl_y(x, z, od, y0, y1) - cyl_y(x, z, id_, y0 - 0.5, y1 + 0.5)


def prism_yz(points: list[tuple[float, float]], x0: float, x1: float):
    """Extrude a closed (Y, Z) polygon along X from ``x0`` to ``x1``."""
    face = polygon([(y, z) for y, z in points])
    return slab(face, YZ_TO_X, (x0, 0.0, 0.0), x1 - x0)


def prism_xz(points: list[tuple[float, float]], y0: float, y1: float):
    """Extrude a closed (X, Z) polygon along Y from ``y0`` to ``y1``."""
    face = polygon([(x, z) for x, z in points])
    return slab(face, XZ_TO_NEG_Y, (0.0, y1, 0.0), y1 - y0)


def prism_xy(points: list[tuple[float, float]], z0: float, z1: float):
    """Extrude a closed (X, Y) polygon along Z from ``z0`` to ``z1``."""
    face = polygon([(x, y) for x, y in points])
    return slab(face, XY_TO_Z, (0.0, 0.0, z0), z1 - z0)


@dataclass(frozen=True)
class Frame:
    """Orthonormal right-handed local frame anchored at ``origin``.

    Local +z is ``ez`` and local +x / +y are ``ex`` / ``ey``.
    """

    origin: tuple[float, float, float]
    ex: tuple[float, float, float]
    ey: tuple[float, float, float]
    ez: tuple[float, float, float]

    def point(self, u: float = 0.0, v: float = 0.0, w: float = 0.0) -> tuple[float, float, float]:
        return (
            self.origin[0] + u * self.ex[0] + v * self.ey[0] + w * self.ez[0],
            self.origin[1] + u * self.ex[1] + v * self.ey[1] + w * self.ez[1],
            self.origin[2] + u * self.ex[2] + v * self.ey[2] + w * self.ez[2],
        )

    def place(self, shape):
        return place(shape, self.origin, self.ex, self.ey, self.ez)

    def slab(self, face, w0: float = 0.0, w1: float = 0.0):
        return self.place(extrude(face, amount=w1 - w0).moved(Location((0, 0, w0))))

    def box(self, u0: float, u1: float, v0: float, v1: float, w0: float, w1: float):
        ux, uy, uz = 0.5 * (u0 + u1), 0.5 * (v0 + v1), 0.5 * (w0 + w1)
        local = Pos(ux, uy, uz) * Box(u1 - u0, v1 - v0, w1 - w0)
        return self.place(local)

    def cylinder(self, u: float, v: float, w0: float, w1: float, diameter: float):
        local = Pos(u, v, 0.5 * (w0 + w1)) * Cylinder(diameter / 2.0, w1 - w0)
        return self.place(local)

    def poly_prism(self, pts_uv: list[tuple[float, float]], w0: float, w1: float):
        return self.slab(polygon(pts_uv), w0, w1)


def stack_add(shapes):
    """Fuse a list of solids, returning the first if fusing fails."""
    shapes = [s for s in shapes if s is not None]
    if not shapes:
        return Compound(children=[])
    if len(shapes) == 1:
        return shapes[0]
    try:
        return reduce(add, shapes)
    except Exception:
        return Compound(children=shapes)


def try_fillet(shape, edges, radius: float):
    """Fillet selected edges, returning the unfilleted shape if OCCT refuses."""
    if radius <= 0 or not edges:
        return shape
    try:
        return fillet(edges, radius)
    except Exception:
        return shape


def tube(points: list[tuple[float, float, float]], diameter: float):
    """Round cable/pipe swept along a smooth spline through ``points``."""
    pts = [tuple(p) for p in points]
    path = Spline(*pts)
    start = path @ 0.0
    tangent = path % 0.0
    profile = Plane(origin=start, z_dir=tangent) * Circle(diameter / 2.0)
    try:
        return sweep(profile, path=path)
    except Exception:
        # Degenerate-spline fallback: a chain of straight round segments.
        pieces = []
        for a, b in zip(pts[:-1], pts[1:]):
            dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
            length = (dx * dx + dy * dy + dz * dz) ** 0.5
            if length < 1e-6:
                continue
            axis = (dy / length, -dx / length, 0.0) if abs(dz) < 1e-6 else (0.0, -dz / length, dy / length)
            # Generic segment cylinder: build along +Z then orient.
            from build123d import Vector
            from OCP.gp import gp_Ax1, gp_Dir, gp_Pnt, gp_Trsf, gp_Vec
            from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform

            seg = Cylinder(diameter / 2.0, length)
            # align local +Z to segment using build123d Plane
            mid = Plane(origin=a, z_dir=Vector(dx, dy, dz))
            pieces.append(mid * Pos(0, 0, length / 2.0) * seg)
        return stack_add(pieces)


def bolt_head(shape_origin: tuple[float, float, float], ex, ey, ez, dia: float = 10.0, height: float = 4.0):
    """Low socket/button head sitting proud along local +ez."""
    base = Frame(shape_origin, ex, ey, ez)
    return base.cylinder(0.0, 0.0, 0.0, height, dia)


__all__ = [
    "AssemblyInstance",
    "Frame",
    "XY_TO_Z",
    "XZ_TO_NEG_Y",
    "YZ_TO_X",
    "bolt_head",
    "box",
    "circle",
    "cyl_x",
    "cyl_y",
    "cyl_z",
    "moved",
    "place",
    "polygon",
    "prism_xy",
    "prism_xz",
    "prism_yz",
    "ring_x",
    "ring_y",
    "rrect",
    "slab",
    "slab_centered",
    "stack_add",
    "translated",
    "try_fillet",
    "tube",
]
