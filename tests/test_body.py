# SPDX-License-Identifier: GPL-3.0-only
"""Geometry, assembly, BOM and datum tests for the GS-5 G-Seat and G-Belt."""
from __future__ import annotations

import pytest

from simxperience_gs5_gbelt import body as B
from simxperience_gs5_gbelt import gs5_body as G5
from simxperience_gs5_gbelt.model import (
    NODES,
    NODE_ORDER,
    PART_NAMES,
    bom_from_instances,
    build_gbelt_instances,
    build_gs5_instances,
    build_instances,
    build_unique_parts,
    node_part_keys,
)
from simxperience_gs5_gbelt.params import GBELT, GS5


def _bounds(instances, predicate=lambda inst: True):
    chosen = [inst for inst in instances if predicate(inst)]
    boxes = []
    for inst in chosen:
        bb = inst.body.bounding_box()
        boxes.append(((bb.min.X, bb.min.Y, bb.min.Z), (bb.max.X, bb.max.Y, bb.max.Z)))
    return (
        [min(b[0][i] for b in boxes) for i in range(3)],
        [max(b[1][i] for b in boxes) for i in range(3)],
    )


def _is_gbelt_tail(inst):
    return inst.part_key in {"gbelt-belt", "gbelt-belt-pad", "gbelt-belt-tip", "gbelt-cable"}


def test_published_dimension_constants():
    # GS-5 sheet SX-GS5-ASM.A (sheet 6 of 6)
    assert (GS5.width_max_mm, GS5.depth_mm, GS5.height_mm) == (654.5, 667.0, 1002.0)
    assert GS5.lower_shell_width_mm == 480.2
    assert GS5.rear_shell_width_mm == 420.8
    assert (GS5.mount_hole_pitch_x_mm, GS5.mount_hole_pitch_v_mm, GS5.mount_hole_dia_mm) == (345.0, 270.0, 9.0)
    assert (GS5.secondary_hole_pitch_x_mm, GS5.secondary_hole_pitch_v_mm) == (355.6, 252.4)
    assert (GS5.bracket_top_gap_mm, GS5.rear_bracket_length_mm) == (82.9, 458.4)
    assert GS5.floor_bracket_top_z_mm == 71.5
    assert GS5.pan_front_lower_z_mm == 151.8
    assert GS5.bracket_plate_inner_x_mm == pytest.approx(162.1)
    assert GS5.centreline_hole_dia_mm == 8.0
    # G-Belt sheet SX-SBT ASM.F (sheet 9 of 10)
    assert (GBELT.width_mm, GBELT.depth_mm, GBELT.height_mm) == (429.0, 104.4, 151.1)
    assert (GBELT.core_width_mm, GBELT.endcap_thickness_mm) == (425.0, 2.0)
    assert GBELT.housing_height_mm == pytest.approx(145.0)
    assert GBELT.side_hole_y_mm == 39.2
    assert GBELT.side_hole_pitch_z_mm == 111.8
    assert GBELT.side_hole_lower_above_bottom_mm == 16.6
    assert GBELT.headrest_hole_pitch_mm == 100.6
    assert GBELT.headrest_lower_above_bottom_mm == 18.4
    assert GBELT.bay_center_z_mm == pytest.approx(-17.6)
    assert GBELT.bay_centers_x_mm == (-80.0, 80.0)
    assert (GBELT.bay_width_mm, GBELT.bay_height_mm) == (78.7, 45.7)
    assert GBELT.cable_y_mm == 42.6
    assert GBELT.cable_exit_outer_span_mm == pytest.approx(51.2)


def test_gs5_origin_to_floor_and_gbelt_centreline_datums():
    lower, middle, upper = GS5.gbelt_mount_hole_z_mm
    assert GS5.belt_centreline_z_mm - lower == pytest.approx(36.5)
    assert lower == pytest.approx(767.8) and middle == pytest.approx(868.4) and upper == pytest.approx(919.2)
    assert middle - lower == pytest.approx(100.6)
    assert upper - middle == pytest.approx(50.8)
    assert GS5.gbelt_mount_center_z_mm == pytest.approx(818.1)
    assert GS5.combined_offset_mm == pytest.approx((0.0, 608.0, 821.9))
    # G-Belt headrest holes: lower 18.4 above the -72.5 housing bottom, pair centred at -3.8
    assert GBELT.headrest_hole_z_mm == pytest.approx((-54.1, 46.5))
    assert GBELT.headrest_hole_pair_center_z_mm == pytest.approx(-3.8)
    assert GS5.combined_offset_mm == pytest.approx((0.0, 608.0, 818.1 - GBELT.headrest_hole_pair_center_z_mm))
    assert GBELT.belt_exit_local_z_mm - GBELT.bay_center_z_mm == pytest.approx(0.0)


