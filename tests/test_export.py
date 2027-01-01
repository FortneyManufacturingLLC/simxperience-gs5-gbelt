# SPDX-License-Identifier: GPL-3.0-only
"""Checks for the committed STEP, BOM, fit, clearance and metrics exports."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from simxperience_gs5_gbelt.model import PART_NAMES

ROOT = Path(__file__).resolve().parents[1]
EXPORTS = ROOT / "exports"


def _json(rel: str):
    return json.loads((EXPORTS / rel).read_text(encoding="utf-8"))


def test_step_assemblies_exist_and_have_expected_names():
    for rel, minimum in (
        ("gs5.step", 500_000),
        ("gbelt.step", 400_000),
        ("gbelt-with-belts.step", 400_000),
        ("gs5-gbelt-stack.step", 1_000_000),
    ):
        path = EXPORTS / rel
        assert path.is_file() and path.stat().st_size > minimum, rel
        head = path.read_text(encoding="utf-8", errors="ignore")[:2000]
        assert "ISO-10303-21" in head, rel


def test_part_steps_cover_every_unique_part_key():
    files = sorted(p.stem for p in (EXPORTS / "parts").glob("*.step"))
    assert files == sorted(PART_NAMES)
    assert len(files) == 37
    assert {"gs5-shell", "gs5-floor-skid", "gs5-base-beam", "gs5-back-panel", "gbelt-hood", "gbelt-logo-gbelt", "gbelt-belt"} <= set(files)
    for path in (EXPORTS / "parts").glob("*.step"):
        assert path.stat().st_size > 1_500, path.name
        assert "ISO-10303-21" in path.read_text(encoding="utf-8", errors="ignore")[:2000]
    assert not list((EXPORTS / "parts").glob("shell-*.step"))


def test_boms_have_expected_row_counts_and_quantities():
    stack = {r["part_key"]: r for r in _json("bom.json")}
    assert len(stack) == 34 and set(stack) == set(PART_NAMES) - {"gbelt-belt", "gbelt-belt-pad", "gbelt-belt-tip"}
    assert stack["gs5-back-panel-screw"]["qty"] == 20
    assert stack["gs5-seat-panel-screw"]["qty"] == 8
    assert stack["gs5-base-beam"]["qty"] == 1
    assert stack["gbelt-logo-screw"]["qty"] == 4
    assert stack["gbelt-foot"]["qty"] == 4
    with_belts = {r["part_key"]: r for r in _json("bom-with-belts.json")}
    assert len(with_belts) == 37 and set(with_belts) == set(PART_NAMES)
    assert with_belts["gbelt-belt"]["qty"] == 2
    gs5 = {r["part_key"]: r for r in _json("bom-gs5.json")}
    assert len(gs5) == 20 and all(k.startswith("gs5-") for k in gs5)
    gbelt = {r["part_key"]: r for r in _json("bom-gbelt.json")}
    assert len(gbelt) == 14 and all(k.startswith("gbelt-") and not k.startswith("gbelt-belt") for k in gbelt)
    for rows in (stack, with_belts, gs5, gbelt):
        for key, row in rows.items():
            assert row["name"] == PART_NAMES[key] and row["qty"] >= 1 and row["group"]


def test_fit_report_export_is_ok_and_complete():
    fit = _json("fit/fit-report.json")
    assert fit["case"] == "simxperience-gs5-gbelt"
    assert fit["ok"] is True
    assert len(fit["checks"]) == 22
    assert all(c["ok"] for c in fit["checks"])
    callouts = fit["datums_mm"]["drawing_callouts"]
    assert callouts["ok"] is True and callouts["count"] == 35 and callouts["failed"] == []
    assert fit["datums_mm"]["combined"]["overall_depth_mm"] == 712.4
    assert fit["datums_mm"]["combined"]["gbelt_origin_mm"] == [0.0, 608.0, 821.9]
    assert fit["envelopes_mm"]["combined_overall"] == {"min": [-327.25, 0.0, 0.0], "max": [327.25, 712.4, 1002.0]}
    assert fit["envelopes_mm"]["actual_bounds"]["gs5"] == {"min": [-327.25, 0.0, 0.0], "max": [327.25, 667.0, 1002.0]}
    assert fit["envelopes_mm"]["actual_bounds"]["gbelt_device_local"] == {"min": [-214.5, 0.0, -75.55], "max": [214.5, 104.4, 75.55]}


def test_clearance_zones_export_documents_planning_envelopes():
    zones = _json("fit/clearance-zones.json")
    assert zones["product"] == "simxperience-gs5-gbelt"
    plan = zones["planning"]
    assert plan["gs5_alone_mm"] == [654.5, 667.0, 1002.0]
    assert plan["stack_as_shipped_mm"] == [654.5, 712.4, 1002.0]
    assert plan["gbelt_device_local_mm"] == [429.0, 104.4, 151.1]
    assert plan["gbelt_installed_z_range_mm"] == [746.35, 897.45]
    assert plan["gbelt_belt_tail_hang_below_device_local_mm"] == 252.45
    assert plan["gbelt_cable_tail_lowest_local_z_mm"] == pytest.approx(-228.36, abs=0.02)
    assert plan["belt_tail_lowest_world_z_mm"] == 493.9
    assert len(zones["notes"]) == 6
    assert set(zones["envelopes_mm"]) >= {"gs5_overall", "gbelt_device_combined", "combined_overall", "actual_bounds"}


def test_metrics_export_matches_assemblies_and_counts():
    metrics = _json("metrics.json")
    assert metrics["unique_parts"] == 37
    assert metrics["instances"] == {
        "gs5": 64,
        "gbelt": 35,
        "gbelt_with_belts": 41,
        "stack": 99,
        "stack_with_belts": 105,
    }
    assert set(metrics["parts"]) == set(PART_NAMES)
    assert set(metrics["assemblies"]) == {"gs5", "gbelt", "gbelt-with-belts", "gs5-gbelt-stack"}
    for key, part in metrics["parts"].items():
        assert part["solid_count"] >= 1 and part["volume_mm3"] > 0, key
    gs5 = metrics["assemblies"]["gs5"]
    assert gs5["size_mm"] == [654.5, 667.0, 1002.0]
    stack = metrics["assemblies"]["gs5-gbelt-stack"]
    assert stack["size_mm"] == [654.5, 712.4, 1002.0]
    assert stack["solid_count"] > gs5["solid_count"]
    gbelt = metrics["assemblies"]["gbelt"]
    # the device is 429 x 104.4 x 151.1 mm; exported cable tails hang below it to Z = -228.36 mm
    assert gbelt["size_mm"][:2] == [429.0, 104.4]
    assert gbelt["min_mm"][2] == pytest.approx(-228.36, abs=0.02)
    assert gbelt["max_mm"] == [214.5, 104.4, 75.55]
    belted = metrics["assemblies"]["gbelt-with-belts"]
    assert belted["size_mm"] == [429.0, 104.4, 403.55]
    assert belted["min_mm"][2] == pytest.approx(-328.0, abs=0.02)
    assert belted["max_mm"][2] == pytest.approx(75.55, abs=0.02)
