# SPDX-License-Identifier: CERN-OHL-S-2.0
"""A tiny first-party stroke font for raised wordmarks and panel legends.

Glyphs are simple strokes on a 4 x 6 grid, expanded into thin extruded plates.
Using our own stroke data keeps the CAD exports byte-reproducible on machines
without vendor fonts (and avoids embedding any third-party font).  It is a
lettering stand-in, not a copy of RSL's typeface.
"""
from __future__ import annotations

from functools import reduce
from operator import add

from build123d import Compound, Polyline, Location, extrude, make_face
from OCP.gp import gp_Trsf
from OCP.TopLoc import TopLoc_Location

# Each glyph is a list of strokes in a 4-wide x 6-high cell (v up).  Lower-case
# letters share the x-height grid; p descends to v = -2, d rises to v = 7.
_GLYPHS: dict[str, tuple[tuple[tuple[float, float], tuple[float, float]], ...]] = {
    " ": (),
    "-": (((0.6, 3.0), (3.4, 3.0)),),
    ".": (((2.0, 0.0), (2.2, 0.0)),),
    "0": (((0, 0), (0, 6)), ((0, 6), (4, 6)), ((4, 6), (4, 0)), ((4, 0), (0, 0))),
    "1": (((1.0, 4.6), (2.7, 6.0)), ((2.7, 6.0), (2.7, 0)), ((1.2, 0), (4.0, 0))),
    "2": (
        ((0, 6), (4, 6)), ((4, 6), (4, 3.2)), ((4, 3.2), (0, 3.2)),
        ((0, 3.2), (0, 0)), ((0, 0), (4, 0)),
    ),
    "4": (((0, 6), (0, 3.0)), ((0, 3.0), (4, 3.0)), ((4, 6), (4, 0))),
    "5": (
        ((4, 6), (0, 6)), ((0, 6), (0, 3.4)), ((0, 3.4), (3.2, 3.4)),
        ((3.2, 3.4), (4, 2.6)), ((4, 2.6), (4, 0.9)), ((4, 0.9), (3.2, 0)),
        ((3.2, 0), (0, 0)),
    ),
    "6": (
        ((4, 6), (0, 6)), ((0, 6), (0, 0)), ((0, 0), (4, 0)), ((4, 0), (4, 3.2)),
        ((4, 3.2), (0, 3.2)),
    ),
    "7": (((0, 6), (4, 6)), ((4, 6), (1.6, 0))),
    "8": (
        ((0, 0), (0, 6)), ((0, 6), (4, 6)), ((4, 6), (4, 0)), ((4, 0), (0, 0)),
        ((0, 3), (4, 3)),
    ),
    "9": (
        ((4, 2.8), (4, 6)), ((4, 6), (0, 6)), ((0, 6), (0, 2.8)), ((0, 2.8), (4, 2.8)),
        ((4, 2.8), (4, 0)),
    ),
    "3": (
        ((0, 6), (4, 6)), ((4, 6), (4, 0)), ((4, 0), (0, 0)), ((0, 3), (4, 3)),
    ),
    "A": (((0, 0), (0, 6)), ((4, 0), (4, 6)), ((0, 6), (4, 6)), ((0, 3.0), (4, 3.0))),
    "B": (
        ((0, 0), (0, 6)), ((0, 6), (3.6, 6)), ((3.6, 6), (4, 5.2)), ((4, 5.2), (4, 3.6)),
        ((4, 3.6), (3.4, 3.0)), ((3.4, 3.0), (0, 3.0)), ((3.4, 3.0), (4, 2.4)),
        ((4, 2.4), (4, 0.8)), ((4, 0.8), (3.4, 0)), ((3.4, 0), (0, 0)),
    ),
    "C": (((0, 6), (4, 6)), ((0, 6), (0, 0)), ((0, 0), (4, 0))),
    "D": (
        ((0, 0), (0, 6)), ((0, 6), (3.3, 6)), ((3.3, 6), (4, 5.2)),
        ((4, 5.2), (4, 0.8)), ((4, 0.8), (3.3, 0)), ((3.3, 0), (0, 0)),
    ),
    "E": (((0, 0), (0, 6)), ((0, 6), (4, 6)), ((0, 3), (3.4, 3)), ((0, 0), (4, 0))),
    "F": (((0, 0), (0, 6)), ((0, 6), (4, 6)), ((0, 3), (3.4, 3))),
    "G": (
        ((4, 6), (0, 6)), ((0, 6), (0, 0)), ((0, 0), (4, 0)), ((4, 0), (4, 2.8)),
        ((4, 2.8), (2.0, 2.8)),
    ),
    "H": (((0, 0), (0, 6)), ((4, 0), (4, 6)), ((0, 3), (4, 3))),
    "I": (((2, 0), (2, 6)), ((1, 6), (3, 6)), ((1, 0), (3, 0))),
    "K": (((0, 0), (0, 6)), ((0, 3), (4, 6)), ((0, 3), (4, 0))),
    "L": (((0, 0), (0, 6)), ((0, 0), (4, 0))),
    "M": (((0, 0), (0, 6)), ((0, 6), (2, 3.2)), ((2, 3.2), (4, 6)), ((4, 6), (4, 0))),
    "N": (((0, 0), (0, 6)), ((0, 6), (4, 0)), ((4, 0), (4, 6))),
    "O": (((0, 0), (0, 6)), ((0, 6), (4, 6)), ((4, 6), (4, 0)), ((4, 0), (0, 0))),
    "P": (((0, 0), (0, 6)), ((0, 6), (4, 6)), ((4, 6), (4, 3.2)), ((4, 3.2), (0, 3.2))),
    "R": (
        ((0, 0), (0, 6)), ((0, 6), (4, 6)), ((4, 6), (4, 3.4)), ((4, 3.4), (0, 3.4)),
        ((1.8, 3.4), (4, 0)),
    ),
    "S": (
        ((0, 6), (4, 6)), ((0, 6), (0, 3.2)), ((0, 3.2), (4, 3.2)),
        ((4, 3.2), (4, 0)), ((4, 0), (0, 0)),
    ),
    "T": (((0, 6), (4, 6)), ((2, 6), (2, 0))),
    "U": (((0, 6), (0, 0)), ((0, 0), (4, 0)), ((4, 0), (4, 6))),
    "V": (((0, 6), (2, 0)), ((2, 0), (4, 6))),
    "W": (((0, 6), (0.5, 0)), ((0.5, 0), (2, 3.8)), ((2, 3.8), (3.5, 0)), ((3.5, 0), (4, 6))),
    "X": (((0, 0), (4, 6)), ((0, 6), (4, 0))),
    "Y": (((0, 6), (2, 3.2)), ((4, 6), (2, 3.2)), ((2, 3.2), (2, 0))),
    "d": (((4, 7), (4, 0)), ((4, 6), (0, 6)), ((0, 6), (0, 0)), ((0, 0), (4, 0))),
    "e": (
        ((0, 6), (4, 6)), ((0, 6), (0, 0)), ((0, 3), (4, 3)), ((0, 0), (4, 0)),
        ((4, 3), (4, 0)),
    ),
    "f": (((1.3, 0), (1.3, 6)), ((1.3, 6), (4, 6)), ((1.3, 3.6), (3.4, 3.6))),
    "o": (((0, 0), (0, 6)), ((0, 6), (4, 6)), ((4, 6), (4, 0)), ((4, 0), (0, 0))),
    "p": (((0, -2), (0, 6)), ((0, 6), (4, 6)), ((4, 6), (4, 0.2)), ((4, 0.2), (0, 0.2))),
    "r": (((0, 0), (0, 6)), ((0, 6), (4, 6)), ((4, 6), (4, 4.4))),
    "w": (((0, 6), (0.5, 0)), ((0.5, 0), (2, 3.8)), ((2, 3.8), (3.5, 0)), ((3.5, 0), (4, 6))),
}