def test_gs5_assembly_envelope_is_published_654_5_x_667_x_1002(gs5_instances):
    mn, mx = _bounds(gs5_instances)
    assert mn == pytest.approx([-327.25, 0.0, 0.0], abs=0.05)
    assert mx == pytest.approx([327.25, 667.0, 1002.0], abs=0.05)
    assert len(gs5_instances) == 90
    assert len({inst.part_key for inst in gs5_instances}) == 25
    # 667 mm overall depth comes from the upper rear drive module, not from the floor bracket
    floor = next(i for i in gs5_instances if i.part_key == "gs5-floor-bracket")
    assert floor.body.bounding_box().max.Y == pytest.approx(544.0, abs=0.05)
    top_mods = [i for i in gs5_instances if i.part_key in ("gs5-drive-upper", "gs5-fan")]
    assert max(i.body.bounding_box().max.Y for i in top_mods) == pytest.approx(667.0, abs=0.05)
    # the module boxes themselves sit slightly forward of the fan guard ring
    boxes = [i for i in gs5_instances if i.part_key == "gs5-drive-upper"]
    assert max(i.body.bounding_box().max.Y for i in boxes) == pytest.approx(666.17, abs=0.05)


def test_gs5_sheet_aluminium_seat_parts():
    # centre back sheet is 420.8 mm wide and one thin valid solid
    back = G5.build_gs5_back_shell(GS5)
    bb = back.bounding_box()
    assert back.is_valid and len(back.solids()) == 1
    assert bb.max.X - bb.min.X == pytest.approx(420.8, abs=0.03)
    assert bb.max.X == pytest.approx(210.4, abs=0.03) and bb.min.X == pytest.approx(-210.4, abs=0.03)
    assert bb.max.Z == pytest.approx(852.0, abs=0.5) and bb.min.Y > 340.0
    # separate headrest sheet reaches 1002 mm
    head = G5.build_gs5_headrest(GS5)
    hbb = head.bounding_box()
    assert head.is_valid and len(head.solids()) == 1
    assert hbb.max.Z == pytest.approx(1002.0, abs=0.03)
    assert hbb.min.Z == pytest.approx(836.0, abs=2.0)
    # folded pan: leading edge at Y = 0, Z = 151.8; floor at Z = 96.5; hollow thin skin
    pan = G5.build_gs5_seat_pan(GS5)
    pbb = pan.bounding_box()
    assert pan.is_valid and len(pan.solids()) == 1
    assert pbb.min.Y == pytest.approx(0.0, abs=0.02)
    assert pbb.max.X - pbb.min.X == pytest.approx(425.0, abs=0.03)
    assert pbb.min.Z == pytest.approx(96.5, abs=0.2) and pbb.max.Z == pytest.approx(277.5, abs=0.3)
    assert 800_000 < pan.volume < 1_200_000  # hollow skins, not a solid block
    # every sheet piece is a thin valid solid: bolsters, both wing segments, trims, spine
    for side in (1, -1):
        bol = G5.build_gs5_side_bolster(GS5, side)
        assert bol.is_valid and len(bol.solids()) == 1 and bol.volume > 150_000
        assert bol.bounding_box().max.X - bol.bounding_box().min.X == pytest.approx(3.0, abs=0.02)
        inner = G5.build_gs5_wing(GS5, side, "inner")
        outer = G5.build_gs5_wing(GS5, side, "outer")
        assert inner.is_valid and outer.is_valid and inner.volume > 0 and outer.volume > 0
    wings = [G5.build_gs5_wing(GS5, s, seg) for s in (1, -1) for seg in ("inner", "outer")]
    wmn, wmx = _bounds([type("I", (), {"body": w}) for w in wings])
    assert wmn[0] == pytest.approx(-327.25, abs=0.15) and wmx[0] == pytest.approx(327.25, abs=0.15)
    spine = G5.build_gs5_spine(GS5)
    assert spine.is_valid and spine.bounding_box().max.X == pytest.approx(32.0, abs=0.02)
    assert 70_000 < spine.volume < 200_000  # 3 mm sheet overlay
    trims = [G5.build_gs5_harness_trim(GS5, s) for s in (-1, 1)]
    assert all(t.is_valid and t.volume > 20_000 for t in trims)
    # sheet bolts: 6 headrest + 6 per side bolster + 3 per wing root
    bolts = G5.build_gs5_sheet_bolts(GS5)
    assert len(bolts) == 24
    assert {name.split("-")[0] for name, _ in bolts} == {"headrest", "bolster", "wing"}


