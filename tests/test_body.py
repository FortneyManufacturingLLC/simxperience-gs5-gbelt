# SPDX-License-Identifier: GPL-3.0-only
"""Geometry, assembly, BOM and datum tests for the GS-5 G-Seat and G-Belt."""
from __future__ import annotations

import math

import pytest

from simxperience_gs5_gbelt import body as B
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
    assert GS5.back_right and GS5.back_up and GS5.back_normal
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
    assert GS5.centreline_hole_dia_mm == 8.0
    assert GS5.base_beam_bottom_z_mm == 71.5 and GS5.base_beam_top_z_mm == 151.8
    assert GS5.bracket_plate_inner_x_mm == pytest.approx(162.1)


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
    assert len(gs5_instances) == 64
    assert len({inst.part_key for inst in gs5_instances}) == 20


def test_gs5_shell_is_one_valid_solid_with_exact_envelope():
    shell = B.build_gs5_shell(GS5)
    bb = shell.bounding_box()
    assert shell.is_valid and len(shell.solids()) == 1 and shell.volume > 40_000_000
    assert bb.min.X == pytest.approx(-327.25, abs=0.02)
    assert bb.max.X == pytest.approx(327.25, abs=0.02)
    assert bb.max.Z == pytest.approx(1002.0, abs=0.02)
    assert bb.min.Z == pytest.approx(94.0, abs=1.0)
    assert bb.min.Y == pytest.approx(0.0, abs=0.05)


def test_gs5_rear_bracket_plates_and_plane_geometry():
    right = B.build_gs5_rear_bracket(GS5, "right")
    left = B.build_gs5_rear_bracket(GS5, "left")
    for plate in (right, left):
        assert plate.is_valid and len(plate.solids()) == 1 and plate.volume > 200_000
    rbb, lbb = right.bounding_box(), left.bounding_box()
    assert rbb.min.X == pytest.approx(162.1) and rbb.max.X == pytest.approx(230.0)
    assert lbb.min.X == pytest.approx(-230.0) and lbb.max.X == pytest.approx(-162.1)
    assert rbb.max.Z == pytest.approx(GS5.rear_bracket_top_z_mm, abs=0.1)
    assert GS5.bracket_top_v_mm - GS5.bracket_bottom_v_mm == pytest.approx(458.4)
    assert GS5.rear_shell_width_mm / 2.0 - rbb.min.X == pytest.approx(48.3)
    # base crossmember and pedestals honour the 71.5 and 151.8 mm front-view callouts
    beam = B.build_gs5_base_beam(GS5)
    bbb = beam.bounding_box()
    assert bbb.min.Z == pytest.approx(71.5, abs=0.02) and bbb.max.Z == pytest.approx(151.8, abs=0.02)
    assert B.build_gs5_pedestal(GS5, 170.0).bounding_box().max.Z == pytest.approx(71.5, abs=0.02)
    main = GS5.main_hole_world()
    secondary = GS5.secondary_hole_world()
    assert set(main) == {"lower_left", "lower_right", "upper_left", "upper_right"}
    # world X pitch is exact, and the patterns live on the reclined back plane
    assert main["upper_right"][0] - main["upper_left"][0] == pytest.approx(345.0)
    assert secondary["upper_right"][0] - secondary["upper_left"][0] == pytest.approx(355.6)
    assert main["lower_left"][1] < main["upper_left"][1]  # top holes are further rearward
    # in-plane spacing is the published 270 / 252.4 mm
    for name, plane, pitch in (
        ("main", GS5.main_hole_rows_v_mm, 270.0),
        ("secondary", GS5.secondary_hole_rows_v_mm, 252.4),
    ):
        assert plane[1] - plane[0] == pytest.approx(pitch)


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
    # end caps add 2 mm each side; screw caps and feet add 3.05 mm top and bottom
    cap_r = B.build_gbelt_endcap(GBELT, 1)
    cap_l = B.build_gbelt_endcap(GBELT, -1)
    assert cap_r.bounding_box().max.X == pytest.approx(214.5, abs=0.02)
    assert cap_l.bounding_box().min.X == pytest.approx(-214.5, abs=0.02)
    top = B.build_gbelt_top_screw(GBELT, 0)
    foot = B.build_gbelt_foot(GBELT, 158)
    assert top.bounding_box().max.Z == pytest.approx(75.55, abs=0.02)
    assert foot.bounding_box().min.Z == pytest.approx(-75.55, abs=0.02)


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
    assert len(gs5) == 64 and len(gb) == 41 and len(combined_instances) == 105
    device = [inst for inst in gb if not _is_gbelt_tail(inst)]
    mn, mx = _bounds(device)
    assert mn == pytest.approx([-214.5, 608.0, 821.9 - 75.55], abs=0.05)
    assert mx == pytest.approx([214.5, 712.4, 821.9 + 75.55], abs=0.05)
    all_mn, all_mx = _bounds(combined_instances)
    assert all_mn == pytest.approx([-327.25, 0.0, 0.0], abs=0.05)
    assert all_mx == pytest.approx([327.25, 712.4, 1002.0], abs=0.05)
    # G-Belt headrest hole world positions equal the GS-5 middle + lowest pad holes
    lower, middle, _ = GS5.gbelt_mount_hole_z_mm
    y = GS5.gbelt_mount_plane_y_mm
    assert (y, GS5.combined_offset_mm[2] + GBELT.headrest_hole_z_mm[0]) == pytest.approx((y, lower))
    assert (y, GS5.combined_offset_mm[2] + GBELT.headrest_hole_z_mm[1]) == pytest.approx((y, middle))