# Local sketch frame -> world: front faces -Y, rear faces +Y.  For the rear
# plane local +u maps to world -X so lettering reads correctly from behind.
_FRONT = ((1.0, 0.0, 0.0), (0.0, 0.0, 1.0), (0.0, -1.0, 0.0))
_REAR = ((-1.0, 0.0, 0.0), (0.0, 0.0, 1.0), (0.0, 1.0, 0.0))


def _place(shape, origin, ex, ey, ez):
    trsf = gp_Trsf()
    trsf.SetValues(
        ex[0], ey[0], ez[0], origin[0],
        ex[1], ey[1], ez[1], origin[1],
        ex[2], ey[2], ez[2], origin[2],
    )
    return shape.moved(Location(TopLoc_Location(trsf)))


def _stroke_face(
    p0: tuple[float, float],
    p1: tuple[float, float],
    stroke: float,
):
    """A butt-ended rectangular stroke between p0 and p1 in the sketch plane."""
    x0, z0 = p0
    x1, z1 = p1
    dx, dz = x1 - x0, z1 - z0
    length = (dx * dx + dz * dz) ** 0.5
    if length < 1e-9:
        return None
    ux, uz = dx / length, dz / length
    nx, nz = -uz * stroke / 2.0, ux * stroke / 2.0
    ex, ez = ux * stroke / 2.0, uz * stroke / 2.0
    pts = [
        (x0 - ex + nx, z0 - ez + nz),
        (x1 + ex + nx, z1 + ez + nz),
        (x1 + ex - nx, z1 + ez - nz),
        (x0 - ex - nx, z0 - ez - nz),
    ]
    return make_face(Polyline(*pts, close=True))