def test_gs5_floor_and_front_mounts():
    floor = G5.build_gs5_floor_bracket(GS5)
    fb = floor.bounding_box()
    assert floor.is_valid and len(floor.solids()) == 1 and 500_000 < floor.volume < 800_000
    assert fb.min.X == pytest.approx(-154.0, abs=0.02) and fb.max.X == pytest.approx(154.0, abs=0.02)
    assert fb.min.Y == pytest.approx(85.0, abs=0.02) and fb.max.Y == pytest.approx(544.0, abs=0.02)
    assert fb.min.Z == pytest.approx(0.0, abs=0.02) and fb.max.Z == pytest.approx(71.5, abs=0.02)
    # three long slots per upright wall (through-cut: probe open at slot centres)
    for zc in (19.0, 31.0, 43.0):
        for xw in (-152.0, 152.0):
            from simxperience_gs5_gbelt.fit import _open, _solid
            assert _open(floor, (xw, 244.5, zc))
            assert _solid(floor, (xw, 200.0, zc + 7.0))
            assert _solid(floor, (xw, 200.0, zc - 4.0))
    for side in (1, -1):
        br = G5.build_gs5_front_bracket(GS5, side)
        bb = br.bounding_box()
        assert br.is_valid and len(br.solids()) == 1
        assert bb.max.Z == pytest.approx(71.5, abs=0.02)
        assert bb.max.X if side > 0 else -bb.min.X == pytest.approx(231.0, abs=0.02)
        assert bb.min.X if side > 0 else -bb.max.X == pytest.approx(123.0, abs=1.0)
    # no old skid/gusset/base-beam parts remain
    keys = {i.part_key for i in build_gs5_instances()}
    assert not ({"gs5-shell", "gs5-floor-skid", "gs5-base-beam", "gs5-pedestal", "gs5-gusset", "gs5-panel-boss"} & keys)


def test_gs5_rear_bracket_plates_and_plane_geometry():
    right = G5.build_gs5_rear_bracket(GS5, "right")
    left = G5.build_gs5_rear_bracket(GS5, "left")
    for plate in (right, left):
        assert plate.is_valid and len(plate.solids()) == 1 and plate.volume > 200_000
    rbb, lbb = right.bounding_box(), left.bounding_box()
    assert rbb.min.X == pytest.approx(162.1) and rbb.max.X == pytest.approx(230.0)
    assert lbb.min.X == pytest.approx(-230.0) and lbb.max.X == pytest.approx(-162.1)
    assert rbb.max.Z == pytest.approx(GS5.rear_bracket_top_z_mm, abs=0.1)
    assert GS5.bracket_top_v_mm - GS5.bracket_bottom_v_mm == pytest.approx(458.4)
    assert GS5.rear_shell_width_mm / 2.0 - rbb.min.X == pytest.approx(48.3)
    main = GS5.main_hole_world()
    secondary = GS5.secondary_hole_world()
    assert set(main) == {"lower_left", "lower_right", "upper_left", "upper_right"}
    assert main["upper_right"][0] - main["upper_left"][0] == pytest.approx(345.0)
    assert secondary["upper_right"][0] - secondary["upper_left"][0] == pytest.approx(355.6)
    assert main["lower_left"][1] < main["upper_left"][1]
    assert GS5.main_hole_rows_v_mm[1] - GS5.main_hole_rows_v_mm[0] == pytest.approx(270.0)
    assert GS5.secondary_hole_rows_v_mm[1] - GS5.secondary_hole_rows_v_mm[0] == pytest.approx(252.4)


def test_gbelt_device_envelope_and_shell_dimensions(gbelt_instances):
    device = [inst for inst in gbelt_instances if not _is_gbelt_tail(inst)]
    mn, mx = _bounds(device)
    assert mn == pytest.approx([-214.5, 0.0, -75.55], abs=0.03)
    assert mx == pytest.approx([214.5, 104.4, 75.55], abs=0.03)
    hood = B.build_gbelt_hood(GBELT)
    hb = hood.bounding_box()
    assert hood.is_valid and len(hood.solids()) == 1
    assert hb.max.X - hb.min.X == pytest.approx(425.0, abs=0.02)
    assert hb.max.Z - hb.min.Z == pytest.approx(145.0, abs=0.02)
    assert hb.max.Y == pytest.approx(GBELT.front_face_y_mm, abs=0.02)
    assert hb.min.Y == pytest.approx(0.0, abs=0.02)
    cap_r = B.build_gbelt_endcap(GBELT, 1)
    cap_l = B.build_gbelt_endcap(GBELT, -1)
    assert cap_r.bounding_box().max.X == pytest.approx(214.5, abs=0.02)
    assert cap_l.bounding_box().min.X == pytest.approx(-214.5, abs=0.02)
    assert B.build_gbelt_top_screw(GBELT, 0).bounding_box().max.Z == pytest.approx(75.55, abs=0.02)
    assert B.build_gbelt_foot(GBELT, 158).bounding_box().min.Z == pytest.approx(-75.55, abs=0.02)


