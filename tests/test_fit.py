# SPDX-License-Identifier: GPL-3.0-only
"""Published-spec, envelope and combined-mount checks for the GS-5 and G-Belt."""
from __future__ import annotations

from simxperience_gs5_gbelt.fit import check_gs5_gbelt, envelopes
from simxperience_gs5_gbelt.params import GBELT, GS5

EXPECTED_CHECKS = {
    "gs5_published_envelope_654.5x667x1002",
    "gs5_sheet_shell_420.8_back_654.5_wings_1002",
    "gs5_rear_420.8_and_48.3_inset",
    "gs5_mounting_holes_4x9_345x270",
    "gs5_secondary_holes_355.6x252.4",
    "gs5_bracket_458.4_long_top_at_717.1",
    "gs5_brackets_71.5_and_pan_nose_151.8",
    "gs5_centreline_holes_50.8_100.6_36.5",
    "gs5_four_pressure_panels",
    "gs5_drive_modules_and_cables",
    "gbelt_published_envelope_429x104.4x151.1",
    "gbelt_425_cover_429_overall_2mm_recess",
    "gbelt_side_holes_4xM6_39.2_111.8",
    "gbelt_headrest_holes_2xM6_100.6_18.4",
    "gbelt_belt_exits_54.9_above_bottom",
    "gbelt_optional_belt_tails_within_75mm_limit",
    "gbelt_cable_exits_51.2_wide_42.6_from_face",
    "gbelt_logo_depth_stackup_to_104.4",
    "combined_gbelt_on_gs5_alignment_and_overall",
    "assembly_counts_131_instances_42_parts",
    "drawing_callout_register_35_of_35",
    "published_product_specs_recorded",
}


def test_all_fit_checks_pass(fit_report):
    failed = [c for c in fit_report.checks if not c.ok]
    assert fit_report.ok, failed
    assert {c.name for c in fit_report.checks} == EXPECTED_CHECKS
    assert len(fit_report.checks) == 22


def test_report_to_dict_shape(fit_report):
    payload = fit_report.to_dict()
    assert payload["case"] == "simxperience-gs5-gbelt"
    assert payload["ok"] is True
    assert len(payload["checks"]) == 22
    assert all(c["ok"] and c["detail"] for c in payload["checks"])
    assert set(payload["envelopes_mm"]) >= {
        "gs5_overall",
        "gbelt_device_local",
        "gbelt_device_combined",
        "combined_overall",
        "gs5_mount_holes_world",
        "gs5_secondary_holes_world",
    }
    callouts = payload["datums_mm"]["drawing_callouts"]
    assert callouts["ok"] is True and callouts["count"] == 35 and callouts["failed"] == []
    assert {k: len(v) for k, v in callouts["groups"].items()} == {
        "gs5_sheet": 15,
        "gbelt_sheet": 16,
        "drill_template": 4,
    }


def test_envelopes_are_exact_published_boxes():
    env = envelopes(GS5, GBELT)
    assert env["gs5_overall"] == {"min": [-327.25, 0.0, 0.0], "max": [327.25, 667.0, 1002.0]}
    assert env["gbelt_device_local"] == {"min": [-214.5, 0.0, -75.55], "max": [214.5, 104.4, 75.55]}
    assert env["gbelt_device_combined"] == {"min": [-214.5, 608.0, 746.35], "max": [214.5, 712.4, 897.45]}
    assert env["combined_overall"] == {"min": [-327.25, 0.0, 0.0], "max": [327.25, 712.4, 1002.0]}
    assert env["gs5_floor_bracket"] == {"min": [-152.0, 85.0, 0.0], "max": [152.0, 544.0, 71.5]}
    assert env["gs5_front_bracket"] == {"min": [117.0, 88.0, 3.5], "max": [237.0, 198.0, 71.5]}
    assert env["gs5_gbelt_mount_pad"] == {"min": [-48.0, 580.0, 733.0], "max": [48.0, 608.0, 950.0]}
    assert env["gs5_seat_panel"] == {"min": [16.0, 35.0, 277.0], "max": [166.0, 355.0, 282.0]}
    assert env["gs5_back_panel"] == {"min": [-184.0, 354.2, 313.2], "max": [-34.0, 512.8, 737.8]}
    assert env["gbelt_tails_local"] == {"min": [-136.0, 42.6, -328.0], "max": [136.0, 104.4, -38.0]}
    assert env["gbelt_tails_combined"] == {"min": [-136.0, 650.6, 493.9], "max": [136.0, 712.4, 783.9]}
    assert env["gbelt_mount_offset_mm"] == [0.0, 608.0, 821.9]
    assert env["gbelt_side_holes_local"] == [
        [-214.5, 39.2, -55.9],
        [-214.5, 39.2, 55.9],
        [214.5, 39.2, -55.9],
        [214.5, 39.2, 55.9],
    ]
    assert env["gbelt_headrest_holes_local"] == [[0.0, 0.0, -54.1], [0.0, 0.0, 46.5]]
    assert env["gs5_centreline_holes_world"] == [[0.0, 608.0, 767.8], [0.0, 608.0, 868.4], [0.0, 608.0, 919.2]]


