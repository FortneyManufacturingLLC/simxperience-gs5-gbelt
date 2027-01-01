# SPDX-License-Identifier: GPL-3.0-only
"""Regenerate the committed CAD exports for the GS-5 G-Seat and G-Belt.

Run from the repository root::

    uv run python -m simxperience_gs5_gbelt.export

Writes under ``exports/``:

* ``gs5.step``                 - GS-5 G-Seat assembly in the GS-5 frame
* ``gbelt.step``               - G-Belt device alone (optional belt tails omitted)
* ``gbelt-with-belts.step``    - G-Belt with the optional red belt tails
* ``gs5-gbelt-stack.step``     - GS-5 + G-Belt bolted together, tails omitted
* ``parts/<part-key>.step``    - one STEP per unique part key (42 files)
* ``bom.json``                 - combined stack BOM as shipped (no harness)
* ``bom-with-belts.json``      - combined stack BOM with optional belt tails
* ``bom-gs5.json``             - GS-5 BOM
* ``bom-gbelt.json``           - G-Belt BOM (no harness)
* ``fit/fit-report.json``      - published-spec + combined-mount check report
* ``fit/clearance-zones.json`` - envelopes and planning notes
* ``metrics.json``             - geometry metrics for assemblies and parts

The reusable CAD workflow reruns this module and fails when the committed
files differ, so all outputs are deterministic - including across Windows
(local development) and Linux (CI). ``fortney_cad.export_step`` already fixes
the timestamp, drops pcurves and rounds to 11 significant digits; this module
then unwraps STEP records and rounds reals to 9 significant digits (snapping
values below 1e-9 to zero) and canonicalises ``-0.0`` in JSON, because OCCT
otherwise leaves ~1e-16 direction jitter and platform-dependent line wrapping.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from build123d import Compound
from fortney_cad import export_step, shape_metrics

from .fit import check_gs5_gbelt
from .model import bom_from_instances, build_instances, build_unique_parts
from .params import GBELT, GS5

ROOT = Path(__file__).resolve().parents[2]
EXPORTS = ROOT / "exports"
PARTS = EXPORTS / "parts"
FIT = EXPORTS / "fit"


_STEP_REAL_RE = re.compile(r"[-+]?(?:(?:\d+\.\d*|\.\d+)(?:[eE][-+]?\d+)?|\d+[eE][-+]?\d+)")
_QUOTE = "'"


def _canonical_real(match: re.Match[str]) -> str:
    value = float(match.group(0))
    if abs(value) < 1e-9:
        return "0."
    text = f"{value:.9g}"
    if "e" in text or "E" in text:
        mantissa, exponent = text.lower().split("e")
        if "." not in mantissa:
            mantissa += "."
        exp = int(exponent)
        return f"{mantissa}E{'+' if exp >= 0 else '-'}{abs(exp):02d}"
    return text if "." in text else text + "."


def _canonicalise_step(path: Path) -> None:
    """Unwrap OCCT records and round reals so Windows and Linux bytes match."""
    lines = path.read_text(encoding="utf-8").replace("\r\n", "\n").splitlines()
    records: list[str] = []
    buffer = ""
    for line in lines:
        piece = line.strip()
        buffer += piece
        if piece.endswith(";"):
            records.append(buffer)
            buffer = ""
    if buffer:
        records.append(buffer)
    out: list[str] = []
    for record in records:
        parts = record.split(_QUOTE)
        for i in range(0, len(parts), 2):
            parts[i] = _STEP_REAL_RE.sub(_canonical_real, parts[i])
        out.append(_QUOTE.join(parts))
    path.write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")


def _export_step(shape, path: Path) -> None:
    export_step(shape, path)
    _canonicalise_step(path)


def _clean_json(value):
    """Replace negative zero with positive zero so JSON bytes are identical."""
    if isinstance(value, dict):
        return {key: _clean_json(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_clean_json(item) for item in value]
    if isinstance(value, float) and value == 0.0:
        return 0.0
    return value


def _write_json(path: Path, payload) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(_clean_json(payload), indent=2, sort_keys=True) + "\n"
    path.write_text(text, encoding="utf-8", newline="\n")


def _compound(instances, label: str) -> Compound:
    return Compound(children=[inst.body for inst in instances], label=label)


def main() -> int:
    EXPORTS.mkdir(parents=True, exist_ok=True)
    PARTS.mkdir(parents=True, exist_ok=True)
    FIT.mkdir(parents=True, exist_ok=True)

    # --- one STEP per unique part (42 parts, including the optional belt tails) --------
    for stale in PARTS.glob("*.step"):
        stale.unlink()
    part_metrics: dict[str, dict] = {}
    for key, part in sorted(build_unique_parts(GS5, GBELT, include_belts=True).items()):
        _export_step(part, PARTS / f"{key}.step")
        part_metrics[key] = shape_metrics(part)
        print(f"wrote exports/parts/{key}.step ({part_metrics[key]['volume_mm3']:.1f} mm^3)")

    # --- assemblies, each built fresh so Compound never reparents shared bodies --------
    assembly_metrics: dict[str, dict] = {}
    assembly_counts: dict[str, dict] = {}

    gs5_instances = build_instances(assembly="gs5")
    gs5_assembly = _compound(gs5_instances, "simxperience-gs5-gseat")
    _export_step(gs5_assembly, EXPORTS / "gs5.step")
    assembly_metrics["gs5"] = shape_metrics(gs5_assembly)
    assembly_counts["gs5"] = {"instances": len(gs5_instances)}
    print(f"wrote exports/gs5.step ({len(gs5_assembly.solids())} solids)")
    _write_json(EXPORTS / "bom-gs5.json", bom_from_instances(gs5_instances))

    gbelt_instances = build_instances(assembly="gbelt", include_belts=False)
    gbelt_assembly = _compound(gbelt_instances, "simxperience-gbelt")
    _export_step(gbelt_assembly, EXPORTS / "gbelt.step")
    assembly_metrics["gbelt"] = shape_metrics(gbelt_assembly)
    assembly_counts["gbelt"] = {"instances": len(gbelt_instances)}
    print(f"wrote exports/gbelt.step ({len(gbelt_assembly.solids())} solids)")
    _write_json(EXPORTS / "bom-gbelt.json", bom_from_instances(gbelt_instances))

    gbelt_belted_instances = build_instances(assembly="gbelt", include_belts=True)
    gbelt_belted_assembly = _compound(gbelt_belted_instances, "simxperience-gbelt-with-belts")
    _export_step(gbelt_belted_assembly, EXPORTS / "gbelt-with-belts.step")
    assembly_metrics["gbelt-with-belts"] = shape_metrics(gbelt_belted_assembly)
    assembly_counts["gbelt-with-belts"] = {"instances": len(gbelt_belted_instances)}
    print(f"wrote exports/gbelt-with-belts.step ({len(gbelt_belted_assembly.solids())} solids)")

    stack_instances = build_instances(assembly="combined", include_belts=False)
    stack_assembly = _compound(stack_instances, "simxperience-gs5-gbelt-stack")
    _export_step(stack_assembly, EXPORTS / "gs5-gbelt-stack.step")
    assembly_metrics["gs5-gbelt-stack"] = shape_metrics(stack_assembly)
    assembly_counts["gs5-gbelt-stack"] = {"instances": len(stack_instances)}
    print(f"wrote exports/gs5-gbelt-stack.step ({len(stack_assembly.solids())} solids)")
    _write_json(EXPORTS / "bom.json", bom_from_instances(stack_instances))

    stack_belted_instances = build_instances(assembly="combined", include_belts=True)
    _write_json(EXPORTS / "bom-with-belts.json", bom_from_instances(stack_belted_instances))

    # --- fit checks on the complete stack (with belts, so belt tails are measured) ------
    report = check_gs5_gbelt(GS5, GBELT, instances=stack_belted_instances)
    _write_json(FIT / "fit-report.json", report.to_dict())
    print(f"wrote exports/fit/fit-report.json ({'ok' if report.ok else 'ERRORS'}, {len(report.checks)} checks)")
    for check in report.checks:
        print(f"  [{'ok' if check.ok else 'FAIL'}] {check.name}: {check.detail}")

    _write_json(
        FIT / "clearance-zones.json",
        {
            "product": "simxperience-gs5-gbelt",
            "frame": "+X right seen from the front, +Y rearward, +Z up from the GS-5 floor; mm",
            "envelopes_mm": report.envelopes_mm,
            "planning": {
                "gs5_alone_mm": [654.5, 667.0, 1002.0],
                "stack_as_shipped_mm": [654.5, 712.4, 1002.0],
                "gs5_floor_bracket_y_range_mm": [GS5.floor_bracket_front_y_mm, GS5.floor_bracket_rear_y_mm],
                "gs5_floor_bracket_top_z_mm": GS5.floor_bracket_top_z_mm,
                "gs5_pan_front_lower_z_mm": GS5.pan_front_lower_z_mm,
                "gs5_sheet_thickness_mm": GS5.seat_sheet_thickness_mm,
                "gbelt_device_local_mm": [429.0, 104.4, 151.1],
                "gbelt_belt_tail_hang_below_device_local_mm": round(38.0 + GBELT.belt_tail_length_mm - GBELT.height_mm / 2.0, 2),
                "gbelt_cable_tail_lowest_local_z_mm": round(assembly_metrics["gbelt"]["min_mm"][2], 2),
                "gbelt_installed_z_range_mm": report.datums_mm["combined"]["gbelt_device_z_range_world_mm"],
                "belt_tail_lowest_world_z_mm": round(GS5.combined_offset_mm[2] - 38.0 - GBELT.belt_tail_length_mm, 1),
            },
            "notes": [
                "GS-5 envelope 654.5 x 667 x 1002 mm follows SX-GS5-ASM.A sheet 6/6. The seat is a Kirkey-style bent sheet-aluminium shell (modelled 3 mm 5052 panels, bolted). Its floor bracket spans only Y 85..544 mm; the 667 mm overall depth comes from the upper rear drive modules / fan guards.",
                "GS-5 L-channel floor bracket: bottom at Z 0, upright walls top out at Z 71.5 mm (callout 71.5 [2.81]) with three 203 mm slots per wall; seat pan leading lower edge at Y = 0, Z 151.8 mm (callout 151.8 [5.98]).",
                "G-Belt device envelope 429 x 104.4 x 151.1 mm follows SX-SBT ASM.F sheet 9/10; optional belt and cable tails are excluded.",
                "The 345 x 270 mm 4X O9 hole pattern and 355.6 x 252.4 mm secondary pattern lie in the 20 deg reclined rear bracket plane; use gs5_mount_holes_world / gs5_secondary_holes_world for world coordinates.",
                "G-Belt sits 608.0 mm rearward of the GS-5 front lip and 712.4 mm overall when stacked; its 100.6 mm headrest-hole pair (lower hole 18.4 mm above the G-Belt housing bottom, so the local origin is at Z 821.9 mm) shares the GS-5 middle and lowest centreline holes.",
                "Optional 72 mm red belt tails hang from the optional tail ports to world Z 493.9 mm in the stack; keep clear of a harness bar or rear seat hardware.",
                "The GS-5 rear pad's three centreline holes are 8.0 mm (5/16 in) clearance drills per the drill template; G-Belt's two M6 holes are modelled 6.5 mm tap drill x 12 mm deep.",
            ],
        },
    )

    metrics = {
        "assemblies": assembly_metrics,
        "parts": part_metrics,
        "instances": {
            "gs5": len(gs5_instances),
            "gbelt": len(gbelt_instances),
            "gbelt_with_belts": len(gbelt_belted_instances),
            "stack": len(stack_instances),
            "stack_with_belts": len(stack_belted_instances),
        },
        "unique_parts": len(part_metrics),
        "envelopes_mm": report.envelopes_mm,
    }
    _write_json(EXPORTS / "metrics.json", metrics)
    print(f"wrote exports/metrics.json ({len(part_metrics)} unique parts)")
    return 0 if report.ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