def test_gbelt_side_holes_and_headrest_holes_datums():
    zl, zh = GBELT.side_hole_z_mm
    assert (zl, zh) == pytest.approx((-55.9, 55.9))
    assert zh - zl == pytest.approx(111.8)
    assert zl - (-GBELT.housing_half_height_mm) == pytest.approx(16.6)
    pts = GBELT.side_hole_positions
    assert len(pts) == 4
    assert {p[0] for p in pts} == {-214.5, 214.5}
    assert all(p[1] == pytest.approx(39.2) for p in pts)
    assert GBELT.headrest_hole_z_mm == pytest.approx((-54.1, 46.5))
    assert GBELT.headrest_hole_z_mm[1] - GBELT.headrest_hole_z_mm[0] == pytest.approx(100.6)
    assert GBELT.headrest_hole_z_mm[0] + GBELT.housing_half_height_mm == pytest.approx(18.4)
    assert GBELT.headrest_hole_positions[0] == pytest.approx((0.0, 0.0, -54.1))
    assert GBELT.headrest_hole_positions[1] == pytest.approx((0.0, 0.0, 46.5))


def test_gbelt_logo_wordmarks_and_belt_tails(gbelt_instances):
    def one(key):
        return next(inst.body for inst in gbelt_instances if inst.part_key == key)

    logo = one("gbelt-logo-gbelt").bounding_box()
    word = one("gbelt-logo-simxperience").bounding_box()
    plate = one("gbelt-logo-plate").bounding_box()
    assert logo.max.Y == pytest.approx(104.4, abs=0.02)
    assert word.max.Y <= 104.4 and word.min.Y >= GBELT.front_face_y_mm - 0.02
    assert plate.min.Y == pytest.approx(GBELT.front_face_y_mm, abs=0.02)
    assert plate.max.Y == pytest.approx(GBELT.front_face_y_mm + GBELT.logo_plate_thickness_mm, abs=0.02)
    belts = [inst for inst in gbelt_instances if inst.part_key == "gbelt-belt"]
    assert len(belts) == 2
    for belt in belts:
        bb = belt.body.bounding_box()
        assert bb.max.X - bb.min.X == pytest.approx(72.0, abs=0.02)
        assert bb.min.Z == pytest.approx(-328.0, abs=0.05)
    assert GBELT.belt_width_mm <= GBELT.max_belt_width_mm == 75.0


def test_combined_assembly_places_gbelt_on_gs5_rear_pad(combined_instances):
    gs5 = [inst for inst in combined_instances if not inst.part_key.startswith("gbelt-")]
    gb = [inst for inst in combined_instances if inst.part_key.startswith("gbelt-")]
    assert len(gs5) == 90 and len(gb) == 41 and len(combined_instances) == 131
    device = [inst for inst in gb if not _is_gbelt_tail(inst)]
    mn, mx = _bounds(device)
    assert mn == pytest.approx([-214.5, 608.0, 821.9 - 75.55], abs=0.05)
    assert mx == pytest.approx([214.5, 712.4, 821.9 + 75.55], abs=0.05)
    all_mn, all_mx = _bounds(combined_instances)
    assert all_mn == pytest.approx([-327.25, 0.0, 0.0], abs=0.05)
    assert all_mx == pytest.approx([327.25, 712.4, 1002.0], abs=0.05)
    lower, middle, _ = GS5.gbelt_mount_hole_z_mm
    y = GS5.gbelt_mount_plane_y_mm
    assert (y, GS5.combined_offset_mm[2] + GBELT.headrest_hole_z_mm[0]) == pytest.approx((y, lower))
    assert (y, GS5.combined_offset_mm[2] + GBELT.headrest_hole_z_mm[1]) == pytest.approx((y, middle))


def test_assembly_variants_return_expected_instances(gs5_instances, gbelt_instances, combined_instances):
    assert all(not inst.part_key.startswith("gbelt-") for inst in gs5_instances)
    assert all(inst.part_key.startswith("gbelt-") for inst in gbelt_instances)
    assert len(gbelt_instances) == 41
    assert sum(1 for inst in gbelt_instances if inst.group != "gbelt_belts") == 35
    assert len(build_instances(assembly="gbelt", include_belts=False)) == 35
    assert len(combined_instances) == 131
    assert sum(1 for inst in combined_instances if inst.group != "gbelt_belts") == 125
    with pytest.raises(ValueError):
        build_instances(assembly="bogus")


