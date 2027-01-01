<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# SimXperience GS-5 G-Seat + G-Belt - open reference CAD

<p align="center">
  <img src="docs/images/gs5-gbelt-front.png" alt="SimXperience GS-5 G-Seat with G-Belt bolted behind the headrest, front three-quarter reference model in build123d" width="360">
  <img src="docs/images/gs5-gbelt-rear.png" alt="GS-5 G-Seat and G-Belt rear three-quarter reference model: G-BELT logo face, rear drive modules, mounting bracket and skid" width="300">
</p>

<p align="center">
  <a href="https://github.com/gumyr/build123d"><img alt="CAD: build123d" src="https://img.shields.io/badge/CAD-build123d-19457D?style=flat-square&labelColor=BCC4CC"></a>
  <a href="https://github.com/FortneyManufacturingLLC/fortney-cad"><img alt="Toolkit: fortney-cad v0.1.4" src="https://img.shields.io/badge/toolkit-fortney--cad%20v0.1.4-19457D?style=flat-square&labelColor=BCC4CC"></a>
  <img alt="GS-5 envelope: 654.5 x 667 x 1002 mm" src="https://img.shields.io/badge/GS--5-654.5%20%C3%97%20667%20%C3%97%201002%20mm-19457D?style=flat-square&labelColor=BCC4CC">
  <img alt="G-Belt envelope: 429 x 104.4 x 151.1 mm" src="https://img.shields.io/badge/G--Belt-429%20%C3%97%20104.4%20%C3%97%20151.1%20mm-19457D?style=flat-square&labelColor=BCC4CC">
  <img alt="Bodies: 105 with belts, 37 unique parts" src="https://img.shields.io/badge/bodies-105%20%C2%B7%2037%20parts-19457D?style=flat-square&labelColor=BCC4CC">
  <img alt="Dimension callouts registered: 35 of 35" src="https://img.shields.io/badge/drawing%20callouts-35%2F35%20checked-2F855A?style=flat-square&labelColor=BCC4CC">
  <a href="https://fortneymanufacturingllc.github.io/simxperience-gs5-gbelt/"><img alt="Interactive 3D viewer" src="https://img.shields.io/badge/LIVE%203D%20VIEWER-Open%20in%20browser-19457D?style=flat-square&labelColor=BCC4CC"></a>
  <a href="LICENSE"><img alt="License: CERN-OHL-S-2.0" src="https://img.shields.io/badge/license-CERN--OHL--S--2.0-2F855A?style=flat-square&labelColor=BCC4CC"></a>
</p>

Open, parametric build123d reference models of the **SimXperience GS-5
G-Seat** and the **SimXperience G-Belt** dual-axis active seat-belt tensioner,
shown both as standalone products and bolted together the way they mount in a
simulator. The GS-5 is a four-panel G-force body-pressure seat: two lower
aluminium pressure panels on the seat bottom, two on the back, six drive
modules behind and under the shell, swept shoulder wings, a front base beam and
a supplied aluminium floor bracket. The G-Belt is a 429 mm wide wedge housing
that bolts to the GS-5's centreline holes behind the driver's head and pulls
two shoulder harness tails.

This is a **reference model** for rig planning, mount design, clearance checks
and viewer mock-ups. Every dimension called out on SimXperience's GS-5 sheet
(15 callouts), G-Belt sheet (16 callouts) and G-Belt / GS-5 drill template (4
callouts) is recorded in
[`callouts.py`](src/simxperience_gs5_gbelt/callouts.py) and checked against the
model in `exports/fit/fit-report.json` - **35 of 35**. Shell contours, panel
sizes, module boxes, logo plate, wordmarks and belt/cable tails are
reconstructed from the drawings, install guides and product photography, and
are listed as reconstructed in [`docs/PRODUCT_RESEARCH.md`](docs/PRODUCT_RESEARCH.md).
**Not for fabrication.**

