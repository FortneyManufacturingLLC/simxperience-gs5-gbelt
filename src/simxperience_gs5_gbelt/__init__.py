# SPDX-License-Identifier: CERN-OHL-S-2.0
"""SimXperience GS-5 G-Seat and G-Belt open reference CAD (build123d).

Quick start::

    from simxperience_gs5_gbelt import (
        GBELT, GS5, NODES, build_assembly, build_instances,
        build_unique_parts, check_gs5_gbelt, envelopes,
    )

    seat = build_assembly(assembly="gs5")                 # 654.5 x 667 x 1002 mm, bent sheet aluminium
    belt = build_assembly(assembly="gbelt")               # 429 x 104.4 x 151.1 mm device
    stack = build_assembly(assembly="combined")           # G-Belt bolted on the GS-5
    parts = build_unique_parts()                          # 42 unique part designs (39 without optional belts)
    report = check_gs5_gbelt()                            # 22 published-spec + mount checks
    callouts = callout_register()                         # all 35 printed dimension callouts
    print(envelopes()["combined_overall"])                # 654.5 x 712.4 x 1002 mm
"""
from .callouts import Callout, callout_register, gbelt_callouts, gs5_callouts, template_callouts
from .fit import FitCheck, FitReport, check_gs5_gbelt, envelopes
from .model import (
    ASSEMBLIES,
    NODES,
    NODE_ORDER,
    PART_NAMES,
    bom,
    bom_from_instances,
    build_assembly,
    build_gbelt_instances,
    build_gs5_instances,
    build_instances,
    build_unique_parts,
    node_part_keys,
    part_display_name,
)
from .params import GBELT, GS5, SPEC, GBeltSpec, Gs5Spec, combined_offset_mm

__all__ = [
    "ASSEMBLIES",
    "GBELT",
    "GS5",
    "NODES",
    "NODE_ORDER",
    "PART_NAMES",
    "SPEC",
    "GBeltSpec",
    "Gs5Spec",
    "Callout",
    "FitCheck",
    "FitReport",
    "bom",
    "bom_from_instances",
    "build_assembly",
    "build_gbelt_instances",
    "build_gs5_instances",
    "build_instances",
    "build_unique_parts",
    "callout_register",
    "check_gs5_gbelt",
    "combined_offset_mm",
    "envelopes",
    "gbelt_callouts",
    "gs5_callouts",
    "node_part_keys",
    "part_display_name",
    "template_callouts",
]