def test_assembly_variants_return_expected_instances(gs5_instances, gbelt_instances, combined_instances):
    assert all(not inst.part_key.startswith("gbelt-") for inst in gs5_instances)
    assert all(inst.part_key.startswith("gbelt-") for inst in gbelt_instances)
    assert all(not inst.part_key.startswith("gbelt-") for inst in combined_instances if not inst.name.endswith("-combined"))
    assert len(gbelt_instances) == 41
    assert sum(1 for inst in gbelt_instances if inst.group != "gbelt_belts") == 35
    assert len(build_instances(assembly="gbelt", include_belts=False)) == 35
    assert len(combined_instances) == 105
    assert sum(1 for inst in combined_instances if inst.group != "gbelt_belts") == 99
    with pytest.raises(ValueError):
        build_instances(assembly="bogus")


def test_unique_parts_cover_every_part_key_and_bom(gs5_instances, gbelt_instances, combined_instances, unique_parts):
    parts = unique_parts
    assert set(parts) == set(PART_NAMES) and len(parts) == 37
    for key, part in parts.items():
        assert part.volume > 0, key
        assert len(part.solids()) >= 1, key
    assert len([k for k in parts if not k.startswith("gbelt-belt")]) == 34
    no_belts = [inst for inst in combined_instances if inst.group != "gbelt_belts"]
    rows = {row["part_key"]: row["qty"] for row in bom_from_instances(no_belts)}
    assert len(rows) == 34
    assert rows["gs5-mount-pad"] == 1
    assert rows["gs5-rear-bracket-left"] == 1 and rows["gs5-rear-bracket-right"] == 1
    assert rows["gs5-pedestal"] == 2 and rows["gs5-gusset"] == 2 and rows["gs5-base-beam"] == 1
    assert rows["gs5-back-panel"] == 2 and rows["gs5-panel-boss"] == 2 and rows["gs5-back-panel-screw"] == 20
    assert rows["gs5-seat-panel"] == 2 and rows["gs5-seat-panel-screw"] == 8
    assert rows["gs5-drive-upper"] == 2 and rows["gs5-drive-lower"] == 2 and rows["gs5-drive-seat"] == 2
    assert rows["gs5-fan"] == 2 and rows["gs5-module-badge"] == 4 and rows["gs5-cable"] == 4 and rows["gs5-connector"] == 4
    assert rows["gbelt-hood"] == 1 and rows["gbelt-endcap-left"] == 1 and rows["gbelt-endcap-right"] == 1
    assert rows["gbelt-foot"] == 4 and rows["gbelt-logo-screw"] == 4 and rows["gbelt-bay-roller"] == 4
    assert rows["gbelt-top-screw"] == 3 and rows["gbelt-tall-fastener"] == 8
    assert "gbelt-belt" not in rows
    with_belts = {row["part_key"]: row["qty"] for row in bom_from_instances(combined_instances)}
    assert set(with_belts) == set(PART_NAMES) and len(with_belts) == 37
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
    assert mapping["gs5_shell"] == ["gs5-shell"]
    assert "gbelt-belt" in mapping["gbelt_belts"] and "gbelt-belt-pad" not in mapping["gs5_drive"]
    assert "gbelt-logo-gbelt" in mapping["gbelt_logo"]
    assert "gs5-drive-upper" in mapping["gs5_drive"] and "gs5-rear-bracket-left" in mapping["gs5_mount"]
    for inst in build_gs5_instances() + build_gbelt_instances():
        assert inst.group in mapping
        assert inst.part_key in mapping[inst.group]
        assert inst.part_key in PART_NAMES
        assert inst.body.volume > 0
        assert len(inst.body.solids()) >= 1
    parts = build_unique_parts()
    assert 300_000 < parts["gs5-back-panel"].volume < 150 * 450 * 5
    assert 200_000 < parts["gs5-seat-panel"].volume < 150 * 320 * 5
    assert 15_000 < parts["gs5-panel-boss"].volume < 25_000