> **Unofficial, not affiliated with SimXperience.** "SimXperience", "GS-5",
> "G-Belt", "AccuMotion" and related marks belong to SimXperience or their
> respective owner and are used only to identify the hardware this project
> documents. See [`TRADEMARKS.md`](TRADEMARKS.md).

## Interactive 3D viewer

**Live:** <https://fortneymanufacturingllc.github.io/simxperience-gs5-gbelt/>

Open [`docs/index.html`](docs/index.html) in a browser (works offline from
disk; the same file is written to
`exports/simxperience-gs5-gbelt-viewer.html`). It is the self-contained
FortneyMFG [`hardware-viewer`](https://github.com/FortneyManufacturingLLC/hardware-viewer)
page with **8 toggleable layers** and **10 presets**:

- **GS-5 + G-Belt complete** (front 3/4), **rear 3/4**, and **with belt tails**
- **GS-5 only** front 3/4, rear 3/4, **shell only**, **modules + looms**
- **G-Belt only** rear with optional belt tails, no belts, side profile
- **Explode** slider (560 mm range), drag-to-orbit, scroll zoom, click-to-inspect, PNG export

<p align="center">
  <img src="docs/images/gs5-rear.png" alt="GS-5 rear: four drive modules with fans, raised GS-5 badges, reclined brackets with 4X O9 holes, base crossmember and skid" width="300">
  <img src="docs/images/gbelt-rear.png" alt="G-Belt rear with optional red belt tails, G-BELT logo plate and raised SIMXPERIENCE and G-BELT wordmarks" width="300">
  <img src="docs/images/gs5-gbelt-explode.png" alt="Exploded GS-5 and G-Belt stack showing the G-Belt lifted off the headrest and the pressure panels lifted from the shell" width="230">
</p>

Regenerate the viewer after geometry changes:

```powershell
uv run python tools/generate_viewer.py
python ../hardware-viewer/tools/build_viewer.py viewer.json
```

## Quick start

Requires [uv](https://docs.astral.sh/uv/) and Python 3.11+.

```powershell
uv sync
uv run pytest -q
uv run python -m simxperience_gs5_gbelt.export
```

```python
from simxperience_gs5_gbelt import (
    GBELT, GS5, NODES, build_assembly, build_instances,
    build_unique_parts, callout_register, check_gs5_gbelt, envelopes,
)

seat  = build_assembly(assembly="gs5")                   # 654.5 x 667 x 1002 mm
belt  = build_assembly(assembly="gbelt", include_belts=False)  # 429 x 104.4 device; cables hang below
stack = build_assembly(assembly="combined", include_belts=False)  # G-Belt on GS-5: 654.5 x 712.4 x 1002 mm

parts = build_unique_parts()                             # 37 part designs (34 without optional belts)
report = check_gs5_gbelt()                               # 22 published-spec + mount checks, all pass
callouts = callout_register()                            # 35 printed dimension callouts, all match
print(GS5.gbelt_mount_hole_z_mm)                         # (767.8, 868.4, 919.2)
print(GS5.combined_offset_mm)                            # (0.0, 608.0, 821.9)
print(envelopes()["combined_overall"])                   # 654.5 x 712.4 x 1002 mm
```

## Model frame

All dimensions are millimetres. Shared frame: **+X right** seen from the front,
**+Y rearward**, **+Z up** from the GS-5 floor. The GS-5 front lip is at
Y = 0; the tip of its supplied floor bracket is at Y = 667 mm.

G-Belt is modelled in a local frame with its **tall, seat-facing mounting face
at Y = 0**, its logo face facing **+Y**, **Z = 0 at mid-height** of its
151.1 mm overall height. When mounted on the GS-5 its local origin is placed at
**`(0, 608.0, 821.9)` mm**. The 3.8 mm above the GS-5 bolt-pair centre
(Z = 818.1 mm) is needed because the G-Belt's own headrest pair is centred at
local Z = **-3.8 mm**: its lower hole is 18.4 mm above the housing bottom, so
lower/upper holes sit at local Z = -54.1 / +46.5 mm. Those two holes land
exactly on the GS-5's middle and lowest centreline holes at world Z = 868.4 /
767.8 mm. `build_instances(assembly="gbelt")` returns the local-frame G-Belt;
`assembly="combined"` returns everything in the GS-5 frame.

## Published dimensions - all 35 callouts

### GS-5 G-Seat - `SX-GS5-ASM.A`, sheet 6 of 6 (15 callouts)

| Callout (mm [in]) | What it dimensions | In the model |
|---|---|---|
| **1002 [39.45]** | overall height, floor to headrest top | exact assembly bbox Z 0..1002 |
| **667 [26.26]** | overall depth, front lip to rear bracket tip | exact assembly bbox Y 0..667 |
| **654.5 [25.77]** | overall width across shoulder wings | exact shell/assembly bbox X +/-327.25 |
| **480.2 [18.91]** | lower / main shell width | front silhouette at torso |
| **420.8 [16.57]** | rear shell width | front silhouette plateau Z 690..730 mm; bracket inner edge datum derives from it |
| **48.3 [1.90]** | rear shell edge inset to bracket plate inner edge | 420.8/2 - 48.3 = **162.1 mm**; probed from both bracket plates |
| **345 [13.58]** | 4X O9 main hole horizontal pitch (bracket plane) | in-plane hole columns +/-172.5 mm, probed |
| **270 [10.63]** | 4X O9 main hole vertical pitch (bracket plane) | in-plane hole rows, probed |
| **355.6 [14.00]** | secondary hole horizontal pitch (bracket plane) | +/-177.8 mm, probed |
| **252.4 [9.94]** | secondary hole vertical pitch (bracket plane) | in-plane rows, probed |
| **4X O0.35 [9] THRU** | main mounting holes | 4X O9.0 THRU probed; 0.35 in = 8.89 mm, metric bracket 9 mm used |
| **82.9 [3.26]** | rear shell reference to bracket top | bracket top at world Z = 800 - 82.9 = **717.1 mm** |
| **458.4 [18.05]** | bracket length (bracket plane) | in-plane v span 458.4 mm |
| **151.8 [5.98]** | floor to top of base crossmember | `gs5-base-beam` Z = 71.5..151.8, probed |
| **71.5 [2.81]** | floor to bottom of base crossmember / pedestal top | beam bottom and both pedestal tops at Z = 71.5, probed |

The rear hole patterns and 458.4 mm bracket length are **in-plane dimensions on
the 20 deg reclined back plane**, so the bracket's lower edge lands at world Z
about 283.6 mm. Use `Gs5Spec.main_hole_world()` / `secondary_hole_world()` or
`exports/fit/clearance-zones.json` for world coordinates.

### G-Belt - `SX-SBT ASM.F`, sheet 9 of 10 (16 callouts)

| Callout (mm [in]) | What it dimensions | In the model |
|---|---|---|
| **429.0 [16.89]** | overall width | exact device bbox X +/-214.5 |
| **104.4 [4.11]** | overall depth, tall face to rear logo extreme | exact device bbox Y 0..104.4 (shell 100.8 + plate 2.2 + raised letters 1.4) |
| **151.1 [5.95]** | overall height including caps and feet | exact device bbox Z -75.55..+75.55 (145.0 shell + 3.05 x 2) |
| **425.0 [16.73]** | width across side mounting-hole planes (holes recessed from cover edges) | 425.0 mm hood core; 2 mm end caps take it to 429.0 |
| **2.0 [0.08]** | side hole recess from cover edges | 2 mm end-cap depth; O12 x 2 mm recessed counterbore |
| **39.2 [1.54]** | side mounting-hole centreline from the tall face | holes at Y = 39.2 mm, probed in hood |
| **111.8 [4.40]** | 4X M6 side hole vertical pitch | Z = -55.9 / +55.9 mm |
| **16.6 [0.65]** | lower side hole above housing bottom | -72.5 + 16.6 = **-55.9 mm** |
| **18.4 [0.72]** | lower headrest hole above housing bottom | -72.5 + 18.4 = **-54.1 mm** |
| **100.6 [3.96]** | 2X M6 headrest hole vertical pitch | upper hole local Z = **+46.5 mm** |
| **54.9 [2.16]** | approximate perpendicular belt exit above housing bottom | tall-face belt-exit bays at Z = -72.5 + 54.9 = **-17.6 mm**, X +/-80 mm, 78.7 x 45.7 mm |
| **42.6 [1.68]** | cable exit centreline from tall face | underside cable exits at Y = **42.6 mm** |
| **51.2 [2.02]** | cable exit outer width | two O24 grommets on X = +/-13.6 mm centres: 27.2 + 24.0 = **51.2 mm** |
| **12 mm max depth** | 2X M6 headrest thread depth | O6.5 x 12 mm blind hole |
| **12 mm max depth** | 4X M6 side bracket thread depth, recessed 2 mm | O6.5 x 12 mm blind hole from the 425.0 plane |
| **3 in [75 mm]** | maximum belt width | optional belt tails 72 mm wide, inside 78.7 mm bays |

`100.6 mm = 3.96 in`; the older 4/17/20 drill template prints the same metric
100.6 with an inch label of 4.0 in (4.0 in = 101.6 mm). The model uses the
metric 100.6 mm from both sheets.

### G-Belt / GS-5 headrest drill template 4/17/20 (4 callouts)

| Callout (mm [in]) | Feature | Z in GS-5 frame |
|---|---|---|
| - | upper centreline hole | **919.2 mm** |
| **50.8 [2.00]** | upper to middle existing hole | middle = **868.4 mm** |
| **100.6 [4.0]** | middle to lowest hole (G-Belt pair) | lowest = **767.8 mm** |
| **36.5 [1.44]** | belt-exit centreline above the lowest hole | **804.3 mm** |
| **5/16 in or 8 mm dia** | three centreline clearance holes in the GS-5 | modelled O8.0 THRU in the 16 mm rear pad |

G-Belt mounts on the **middle + lowest** holes (100.6 mm apart). G-Belt's M6
screws pass through the GS-5's O8 clearance holes from the seat side into the
G-Belt's M6 threads. Combined result: **654.5 x 712.4 x 1002 mm** overall,
G-Belt device world Y **608.0..712.4 mm**, Z **746.35..897.45 mm**. Optional
belt tails hang to world Z **493.9 mm**; exported G-Belt cable tails reach local
Z **-228.36 mm** (303.91 mm tall export without belts).

See [`docs/PRODUCT_RESEARCH.md`](docs/PRODUCT_RESEARCH.md) for the full source
list, vector measurements behind each interpretation, and what is reconstructed.

## What is modelled

| Viewer node | Solids / parts | What it is |
|---|---:|---|
| `gs5_shell` | 1 body, 1 part | Bucket shell: pan, 20 deg reclined back, integrated headrest, swept shoulder wings (654.5 mm span), 420.8 mm rear shell plateau, harness slots on the Z = 804.3 mm centreline, raised centre spine, lower slotted side tabs |
| `gs5_mount` | 9 bodies, 7 parts | Rear mounting pad with 3X O8 centreline holes; left/right 67.9 mm bracket plates with 2X O9 + 2X O8 each; 390 mm floor skid (five slots); front base crossmember Z 71.5..151.8; two hollow pedestal pods topping out at 71.5; two rear gussets |
| `gs5_back_panels` | 24 bodies, 3 parts | Two 150 x 450 x 5 mm aluminium back panels, each with raised circular boss/hub/spokes, 4 large and 6 small fasteners |
| `gs5_seat_panels` | 10 bodies, 2 parts | Two 150 x 320 x 5 mm fluted aluminium seat-bottom panels, 4 fasteners each |
| `gs5_drive` | 20 bodies, 7 parts | 2 upper + 2 lower rear drive modules, 2 under-seat modules, 2 seven-blade fans, 4 raised GS-5 badges, 4 cable looms, 4 inline connectors |
| `gbelt_housing` | 33 bodies, 12 parts | 425 mm wedge hood (145 shell height), two 78.7 x 45.7 mm belt-exit bays at +/-80 mm with two rollers each, 2 mm end caps, logo plate, 4 plate screws, 8 flush tall-face fasteners, 3 top caps, 4 rubber feet, 2 belt-tail trims, 2 O24 x O16 underside cable grommets at Y = 42.6, 2 cable tails |
| `gbelt_logo` | 2 bodies, 2 parts | Raised G-BELT and SIMXPERIENCE wordmarks (first-party stroke font) |
| `gbelt_belts` (optional, not included with G-Belt) | 6 bodies, 3 parts | Two 72 x 290 mm red webbing tails, black label patches, folded end tabs |

**Totals:** 99 bodies / 34 unique parts as shipped; **105 bodies / 37 unique
parts** with the optional belt tails. GS-5 alone: 64 bodies / 20 parts. G-Belt
alone: 35 bodies / 14 parts as shipped (41 / 17 with optional belts).

### Exports

| File | Contents | Size / envelope |
|---|---|---|
| `exports/gs5.step` | GS-5 assembly, 74 solids | 654.5 x 667 x 1002 mm |
| `exports/gbelt.step` | G-Belt as shipped (cable tails included, optional belt tails omitted), 40 solids | 429 x 104.4 x 303.91 mm (device 151.1 mm) |
| `exports/gbelt-with-belts.step` | G-Belt + optional red belt tails, 46 solids | 429 x 104.4 x 403.55 mm |
| `exports/gs5-gbelt-stack.step` | GS-5 + G-Belt bolted together, no harness, 114 solids | 654.5 x 712.4 x 1002 mm |
| `exports/parts/*.step` | One STEP per unique part key (37 files) | GS-5 frame / G-Belt local frame |
| `exports/bom*.json` | Combined as shipped, with belts, GS-5, G-Belt | 34 / 37 / 20 / 14 rows |
| `exports/fit/fit-report.json` | 22 checks, envelopes, datums and the 35-callout register | `ok: true` |
| `exports/fit/clearance-zones.json` | Planning envelopes, tail hang, notes | - |
| `exports/metrics.json` | Shape metrics for assemblies and parts | - |

## Bill of materials

`exports/bom.json` aggregates the combined stack as shipped (no harness, 34
part keys); the three optional belt-tail keys are listed separately.

| Part key | Qty | Name |
|---|---:|---|
| `gbelt-bay-roller` | 4 | G-Belt belt-exit bay roller |
| `gbelt-cable` | 2 | G-Belt braided cable tail |
| `gbelt-cable-grommet` | 2 | G-Belt underside O24 x O16 cable-exit grommet (51.2 mm outer pair span) |
| `gbelt-endcap-left` | 1 | G-Belt left end cap (2 mm recessed side-hole plane) with two M6 side bracket holes |
| `gbelt-endcap-right` | 1 | G-Belt right end cap (2 mm recessed side-hole plane) with two M6 side bracket holes |
| `gbelt-foot` | 4 | G-Belt rubber foot |
| `gbelt-hood` | 1 | G-Belt wedge housing core (425 mm hole-plane width, 145 mm shell height, 100.8 mm shell depth) |
| `gbelt-logo-gbelt` | 1 | G-Belt raised G-BELT wordmark |
| `gbelt-logo-plate` | 1 | G-Belt raised logo plate on the rear-facing wedge face |
| `gbelt-logo-screw` | 4 | G-Belt logo plate button-head screw |
| `gbelt-logo-simxperience` | 1 | G-Belt raised SIMXPERIENCE wordmark |
| `gbelt-port-trim` | 2 | G-Belt optional belt-tail exit trim under the logo face |
| `gbelt-tall-fastener` | 8 | G-Belt tall-face flush screw and washer |
| `gbelt-top-screw` | 3 | G-Belt top cover screw cap |
| `gs5-back-panel` | 2 | GS-5 back pressure panel (5 mm aluminium plate, 150 x 450 mm) |
| `gs5-back-panel-screw` | 20 | GS-5 back pressure panel button-head fastener |
| `gs5-base-beam` | 1 | GS-5 front base crossmember, Z = 71.5..151.8 mm, with three centreline holes |
| `gs5-cable` | 4 | GS-5 rear drive-module cable loom |
| `gs5-connector` | 4 | GS-5 rear cable inline connector block |
| `gs5-drive-lower` | 2 | GS-5 lower rear drive module housing |
| `gs5-drive-seat` | 2 | GS-5 under-seat drive module housing |
| `gs5-drive-upper` | 2 | GS-5 upper rear drive module housing with fan recess |
| `gs5-fan` | 2 | GS-5 upper drive module cooling fan shroud, hub and 7-blade rotor |
| `gs5-floor-skid` | 1 | GS-5 supplied floor bracket / skid with five longitudinal adjustment slots |
| `gs5-gusset` | 2 | GS-5 rear triangular skid gusset |
| `gs5-module-badge` | 4 | GS-5 raised module badge lettering |
| `gs5-mount-pad` | 1 | GS-5 rear headrest mounting pad with three O8 (5/16 in) centreline G-Belt / headrest holes |
| `gs5-panel-boss` | 2 | GS-5 back pressure panel raised circular boss and hub |
| `gs5-pedestal` | 2 | GS-5 front floor pedestal pod, 71.5 mm tall, with lightening window |
| `gs5-rear-bracket-left` | 1 | GS-5 left rear mounting bracket plate (2X O9 main holes + 2X O8 secondary holes, 48.3 mm inset) |
| `gs5-rear-bracket-right` | 1 | GS-5 right rear mounting bracket plate (2X O9 main holes + 2X O8 secondary holes, 48.3 mm inset) |
| `gs5-seat-panel` | 2 | GS-5 seat-bottom pressure panel (5 mm aluminium plate, 150 x 320 mm) |
| `gs5-seat-panel-screw` | 8 | GS-5 seat pressure panel button-head fastener |
| `gs5-shell` | 1 | GS-5 monocoque shell with headrest, shoulder wings, harness slots and centre spine |
| `gbelt-belt` | 2 | G-Belt 72 mm red harness belt tail (optional, not included) |
| `gbelt-belt-pad` | 2 | G-Belt belt label / stitch patch (optional) |
| `gbelt-belt-tip` | 2 | G-Belt belt folded end tab (optional) |

## Datums, envelopes and checks

`simxperience_gs5_gbelt.envelopes()` returns the boxes and patterns a rig or
mount design needs (mm). Key values committed to
`exports/fit/clearance-zones.json`:

| Envelope / datum | Min (X, Y, Z) | Max (X, Y, Z) |
|---|---|---|
| `gs5_overall` | (-327.25, 0.0, 0.0) | (327.25, 667.0, 1002.0) |
| `gs5_skid` | (-195.0, 52.0, 0.0) | (195.0, 667.0, 10.0) |
| `gs5_gbelt_mount_pad` | (-48.0, 592.0, 733.0) | (48.0, 608.0, 950.0) |
| `gbelt_device_local` | (-214.5, 0.0, -75.55) | (214.5, 104.4, 75.55) |
| `gbelt_device_combined` | (-214.5, 608.0, 746.35) | (214.5, 712.4, 897.45) |
| `gbelt_tails_local` | (-136.0, 42.6, -328.0) | (136.0, 104.4, -38.0) |
| `combined_overall` | (-327.25, 0.0, 0.0) | (327.25, 712.4, 1002.0) |

`check_gs5_gbelt()` runs **22 checks** against the built geometry: GS-5
envelope, shell widths, 420.8 / 48.3 inset, 4X O9 main pattern (345 x 270 mm),
secondary pattern (355.6 x 252.4 mm), bracket length/top datum, 71.5 / 151.8
base crossmember, three O8 centreline clearance holes (36.5 / 100.6 / 50.8 mm),
four pressure panels, six drive modules/fans/looms, G-Belt envelope,
425/429/2 mm hole-plane geometry, 4X M6 side holes (39.2 / 111.8 / 16.6 mm),
2X M6 headrest holes (100.6 pitch / 18.4 mm lower height), belt exits 54.9 mm
above bottom, optional 72 mm belt tails within the 75 mm limit, cable exits
51.2 x 42.6 mm, logo depth stack-up to 104.4 mm, combined G-Belt-on-GS-5
alignment, assembly counts, the **35-of-35 callout register**, and published
product facts. The full report is in `exports/fit/fit-report.json`.

Use this model as a planning reference, not a certified drawing. The 345 x 270
mm GS-5 bracket pattern lies in the reclined bracket plane - look up
`gs5_mount_holes_world` / `gs5_secondary_holes_world` for world coordinates
before drilling anything.

## Repository layout

| Path | What it is |
|---|---|
| `src/simxperience_gs5_gbelt/params.py` | Every dimension as data: `Gs5Spec` / `GS5`, `GBeltSpec` / `GBELT` |
| `src/simxperience_gs5_gbelt/callouts.py` | Register of all 35 printed dimension callouts, metric/inch quirks and model values |
| `src/simxperience_gs5_gbelt/geom.py` | First-party build123d frame/sketch/slab/spline-tube helpers |
| `src/simxperience_gs5_gbelt/font.py` | First-party stroke font used for raised wordmarks and GS-5 badges |
| `src/simxperience_gs5_gbelt/body.py` | Geometry builders for both products and all parts |
| `src/simxperience_gs5_gbelt/model.py` | Instances, placement, unique parts, BOM, node/part-key mapping |
| `src/simxperience_gs5_gbelt/fit.py` | Envelopes, datums and 22 geometry/spec checks |
| `src/simxperience_gs5_gbelt/export.py` | Regenerates STEP, BOM, fit, clearance and metrics exports |
| `tools/generate_viewer.py` | Writes `models/gs5-gbelt.glb` and `viewer.json` |
| `docs/` | Viewer `index.html`, [`PRODUCT_RESEARCH.md`](docs/PRODUCT_RESEARCH.md), rendered images |
| `exports/` | Committed deliverables (STEP assemblies and 37 parts, BOMs, fit report, clearance zones, metrics, viewer HTML) |
| `models/` | Committed GLB viewer asset (`gs5-gbelt.glb`) |
| `tests/` | Geometry, callout audit, spec/fit, viewer and export regression tests |

Exports are committed: the `CAD` workflow reruns
`python -m simxperience_gs5_gbelt.export` and fails if the committed files
drift. The `Pages` workflow deploys `docs/` with the shared hardware-viewer
workflow.

## Licensing

Mixed-license repository following Fortney Manufacturing LLC policy:

- CAD reconstruction and CAD outputs (`exports/`, `models/`, geometry source
  `params.py`, `callouts.py`, `geom.py`, `font.py`, `body.py`, `fit.py`,
  `model.py`): **CERN-OHL-S-2.0** (`LICENSE`, `LICENSES/CERN-OHL-S-2.0.txt`)
- Python software (`export.py`, `tools/`, `tests/`, workflows):
  **GPL-3.0-only** (`LICENSES/GPL-3.0-only.txt`)
- Documentation (`README.md`, `docs/PRODUCT_RESEARCH.md`, policy documents,
  rendered images): **CC-BY-SA-4.0** (`LICENSES/CC-BY-SA-4.0.txt`)

See [`NOTICE`](NOTICE), [`TRADEMARKS.md`](TRADEMARKS.md),
[`GOVERNANCE.md`](GOVERNANCE.md), [`CONTRIBUTING.md`](CONTRIBUTING.md),
[`SECURITY.md`](SECURITY.md), [`COMMERCIAL_LICENSING.md`](COMMERCIAL_LICENSING.md)
and [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