def test_unique_parts_cover_every_part_key_and_bom(gs5_instances, gbelt_instances, combined_instances, unique_parts):
    parts = unique_parts
    assert set(parts) == set(PART_NAMES) and len(parts) == 42
    for key, part in parts.items():
        assert part.volume > 0, key
        assert len(part.solids()) >= 1, key
    assert len([k for k in parts if not k.startswith("gbelt-belt")]) == 39
    no_belts = [inst for inst in combined_instances if inst.group != "gbelt_belts"]
    rows = {row["part_key"]: row["qty"] for row in bom_from_instances(no_belts)}
    assert len(rows) == 39
    assert rows["gs5-mount-pad"] == 1
    assert rows["gs5-rear-bracket-left"] == 1 and rows["gs5-rear-bracket-right"] == 1
    assert rows["gs5-floor-bracket"] == 1 and rows["gs5-front-bracket"] == 2
    assert rows["gs5-back-shell"] == 1 and rows["gs5-headrest"] == 1 and rows["gs5-spine"] == 1 and rows["gs5-seat-pan"] == 1
    assert rows["gs5-side-bolster"] == 2 and rows["gs5-wing-inner"] == 2 and rows["gs5-wing-outer"] == 2
    assert rows["gs5-harness-trim"] == 2 and rows["gs5-sheet-bolt"] == 24
    assert rows["gs5-back-panel"] == 2 and rows["gs5-back-panel-screw"] == 12
    assert rows["gs5-seat-panel"] == 2 and rows["gs5-seat-panel-screw"] == 12
    assert rows["gs5-drive-upper"] == 2 and rows["gs5-drive-lower"] == 2 and rows["gs5-drive-seat"] == 2
    assert rows["gs5-fan"] == 2 and rows["gs5-module-badge"] == 4 and rows["gs5-cable"] == 4 and rows["gs5-connector"] == 4
    assert rows["gbelt-hood"] == 1 and rows["gbelt-endcap-left"] == 1 and rows["gbelt-endcap-right"] == 1
    assert rows["gbelt-foot"] == 4 and rows["gbelt-logo-screw"] == 4 and rows["gbelt-bay-roller"] == 4
    assert rows["gbelt-top-screw"] == 3 and rows["gbelt-tall-fastener"] == 8
    assert "gbelt-belt" not in rows
    with_belts = {row["part_key"]: row["qty"] for row in bom_from_instances(combined_instances)}
    assert set(with_belts) == set(PART_NAMES) and len(with_belts) == 42
    assert with_belts["gbelt-belt"] == 2 and with_belts["gbelt-belt-pad"] == 2 and with_belts["gbelt-belt-tip"] == 2
    assert [row["part_key"] for row in bom_from_instances(gs5_instances)] == sorted(k for k in PART_NAMES if k.startswith("gs5-"))
    assert {row["part_key"] for row in bom_from_instances(gbelt_instances) if row["group"] != "gbelt_belts"} == {
        k for k in PART_NAMES if k.startswith("gbelt-") and not k.startswith("gbelt-belt")
    }


def test_nodes_cover_all_part_keys_and_group_names():
    mapping = node_part_keys()
    assert set(mapping) == set(NODES) == set(NODE_ORDER)
    assert len(mapping) == 8
    flat = {key for keys in mapping.values() for key in keys}
    assert flat == set(PART_NAMES)
    assert "gs5-back-shell" in mapping["gs5_shell"] and "gs5-wing-outer" in mapping["gs5_shell"]
    assert "gbelt-belt" in mapping["gbelt_belts"] and "gbelt-belt-pad" not in mapping["gs5_drive"]
    assert "gbelt-logo-gbelt" in mapping["gbelt_logo"]
    assert "gs5-drive-upper" in mapping["gs5_drive"] and "gs5-rear-bracket-left" in mapping["gs5_mount"]
    assert "gs5-floor-bracket" in mapping["gs5_mount"] and "gs5-front-bracket" in mapping["gs5_mount"]
    for inst in build_gs5_instances() + build_gbelt_instances():
        assert inst.group in mapping
        assert inst.part_key in mapping[inst.group]
        assert inst.part_key in PART_NAMES
        assert inst.body.volume > 0
        assert len(inst.body.solids()) >= 1
        assert inst.body.is_valid, inst.name