def test_datums_record_every_published_and_reconstructed_figure(fit_report):
    d = fit_report.to_dict()["datums_mm"]
    gs5 = d["gs5"]
    assert gs5["published_envelope_mm"] == [654.5, 667.0, 1002.0]
    assert gs5["published_envelope_in"] == [25.77, 26.26, 39.45]
    assert gs5["lower_shell_width_mm"] == 480.2 and gs5["rear_shell_width_mm"] == 420.8
    assert gs5["bracket_top_gap_mm"] == 82.9 and gs5["bracket_length_mm"] == 458.4
    assert gs5["bracket_top_z_mm"] == 717.1
    assert gs5["mount_holes"]["dia_mm"] == 9.0 and gs5["mount_holes"]["dia_in"] == 0.35
    assert gs5["mount_holes"]["pattern_mm"] == [345.0, 270.0]
    assert gs5["secondary_holes"]["pattern_mm"] == [355.6, 252.4]
    assert gs5["plate_width_mm"] == [67.9, 67.9]
    assert gs5["bracket_inner_inset_from_rear_shell_mm"] == 48.3
    assert gs5["bracket_inner_x_mm"] == 162.1 and gs5["bracket_outer_x_mm"] == 230.0
    assert gs5["sheet_construction"] == {
        "material": "5052 sheet aluminium, black coated",
        "modelled_sheet_thickness_mm": 3.0,
        "pan_front_lower_z_mm": 151.8,
        "floor_bracket_top_z_mm": 71.5,
        "pan_top_z_mm": 274.0,
        "pan_bottom_z_mm": 95.0,
        "floor_bracket_y_range_mm": [85.0, 544.0],
    }
    assert gs5["pressure_panels"] == 4
    assert gs5["centreline_holes"]["zs_mm"] == [767.8, 868.4, 919.2]
    assert gs5["centreline_holes"]["dia_mm"] == 8.0
    assert gs5["centreline_holes"]["gbelt_pair_pitch_mm"] == 100.6
    assert gs5["centreline_holes"]["extra_pair_pitch_mm"] == 50.8
    assert gs5["centreline_holes"]["lowest_below_belt_centreline_mm"] == 36.5
    assert gs5["centreline_holes"]["belt_centreline_z_mm"] == 804.3
    assert gs5["product_weight_lb"] == 75.0 and gs5["shipping_weight_lb"] == 85.0
    assert gs5["update_rate_hz"] == 4000

    gb = d["gbelt"]
    assert gb["published_envelope_mm"] == [429.0, 104.4, 151.1]
    assert gb["published_envelope_in"] == [16.89, 4.11, 5.95]
    assert gb["shell_height_mm"] == 145.0
    assert gb["cover_edge_width_mm"] == 425.0 and gb["side_hole_recess_mm"] == 2.0
    assert gb["depth_buildup_mm"] == {
        "tall_face_y": 0.0,
        "front_face_y": 100.8,
        "logo_plate_face_y": 103.0,
        "overall_y": 104.4,
    }
    assert gb["side_holes"]["count"] == 4 and gb["side_holes"]["per_end"] == 2
    assert gb["side_holes"]["y_from_tall_face_mm"] == 39.2
    assert gb["side_holes"]["pitch_z_mm"] == 111.8
    assert gb["side_holes"]["lower_above_shell_bottom_mm"] == 16.6
    assert gb["headrest_holes"]["pitch_z_mm"] == 100.6
    assert gb["headrest_holes"]["pitch_in"] == 3.96
    assert gb["headrest_holes"]["lower_above_bottom_mm"] == 18.4
    assert gb["headrest_holes"]["pair_center_local_z_mm"] == -3.8
    assert gb["headrest_holes"]["centres_local_mm"] == [[0.0, 0.0, -54.1], [0.0, 0.0, 46.5]]
    assert gb["headrest_holes"]["max_insertion_mm"] == 12.0
    assert gb["belt"]["belt_exit_above_bottom_mm"] == 54.9
    assert gb["belt"]["belt_exit_local_z_mm"] == -17.6
    assert gb["belt"]["bay_centres_x_mm"] == [-80.0, 80.0]
    assert gb["belt"]["bay_size_mm"] == [78.7, 45.7, 12.0]
    assert gb["belt"]["max_belt_width_mm"] == 75.0 and gb["belt"]["modelled_belt_width_mm"] == 72.0
    assert gb["cable_exits"]["overall_width_mm"] == 51.2
    assert gb["cable_exits"]["modelled_outer_span_mm"] == 51.2
    assert gb["cable_exits"]["y_from_tall_face_mm"] == 42.6
    assert gb["cable_exits"]["centres_x_mm"] == [-13.6, 13.6]
    assert gb["cable_exits"]["grommet_od_mm"] == 24.0 and gb["cable_exits"]["grommet_id_mm"] == 16.0
    assert gb["motors"] == 2 and gb["update_rate_hz"] == 2000

    combined = d["combined"]
    assert combined["gbelt_origin_mm"] == [0.0, 608.0, 821.9]
    assert combined["gs5_centreline_holes_world_mm"] == [[0.0, 608.0, 767.8], [0.0, 608.0, 868.4], [0.0, 608.0, 919.2]]
    assert combined["gbelt_headrest_holes_world_mm"] == [[0.0, 608.0, 767.8], [0.0, 608.0, 868.4]]
    assert combined["gbelt_device_z_range_world_mm"] == [746.35, 897.45]
    assert combined["overall_depth_mm"] == 712.4


def test_report_records_actual_bounds(fit_report):
    actual = fit_report.envelopes_mm["actual_bounds"]
    assert actual["gs5"] == {"min": [-327.264, 0.0, 0.0], "max": [327.264, 666.965, 1002.0]}
    assert actual["gbelt_device_local"] == {"min": [-214.5, 0.0, -75.55], "max": [214.5, 104.4, 75.55]}
    assert actual["combined"] == {"min": [-327.264, 0.0, 0.0], "max": [327.264, 712.4, 1002.0]}
    assert actual["gbelt_device_combined"] == {"min": [-214.5, 608.0, 746.35], "max": [214.5, 712.4, 897.45]}