def _glyph_faces(
    glyph,
    *,
    cell_u: float,
    scale: float,
    origin_z: float,
    stroke: float,
    italic: float,
) -> list:
    faces = []
    for (ax, az), (bx, bz) in glyph:
        # Shear about the baseline: italic leans right as the glyph rises.
        x0 = cell_u + (ax + italic * az) * scale
        z0 = origin_z + az * scale
        x1 = cell_u + (bx + italic * bz) * scale
        z1 = origin_z + bz * scale
        face = _stroke_face((x0, z0), (x1, z1), stroke)
        if face is not None:
            faces.append(face)
    return faces


def _finish(pieces: list, *, origin: tuple[float, float, float], facing: str, fuse: bool):
    if not pieces:
        return Compound(children=[])
    ex, ey, ez = _FRONT if facing == "front" else _REAR
    placed = [_place(piece, origin, ex, ey, ez) for piece in pieces]
    if fuse and len(placed) > 1:
        try:
            return reduce(add, placed)
        except Exception:
            pass
    if len(placed) == 1:
        return placed[0]
    return Compound(children=placed)


def _text_local(
    text: str,
    *,
    height: float,
    origin_u: float,
    origin_z: float,
    thickness: float,
    italic: float,
    spacing: float,
    stroke: float | None,
    fuse: bool,
) -> list:
    """Return extruded letter solids; fuse the stroke faces in 2D first when asked."""
    scale = height / 6.0
    stroke = stroke if stroke is not None else 0.16 * height
    advance = (4.0 + spacing) * scale
    faces: list = []
    for index, char in enumerate(text):
        glyph = _GLYPHS.get(char)
        if glyph is None:
            raise KeyError(f"no stroke glyph for {char!r}")
        faces.extend(
            _glyph_faces(
                glyph,
                cell_u=origin_u + index * advance,
                scale=scale,
                origin_z=origin_z,
                stroke=stroke,
                italic=italic,
            )
        )
    if not faces:
        return []
    if fuse and len(faces) > 1:
        try:
            # 2-D face union is far cheaper than fusing prisms and extrudes each
            # connected component as one clean solid.
            merged = reduce(add, faces)
            return [extrude(merged, amount=thickness)]
        except Exception:
            pass
    return [extrude(face, amount=thickness) for face in faces]


def text_width(text: str, height: float, spacing: float = 0.75, italic: float = 0.0) -> float:
    """Width of ``text`` at ``height`` mm (local u extent, no trailing spacing)."""
    scale = height / 6.0
    advance = (4.0 + spacing) * scale
    return (len(text) - 1) * advance + (4.0 + abs(italic) * 6.0) * scale


