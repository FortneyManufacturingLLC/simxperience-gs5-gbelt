# SPDX-License-Identifier: GPL-3.0-only
"""Audit of every dimension callout printed on the two sheets and drill template."""
from __future__ import annotations

from collections import Counter

import pytest

from simxperience_gs5_gbelt.callouts import (
    callout_register,
    gbelt_callouts,
    gs5_callouts,
    template_callouts,
)
from simxperience_gs5_gbelt.params import GBELT, GS5

# Transcribed one-for-one from the three PDFs (metric brackets + inch labels).
GS5_SHEET_CALLOUTS = {
    "1002 [39.45]",
    "667 [26.26]",
    "654.5 [25.77]",
    "480.2 [18.91]",
    "420.8 [16.57]",
    "48.3 [1.90]",
    "345 [13.58]",
    "270 [10.63]",
    "355.6 [14.00]",
    "252.4 [9.94]",
    "4X O0.35 [9] THRU",
    "82.9 [3.26]",
    "458.4 [18.05]",
    "151.8 [5.98]",
    "71.5 [2.81]",
}

GBELT_SHEET_CALLOUTS = Counter(
    [
        "429.0 [16.89]",
        "104.4 [4.11]",
        "151.1 [5.95]",
        "425.0 [16.73]",
        "2.0 [0.08]",
        "39.2 [1.54]",
        "111.8 [4.40]",  # printed twice (left and right of side view)
        "16.6 [0.65]",
        "18.4 [0.72]",
        "100.6 [3.96]",
        "54.9 [2.16]",
        "42.6 [1.68]",
        "51.2 [2.02]",
        "12 mm max depth",  # printed for the 2X headrest holes and the 4X side holes
        "12 mm max depth",
        "3 in [75 mm]",
    ]
)

TEMPLATE_CALLOUTS = {
    "50.8 [2.00]",
    "100.6 [4.0]",
    "36.5 [1.44]",
    "5/16 in or 8 mm dia",
}


def test_gs5_sheet_callout_set_is_complete():
    rows = gs5_callouts(GS5)
    assert {r.callout for r in rows} == GS5_SHEET_CALLOUTS
    assert len(rows) == 15
    assert all(r.ok and r.delta_mm == 0.0 for r in rows)


def test_gbelt_sheet_callout_multiset_is_complete():
    rows = gbelt_callouts(GBELT)
    assert Counter(r.callout for r in rows) == GBELT_SHEET_CALLOUTS
    assert len(rows) == 16
    assert all(r.ok and abs(r.delta_mm) <= 1e-6 for r in rows)


def test_drill_template_callout_set_is_complete():
    rows = template_callouts(GS5, GBELT)
    assert {r.callout for r in rows} == TEMPLATE_CALLOUTS
    assert len(rows) == 4
    assert all(r.ok and abs(r.delta_mm) <= 1e-6 for r in rows)


def test_inch_labels_agree_with_metric_values_except_documented_rounding():
    for row in gs5_callouts(GS5) + gbelt_callouts(GBELT) + template_callouts(GS5, GBELT):
        if row.inch is None:
            continue
        expected_in = row.metric_mm / 25.4
        diff = abs(expected_in - row.inch)
        if row.callout == "100.6 [4.0]":
            # drill-template quirk: 4.0 in = 101.6 mm, while the metric value and the
            # G-Belt sheet's own [3.96] callout both say 100.6 mm
            assert abs(expected_in - 3.9606) < 0.002
            assert abs(row.inch - 4.0) < 1e-9
        else:
            assert diff < 0.006, (row.callout, row.metric_mm, row.inch, diff)


def test_callout_register_summary_and_known_quirks():
    reg = callout_register(GS5, GBELT)
    assert reg["ok"] is True and reg["count"] == 35 and reg["failed"] == []
    assert {k: len(v) for k, v in reg["groups"].items()} == {
        "gs5_sheet": 15,
        "gbelt_sheet": 16,
        "drill_template": 4,
    }
    by_label = {(r["drawing"], r["callout"]): r for r in reg["callouts"]}
    # 9 mm is used for the GS-5 main holes although 0.35 in = 8.89 mm
    assert any("O0.35" in k[1] and v["modelled_mm"] == 9.0 for k, v in by_label.items())
    # 100.6 mm is used for the headrest pair even though the template prints 4.0 in
    gbelt_100 = next(r for r in reg["groups"]["gbelt_sheet"] if r["callout"] == "100.6 [3.96]")
    template_100 = next(r for r in reg["groups"]["drill_template"] if r["callout"] == "100.6 [4.0]")
    assert gbelt_100["modelled_mm"] == template_100["modelled_mm"] == 100.6
    # 425.0 + 2 x 2.0 mm recess = 429.0 overall width
    by_callout = {r["callout"]: r for r in reg["groups"]["gbelt_sheet"]}
    assert by_callout["425.0 [16.73]"]["modelled_mm"] + 2 * by_callout["2.0 [0.08]"]["modelled_mm"] == pytest.approx(
        by_callout["429.0 [16.89]"]["modelled_mm"]
    )
    # derived / relationship callouts
    assert by_callout["18.4 [0.72]"]["modelled_mm"] == 18.4
    assert by_callout["54.9 [2.16]"]["modelled_mm"] == 54.9
    assert by_callout["42.6 [1.68]"]["modelled_mm"] == 42.6
    assert by_callout["51.2 [2.02]"]["modelled_mm"] == 51.2