def text_solid(
    text: str,
    *,
    height: float,
    origin_u: float = 0.0,
    origin_z: float = 0.0,
    thickness: float = 0.3,
    italic: float = 0.0,
    spacing: float = 0.75,
    stroke: float | None = None,
    fuse: bool = True,
):
    """Return raised ``text`` in a local front frame.

    Local ``u`` is the horizontal position and ``v`` the vertical, with the
    baseline at ``origin_z``.  Use :func:`place_front` / :func:`place_rear` to
    drop the result onto a cabinet face.
    """
    pieces = _text_local(
        text,
        height=height,
        origin_u=origin_u,
        origin_z=origin_z,
        thickness=thickness,
        italic=italic,
        spacing=spacing,
        stroke=stroke,
        fuse=fuse,
    )
    if not pieces:
        return Compound(children=[])
    if fuse:
        try:
            return reduce(add, pieces)
        except Exception:
            pass
    return Compound(children=pieces)


def place_front(shape, *, x: float, y: float, z: float = 0.0):
    """Place local text on a front face at Y=``y``; local +z extrudes toward -Y."""
    return _place(shape, (x, y, z), *_FRONT)


def place_rear(shape, *, x: float, y: float, z: float = 0.0):
    """Place local text on a rear face at Y=``y``; local +u runs toward -X."""
    return _place(shape, (x, y, z), *_REAR)


def _rsl_icon_local(
    *,
    height: float,
    origin_u: float,
    origin_z: float,
    thickness: float,
    stroke: float,
    fuse: bool,
):
    unit = height / 6.0
    u0 = origin_u
    pieces: list = []
    # Badge outline: 4 x 6 unit rounded rectangle.
    outline = [
        (u0 + 0.25 * unit, 0.0),
        (u0 + 3.75 * unit, 0.0),
        (u0 + 4.0 * unit, 0.25 * unit),
        (u0 + 4.0 * unit, 5.75 * unit),
        (u0 + 3.75 * unit, 6.0 * unit),
        (u0 + 0.25 * unit, 6.0 * unit),
        (u0, 5.75 * unit),
        (u0, 0.25 * unit),
    ]
    for a, b in zip(outline, outline[1:] + outline[:1]):
        dx, dz = b[0] - a[0], b[1] - a[1]
        length = (dx * dx + dz * dz) ** 0.5
        if length < 1e-9:
            continue
        ux, uz = dx / length, dz / length
        nx, nz = -uz * stroke / 2.0, ux * stroke / 2.0
        ex, ez = ux * stroke / 2.0, uz * stroke / 2.0
        pts = [
            (a[0] - ex + nx, origin_z + a[1] - ez + nz),
            (b[0] + ex + nx, origin_z + b[1] + ez + nz),
            (b[0] + ex - nx, origin_z + b[1] + ez - nz),
            (a[0] - ex - nx, origin_z + a[1] - ez - nz),
        ]
        face = make_face(Polyline(*pts, close=True))
        pieces.append(extrude(face, amount=thickness))
    # RSL letters inside the badge.
    pieces.extend(
        _text_local(
            "RSL",
            height=2.5 * unit,
            origin_u=u0 + 0.48 * unit,
            origin_z=origin_z + 1.75 * unit,
            thickness=thickness,
            italic=0.0,
            spacing=0.3,
            stroke=0.55 * unit,
            fuse=False,
        )
    )
    # Flared speaker wedge.
    wedge = [
        (u0 + 4.5 * unit, origin_z + 2.1 * unit),
        (u0 + 10.5 * unit, origin_z + 0.0),
        (u0 + 10.5 * unit, origin_z + 6.0 * unit),
        (u0 + 4.5 * unit, origin_z + 3.9 * unit),
    ]
    face = make_face(Polyline(*wedge, close=True))
    pieces.append(extrude(face, amount=thickness))
    if fuse:
        try:
            return reduce(add, pieces)
        except Exception:
            pass
    return pieces


def rsl_icon(
    *,
    height: float,
    origin_u: float = 0.0,
    origin_z: float = 0.0,
    thickness: float = 0.3,
    stroke: float | None = None,
    fuse: bool = True,
):
    """Local raised RSL speaker icon (badge + letters + wedge), ~2.5 x height wide."""
    pieces = _rsl_icon_local(
        height=height,
        origin_u=origin_u,
        origin_z=origin_z,
        thickness=thickness,
        stroke=stroke if stroke is not None else 0.13 * height,
        fuse=fuse,
    )
    if isinstance(pieces, list):
        return Compound(children=pieces)
    return pieces


__all__ = [
    "place_front",
    "place_rear",
    "rsl_icon",
    "text_solid",
    "text_width",
]
