<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Product research - SimXperience GS-5 G-Seat and G-Belt

Notes on where every number in `simxperience_gs5_gbelt` comes from, how each
printed dimension was interpreted, and which parts are this repository's
reconstruction. SimXperience's documents are linked, not redistributed. No
vendor CAD, vendor photos or vendor manuals are committed to this repository.

Every dimension callout from the two sheets and the drill template is listed in
machine-readable form in [`callouts.py`](../src/simxperience_gs5_gbelt/callouts.py)
and checked against the model as check 21 of
`simxperience_gs5_gbelt.fit.check_gs5_gbelt()`.

## What the products are

| Product | What it is | Published facts used here |
|---|---|---|
| **SimXperience GS-5 G-Seat** (SX-GS5-001) | Four-panel G-force body-pressure seat: two lower (seat-bottom) panels and two back panels pushed against the driver by industrial electric actuators. Built on a custom **Kirkey Series 47-style road-race seat** made from flat 5052 sheet aluminium, CNC-cut, bent and bolted: a thin centre back sheet, separate bolted headrest, overlay spine, two-segment bent shoulder wings, bolted side bolsters with triangular cut-outs and a folded seat pan. Sold with a supplied slotted L-channel floor bracket and centreline holes for direct G-Belt mounting. | 654.5 x 667 x 1002 mm envelope; 480.2 mm lower shell; 420.8 mm rear shell; 4X O9 THRU mounting pattern 345 x 270 mm; secondary pattern 355.6 x 252.4 mm; 48.3 mm bracket inset; 82.9 / 458.4 mm bracket datums; 71.5 mm bracket top / 151.8 mm seat-pan leading edge; 36.5 / 100.6 / 50.8 mm centreline-hole datums with O8 clearance holes; 75 lb product / 85 lb shipping; 4,000 updates/s. |
| **SimXperience G-Belt** (SX-SBT-001) | Dual-motor active seat-belt tensioner ("AccuMotion" controller family). Pulls on two shoulder harness tails under braking, cornering and bumps. Bolts directly to the GS-5 behind the headrest, or to other seats with the optional Universal Seat / T-bar mounts. | 429 x 104.4 x 151.1 mm envelope; 425.0 mm recessed hole-plane width with 2.0 mm side-hole recess; 4X M6 x 1 side bracket holes 39.2 mm from the seat face, 111.8 mm pitch, lower hole 16.6 mm above the housing bottom; 2X M6 x 1 headrest holes 100.6 mm (3.96 in) pitch, lower hole 18.4 mm above the bottom, 12 mm max insertion; belt exit 54.9 mm above the bottom; cable exits 42.6 mm behind the tall face and 51.2 mm overall width; 75 mm (3 in) max belt width; 2 motors; 2,000 updates/s; ~22 lb. |

> **Unofficial, not affiliated with SimXperience.** Names and marks belong to
> SimXperience or their respective owner and are used only to identify the
> hardware documented here. See [`TRADEMARKS.md`](../TRADEMARKS.md).

## Sources (linked, not redistributed)

| Document | Drawing / revision | URL |
|---|---|---|
| GS-5 G-Seat overall dimensions | `SX-GS5-ASM.A`, sheet 6 of 6, "Mounting Bracket Dimensions" | <https://simx.venuechief.com/files/imported/gs-5-g-seat-dimensions.pdf> (article: <https://www.simxperience.com/help/!/a/gs-5-g-seat-dimensions>) |
| GS-5 Quick Start Guide 1.0 (2018) | installation steps 9-13, supplied bracket, cover | <https://simx.venuechief.com/files/imported/gs-5-quick-start-guide.pdf> |
| GS-5 G-Seat Mounting - Stage Series Simulators | `SX-GS5-ASM.A`, sheet 5 of 6 | <https://simx.venuechief.com/files/imported/gs-5-g-seat-mounting-stage-series-simulators.pdf> |
| G-Belt Mounting Dimensions | `SX-SBT ASM.F`, sheet 9 of 10, revision F | <https://simx.venuechief.com/files/imported/g-belt-mounting-dimensions.pdf> |
| G-Belt Quick Start Guide | controller wiring, belt mounting notes | <https://simx.venuechief.com/files/imported/g-belt-quick-start-guide.pdf> |
| G-Belt Universal Seat Mount Installation | `SX-SBT-USM.A`, sheet 1 of 1, rev A | <https://simx.venuechief.com/files/imported/g-belt-universal-seat-mount-installation.pdf> |
| Stage Series G-Belt Mount Installation | `SX-SBT-TBM.A`, sheet 1 of 1, rev A | <https://simx.venuechief.com/files/imported/stage-series-g-belt-mount-installation.pdf> |
| G-Belt / GS-5 Headrest Drill Template | dated 4/17/20 | <https://simx.venuechief.com/files/imported/g-belt-drill-template.pdf> |
| GS-5 G-Seat product page | specifications and lifestyle photos | <https://www.simxperience.com/shop/sx-gs5-001-gs-5-g-seat-711> |
| G-Belt Dual Axis product page | specifications and lifestyle photos | <https://simxperience.com/shop/sx-sbt-001-g-belt-dual-axis-active-seat-belt-tensioning-system-712> |
| GS-5 forum weight answer | 75 lb product, 85 lb shipping | <https://www.simxperience.com/forum/gs-5-community-q-a-4/what-is-the-weight-of-the-gs-5-g-seat-292> |
| G-Belt forum weight discussion | ~22 lb working estimate | <https://www.simxperience.com/forum/g-belt-community-q-a-2/what-is-the-weight-of-the-g-belt-system-695> |

## GS-5 G-Seat - every callout on sheet 6/6

Sheet `SX-GS5-ASM.A` is A2 at 1:6 for the overall views and 1:4 for the rear
"MOUNTING BRACKET DIMENSIONS" detail (1 real mm = 0.70866 pt in the detail).
Metric callouts are bracketed, inches primary.

| # | Callout | Published value | How it is modelled / checked |
|---:|---|---|---|
| 1 | `1002 [39.45]` | 1002 mm overall height | exact GS-5 bbox Z 0..1002 |
| 2 | `667 [26.26]` | 667 mm overall depth | pan nose Y = 0 to upper rear drive module fan guard Y = 667 (floor bracket ends at Y = 544) |
| 3 | `654.5 [25.77]` | 654.5 mm across shoulder wings | bent wing sheet tips at X +/-327.25 |
| 4 | `480.2 [18.91]` | 480.2 mm lower shell width | recorded datum (pan is 425 mm wide over the bolsters, 420.8 mm back sheet) |
| 5 | `420.8 [16.57]` | 420.8 mm rear shell width | thin centre back sheet is exactly 420.8 mm wide (X +/-210.4) |
| 6 | `48.3 [1.90]` | 48.3 mm from rear shell edge to bracket plate inner edge | 420.8/2 - 48.3 = **162.1 mm**; bracket plate bbox X +/-162.1, probed |
| 7 | `345 [13.58]` | 345 mm main hole horizontal pitch | in-plane hole columns u = +/-172.5 mm |
| 8 | `270 [10.63]` | 270 mm main hole vertical pitch | in-plane rows v separated by 270 mm |
| 9 | `355.6 [14.00]` | 355.6 mm secondary hole horizontal pitch | u = +/-177.8 mm |
| 10 | `252.4 [9.94]` | 252.4 mm secondary hole vertical pitch | in-plane rows separated by 252.4 mm |
| 11 | `4X O0.35 [9] THRU` | four O9 THRU main holes | O9.0 THRU probed in both plates; 0.35 in = 8.89 mm, metric bracket 9 mm used |
| 12 | `82.9 [3.26]` | rear shell top reference to bracket top | Z = 800 - 82.9 = **717.1 mm** |
| 13 | `458.4 [18.05]` | bracket length | in-plane bracket v span 458.4 mm |
| 14 | `151.8 [5.98]` | front view, floor to seat pan leading lower edge | folded pan nose at Y = 0, lower front edge Z = **151.8 mm** |
| 15 | `71.5 [2.81]` | front view, floor to mounting bracket top | floor-bracket upright walls and both front bracket tops Z = **71.5 mm** |

### How the rear bracket sheet was read

PDF vectors at the 1:4 detail scale gave:

- rear shell edge at x = 1167.3 / 1465.5 pt -> 420.8 mm apart;
- bracket inner edges at x = 1201.5 / 1431.3 pt -> 48.3 mm inboard of the
  rear shell edges (so 420.8/2 - 48.3 = 162.1 mm);
- main hole columns x = 1194.2 / 1438.7 pt -> **345 mm**; rows y = 421.7 /
  613.0 pt -> 191.3 pt = **270 mm**; 26.7 mm below the bracket top;
- secondary hole columns x = 1190.4 / 1442.4 pt -> **355.6 mm**; rows y = 444.1
  / 622.9 pt -> **252.4 mm**; 58.3 mm below the bracket top;
- bracket top y = 402.8 pt, bottom y = 727.7 pt -> 458.4 mm;
- rear shell top reference y = 344.1 pt -> 82.9 mm above bracket top.

The 20 deg back recline and Z = 800 mm rear reference are reconstructed. In
this reconstruction the bracket patterns and length are kept **in-plane on the
reclined back plane**, so the lower bracket edge appears at world Z about
283.6 mm even though the in-plane length is exactly 458.4 mm. The world
coordinates of all eight bracket holes are in
`fit-report.json -> envelopes_mm -> gs5_mount_holes_world` /
`gs5_secondary_holes_world` and via `Gs5Spec.main_hole_world()` /
`secondary_hole_world()`.

For the 71.5 / 151.8 mm front-view heights, the vector lines around the right
edge of the front view gave y = 1047.5 pt as the floor (also the bottom of the
1002 mm dimension), y = 1013.8 pt as 71.5 mm above the floor, and y = 975.8 pt
as 151.8 mm above the floor. The line at 71.5 mm is the top of the separately
supplied **L-channel floor bracket** seen in the side view (floor plate
Y 85..544, upright walls at X +/-152 with three long slots per side). The line
at 151.8 mm belongs to the **folded seat pan leading lower edge** at Y = 0, not
to a crossmember: there is no continuous member bridging the two bracket walls
at that height in the drawing, the quick-start photos or the bare-seat review
photos. In the side view the floor bracket ends at Y = 544, well ahead of the
rearmost drive module at Y = 667.

### Sheet-aluminium (Kirkey-style) construction

The GS-5 catalog and installation photos show a padded cover over the seat.
Owner review photos of the bare seat (not redistributed here) show the
underlying structure is a **Kirkey Series 47-style aluminium road-race seat**,
not a moulded composite bucket:

- thin (~3 mm) black-coated 5052 sheet-aluminium panels, CNC-cut and bent;
- a flat centre back sheet about 420.8 mm wide between the shoulder wings;
- a **separate headrest sheet bolted on at the top seam** (visible bolts);
- an overlay centre spine running from the pan bight to the headrest;
- two **bent shoulder-wing segments per side** (30 deg inner, 55 deg outer)
  bringing the width out to 654.5 mm;
- **bolted side bolsters** with the characteristic triangular lightening
  cut-out, visible along the seat flanks;
- a **folded sheet seat pan** with a rolled front nose, plus rubber edge trim
  around the harness pass-through slots;
- the four pressure plates are flat 5 mm coated-aluminium plates with round
  puck knock-outs and button-head screws.

The model's sheet thickness (3 mm), bend lines, exact panel outlines, slot
sizes and bolt count are reconstructed from those photos and are not vendor
dimensions. Dimensions that are published (envelope, 420.8 back width, 654.5
wing span, 1002 height, 151.8 pan nose, 71.5 bracket top, hole patterns) are
held exactly.

## G-Belt - every callout on sheet 9/10

Sheet `SX-SBT ASM.F` is A3 at 1:4 (1 real mm = 0.70866 pt).

| # | Callout | Published value | How it was read and modelled |
|---:|---|---|---|
| 1 | `429.0 [16.89]` | 429.0 mm overall width | exact device bbox X +/-214.5 |
| 2 | `104.4 [4.11]` | 104.4 mm overall depth | tall face Y = 0 to logo lettering extreme Y = 104.4 (shell face 100.8 + plate 2.2 + letters 1.4) |
| 3 | `151.1 [5.95]` | 151.1 mm overall height | exact device bbox Z +/-75.55 = 145.0 shell + 3.05 top cap/foot each side |
| 4 | `425.0 [16.73]` | width across the recessed side mounting-hole planes | 425.0 mm hood core; 2 mm end caps each side reach 429.0 |
| 5 | `2.0 [0.08]` | side hole recess from cover edges | 2 mm end-cap thickness; O12 x 2 mm recessed counterbore around each M6 hole |
| 6 | `39.2 [1.54]` | side bracket hole from the tall face | Y = 39.2 mm, probed in hood |
| 7 | `111.8 [4.40]` | side bracket hole vertical pitch | Z = -55.9 / +55.9 mm, probed |
| 8 | `16.6 [0.65]` | lower side hole above housing bottom | -72.5 + 16.6 = **-55.9 mm** |
| 9 | `18.4 [0.72]` | lower headrest hole above housing bottom | -72.5 + 18.4 = **-54.1 mm**, probed |
| 10 | `100.6 [3.96]` | headrest hole vertical pitch | upper hole local Z = **+46.5 mm**; pitch 100.6 mm (not 4.0 in) |
| 11 | `54.9 [2.16]` | approximate perpendicular belt exit location, above housing bottom | tall-face belt-exit bays at Z = -72.5 + 54.9 = **-17.6 mm** |
| 12 | `42.6 [1.68]` | cable exit centreline from the tall face | underside cable holes at Y = **42.6 mm**, probed |
| 13 | `51.2 [2.02]` | cable exit overall width | two O24 grommets at X = +/-13.6 mm: 27.2 + 24.0 = **51.2 mm** |
| 14 | `2 HEADREST MOUNTING HOLES M6 THREAD, MAX SCREW INSERTION DEPTH 12mm` | 2X M6 blind thread, 12 mm deep | 2X O6.5 tap drill x 12 mm on centreline at local Z -54.1 / +46.5 |
| 15 | `4 SIDE BRACKET MOUNTING HOLES M6 THREAD, MAX SCREW INSERTION DEPTH 12mm (HOLES ARE RECESSED 2mm)` | 4X M6 blind thread, 12 mm deep, recessed 2 mm | 2 per end cap, O6.5 tap drill x 12 mm into hood, O12 x 2 mm recess in cap, probed |
| 16 | `MAX BELT WIDTH 3 INCHES [75mm]` | 75 mm maximum belt width | optional belt tails 72 mm; 78.7 mm belt-exit bays; tail ports 80 mm |

### How each G-Belt interpretation was derived

**Overall depth 104.4 mm.** In the side view the outer front face line is at
x = 894.2 pt, the tall face at 825.5..826.7 pt, a raised logo/cover plane at
x = 895.7..897.1 pt and front protrusions extend to the 104.4 mm envelope.
The 104.4 / 4.11 callout is in the bottom view from the tall face y = 615.2 to
the rear extreme y = 689.2 pt (74.0 pt = 104.4 mm). The model splits that
envelope into a 100.8 mm shell, a 2.2 mm logo plate and 1.4 mm raised lettering
so the overall depth is exact.

**Side hole recess 2.0, 425.0, 429.0.** Overall width is 429.0 mm; the side
mounting holes are recessed 2.0 mm from the cover edges. The pair of recessed
hole planes therefore spans 429.0 - 2 x 2.0 = 425.0 mm. The model's hood is
425.0 mm wide with a 2 mm end cap on each side; each side hole has an O12 x
2.0 mm deep recess in the cap, then a 12 mm deep O6.5 tap-drill hole in the
hood. The `425.0 [16.73]` and `2.0 [0.08]` callouts are therefore satisfied by
the same geometry.

**Headrest holes: 18.4 and 100.6, not symmetric.** In the tall-face view, the
two headrest hole centreline extension lines are at y = 380.4 and 451.7 pt
(71.3 pt = 100.6 mm). The shell bottom line is at y = 464.7 pt; the lower hole
is 13.0 pt = 18.4 mm above it. The top gap is about 18 pt = 25.4 mm plus line
thickness; `25.4 + 100.6 + 18.4 = 144.4 mm`, which is why the drawn shell is
about 144.4 mm high even though the side-hole arithmetic gives 16.6 + 111.8 +
16.6 = 145.0 mm. The model keeps the nominal 145.0 mm shell (for the three
side-hole callouts) and puts the headrest holes at Z = **-54.1** and
**+46.5 mm** (lower 18.4 mm above the -72.5 bottom, pitch 100.6 mm, 26.0 mm
below the +72.5 top). The pair is centred at **-3.8 mm**, not at mid-height.

**Belt exit 54.9 mm above the bottom.** The `APPROXIMATE PERPENDICULAR BELT
EXIT LOCATION [54.9] 2.16` dimension line at x = 607.1 pt runs from y = 464.7
(shell bottom) to y = 425.8 pt: 38.9 pt = 54.9 mm. It is a **height above the
housing bottom**, local Z = -72.5 + 54.9 = **-17.6 mm**. The tall-face view
shows the two rounded-rectangle belt openings at x = 342.2..398.0 and
455.6..511.4 pt -> 55.8 pt = **78.7 mm** wide, y = 414.2..446.6 pt -> 32.4 pt
= **45.7 mm** tall, centred on the tall face at **X = +/-80 mm**. Their drawn
centre (y = 430.4) is 48.4 mm above the bottom; the callout's "approximate"
54.9 mm sits 6.5 mm higher. The model uses the explicit 54.9 mm callout as the
bay centre (Z = -17.6), 78.7 x 45.7 mm, +/-80 mm, 12 mm deep, with two rollers
per bay. The optional red belt tails in product photos are displayed separately
through two slots under the logo face; those display slots are reconstructed
and are not the 54.9 mm callout feature.

**Cable exits 42.6 / 51.2.** In the bottom view the tall face is y = 615.2 pt
and the cable-exit centreline is y = 645.4 pt: 30.2 pt = **42.6 mm**. The two
exit features are concentric circle pairs centred at x = 415.25 and 438.3 pt
(23.05 pt = 32.5 mm apart in the drawing); the outer circle spans about 17 pt
= 24 mm, giving the printed outer width 51.2 mm. The model uses an O24 grommet
with an O16 hole on +/-13.6 mm centres: 27.2 + 24.0 = **51.2 mm**, at Y =
**42.6 mm** in the underside flat. Two braided tails O7 mm pass through.

**Depth/height of optional tails.** The belt tails are 72 mm wide (below the
75 mm maximum), 2.2 mm thick, 290 mm long from Z = -38 to Z = -328 mm. The
cable tails reach local Z = **-228.36 mm**. The device envelope check excludes
both sets of tails, so the published 429.0 x 104.4 x 151.1 mm envelope stays
exact; see the exported STEP sizes below.

### Belt-exit detail vs. product photos

The tall-face openings with rollers are the sheet's belt-exit mechanism
(dimensioned by the 54.9 mm callout). The optional belt tails in this project
are a **display reconstruction** based on the G-Belt product photo of the red
harness tails hanging below the logo face; they use two real cut-outs through
the lower hood behind the logo face. They are off by default in the viewer and
not included in the `gbelt.step` / `gs5-gbelt-stack.step` exports.

## G-Belt on the GS-5 - drill template 4/17/20 (4 callouts)

Template PDF is 1:1 letter landscape (72 pt/in). Measured directly:

| Feature | PDF position | Result |
|---|---|---|
| centreline x | 396.7 pt | all three holes on X = 0 |
| upper hole | y = 52.2 pt | Z = **919.2 mm** in the GS-5 frame (taken from the sheet's front view, scaled 0.4724 pt/mm) |
| middle hole | y = 196.2 pt | Z = **868.4 mm** |
| lowest hole | y = 477.6 pt | Z = **767.8 mm** |
| upper -> middle | 144.0 pt = 2.00 in | **50.8 mm** |
| middle -> lowest | 281.4 pt drawn / 100.6 mm nominal | **100.6 mm** (template prints `100.6 [4.0]`; 4.0 in is 101.6 mm, so the template's inch label is rounded/inconsistent - the G-Belt sheet itself prints `100.6 [3.96]`) |
| belt-exit centreline | dashed line y = 377.7 pt | Z = **804.3 mm**; lowest hole is 36.5 mm below it |
| hole diameter | note "THREE HOLES 5/16\" OR 8mm DIAMETER" | GS-5 pad holes modelled **O8.0 THRU**; 5/16 in = 7.94 mm |

The GS-5's three holes are clearance drills for the G-Belt's M6 screws, whose
threads are in the G-Belt's own tall-face holes (O6.5 tap drill x 12 mm in this
model). G-Belt mounts on the **middle + lowest** holes (100.6 mm apart); the
upper hole 50.8 mm above the middle is not used by the G-Belt.

### Combined mount

| Quantity | Value |
|---|---|
| GS-5 pair centre (middle + lowest) | (868.4 + 767.8) / 2 = **Z = 818.1 mm** |
| G-Belt pair centre in local frame | **Z = -3.8 mm** (from -54.1 and +46.5) |
| G-Belt local origin in GS-5 / world frame | `(0.0, 608.0, 821.9)` mm = 818.1 + 3.8 |
| G-Belt headrest holes in world | `(0, 608.0, 767.8)` and `(0, 608.0, 868.4)` - identical to the GS-5 lowest + middle holes |
| G-Belt device world Z range | **746.35 .. 897.45 mm** |
| Combined overall envelope | **654.5 x 712.4 x 1002 mm** |
| Optional belt tails lowest point | local Z -328.0 -> world Z **493.9 mm** |
| G-Belt cable tails lowest point | local Z **-228.36 mm** |

The 608.0 mm mounting-plane Y, flat rear pad (733..950 mm Z, 96 mm wide, 28 mm
deep) and 20 deg back recline are reconstructed. The Z values of all holes and
the G-Belt pair are measured from the sheet/template.

## What is modelled

### GS-5 G-Seat (90 placed bodies, 25 unique part designs)

| Viewer node | Parts | Details |
|---|---|---|
| `gs5_shell` | `gs5-back-shell` (1), `gs5-headrest` (1), `gs5-spine` (1), `gs5-seat-pan` (1), `gs5-side-bolster` (2), `gs5-wing-inner` (2), `gs5-wing-outer` (2), `gs5-harness-trim` (2), `gs5-sheet-bolt` (24) = 36 bodies, 9 parts | Bent 3 mm sheet-aluminium Kirkey-style seat: 420.8 mm wide curved back sheet with two harness slots (rubber edge trims); separate bolted headrest sheet up to Z 1002; overlay centre spine; folded pan skin with leading lower edge at Y = 0, Z 151.8 and underside at Z 96.5; two bolted side bolster sheets at X +/-213..216 with triangular cut-outs; four flat wing segments (inner 30 deg, outer 55 deg, tips at X +/-327.25); 6 headrest-seam, 12 bolster and 6 wing bolts. |
| `gs5_mount` | `gs5-mount-pad` (1), `gs5-rear-bracket-left/right` (2), `gs5-floor-bracket` (1), `gs5-front-bracket` (2) = 6 bodies, 5 parts | Rear pad (Y 580..608, Z 733..950) with 3X O8 THRU centreline clearance holes; two 67.9 mm reclined bracket plates at X +/-162.1..230 carrying 2X O9 + 2X O8 each; supplied bent L-channel floor bracket (floor plate Z 0..4, Y 85..544; upright walls at X +/-150..154 to Z 71.5 with three 203 mm slots and round holes per side); two hollow formed-sheet front brackets at X +/-177, Y 92..196, to Z 71.5 with slotted outer ear plates. |
| `gs5_back_panels` | `gs5-back-panel` (2), `gs5-back-panel-screw` (12) = 14 bodies, 2 parts | 150 x 450 x 5 mm flat graphite-coated aluminium plates with shallow circular puck knock-out grooves and two lead holes near the top, 6 button-head screws each. |
| `gs5_seat_panels` | `gs5-seat-panel` (2), `gs5-seat-panel-screw` (12) = 14 bodies, 2 parts | 150 x 320 x 5 mm flat graphite-coated plates at Z 277..282 with circular knock-out grooves near the bight, 6 screws each. |
| `gs5_drive` | `gs5-drive-upper` (2), `gs5-drive-lower` (2), `gs5-drive-seat` (2), `gs5-fan` (2), `gs5-module-badge` (4), `gs5-cable` (4), `gs5-connector` (4) = 20 bodies, 7 parts | Drive module casings, seven-blade fan ring/hub/rotor on the upper rear modules (reaching Y 667), under-seat boxes, raised GS-5 badges, spline-swept looms, inline connector blocks. |

### G-Belt (41 placed bodies including optional harness, 17 unique part designs)

| Viewer node | Parts | Details |
|---|---|---|
| `gbelt_housing` | `gbelt-hood` (1), `gbelt-endcap-left/right` (2), `gbelt-logo-plate` (1), `gbelt-logo-screw` (4), `gbelt-bay-roller` (4), `gbelt-top-screw` (3), `gbelt-foot` (4), `gbelt-tall-fastener` (8), `gbelt-port-trim` (2), `gbelt-cable-grommet` (2), `gbelt-cable` (2) | Wedge hood 425 mm core width, 145 mm shell height, 100.8 mm shell depth; two 78.7 x 45.7 x 12 mm belt-exit bays at X +/-80, Z -17.6 with two rollers each; two 2 mm end caps with O12 x 2 mm recessed side holes and O6.5 x 12 mm blind M6 tap holes; two O6.5 x 12 mm blind headrest holes at Z -54.1 / +46.5; two O16 cable holes at Y 42.6 with O24 x O16 grommets and braided tails; logo plate, 4 plate screws, 8 flush tall-face fasteners, 5 top seams, 3 slotted top caps, 4 rubber feet, 2 optional tail trims. |
| `gbelt_logo` | `gbelt-logo-gbelt` (1), `gbelt-logo-simxperience` (1) | Raised rear-facing first-party stroke lettering: G-BELT on the plate, SIMXPERIENCE above it. |
| `gbelt_belts` (optional, not included with the product) | `gbelt-belt` (2), `gbelt-belt-pad` (2), `gbelt-belt-tip` (2) | Two 72 mm red webbing tails 290 mm long, black label patches, folded end tabs. |

G-Belt device envelope excluding optional belt and cable tails is exact:
**429.0 x 104.4 x 151.1 mm**. Exported `exports/gbelt.step` includes the cable
tails (Z extent 303.91 mm, down to local Z = -228.36 mm);
`exports/gbelt-with-belts.step` reaches local Z = -328.0 mm (403.55 mm tall).

## Reconstructed details (not vendor dimensions)

- GS-5 sheet-aluminium construction: modelled sheet thickness (3 mm), back
  sheet contour, separate headrest curve, wing bend lines/angles/segments,
  side-bolster outline and triangular cut-outs, folded pan profile, harness
  slot sizes/positions, spine width, bolt positions and count, edge trims,
  pressure-plate knock-out groove pattern, hole positions (2 per plate) and
  screw count (6 per plate), front bracket hollow trapezoid outline and ear
  slots, floor bracket slot/hole layout, and panel positions.
- GS-5 drive module sizes, fan diameter (84 mm), under-seat boxes, cable
  routing, connector blocks, badge size and letter style; the 667 mm depth is
  tuned into the upper rear module/fan guard (the panels themselves would only
  reach ~640 mm).
- G-Belt wedge profile control points (60 mm top flat, 82/97 mm shoulder
  points, 100.8 mm front face, 44 mm front-face half-height, 59.5 mm bottom
  flat), corner radii, logo plate (330 x 62 x 2.2 mm, R12), wordmark sizing
  and stretch, belt-exit bay corner radius, roller positions, optional tail
  slots and tail lengths, cable tail route, top-cap/foot shapes, O8 secondary
  GS-5 hole diameter (pitch is published), fastener heads.
- G-Belt weight (~22 lb) is an owner-forum estimate; no drawing publishes it.
- Screw/bolt heads are simplified cylinders/button heads; thread form,
  helicoils, washers, internal actuators, motors, lead screws, belts, pulleys
  and electronics are not modelled.
- The GS-5 padded cover shown in lifestyle photography is not modelled; this is
  the bare, uncovered seat as dimensioned by SimXperience.

## Verification

`simxperience_gs5_gbelt.fit.check_gs5_gbelt()` builds the combined assembly
and probes the geometry for **22 checks**, all of which pass:

1. GS-5 published envelope 654.5 x 667 x 1002 mm.
2. GS-5 thin sheet-aluminium shell: 420.8 mm back sheet, 654.5 mm across the
   bent wings, 1002 mm headrest top, underside Z 96.5 mm; 36 sheet/bolt bodies
   with 3 mm sheet thickness.
3. 420.8 rear shell and 48.3 mm inset: bracket inner edges at X +/-162.1 mm.
4. 4X O9 THRU main holes, 345 x 270 mm in-plane pattern, probed in both plates.
5. Secondary 4X O8 pattern, 355.6 x 252.4 mm, probed in both plates.
6. Bracket in-plane length 458.4 mm, top at world Z 717.1 mm, 82.9 mm below
   the 800 mm rear reference.
7. Floor bracket Y 85..544 with upright walls and both front brackets topping
   at Z 71.50 mm, three 203 mm slots per wall; seat pan leading lower edge at
   Y = 0, Z 151.80 mm.
8. Three O8.0 clearance holes at Z 767.8 / 868.4 / 919.2 mm, belt-exit
   centreline Z 804.3 mm 36.5 mm above the lowest hole; 100.6 mm and 50.8 mm
   centreline pitches.
9. Four pressure panels present as valid 150 x 450 and 150 x 320 x 5 mm plates.
10. Six drive modules, two fans and four looms present.
11. G-Belt device envelope 429.0 x 104.4 x 151.1 mm (tails excluded).
12. G-Belt core width 425.0 mm, overall width 429.0 mm, 2 mm end caps and
    recessed O12 x 2 mm side-hole counterbores.
13. Four O6.5 blind side holes at Y 39.2 mm, Z +/-55.9 mm (111.8 mm pitch,
    lower hole 16.6 mm above bottom).
14. Two O6.5 blind headrest holes at Y 6 mm, Z -54.1 / +46.5 mm: 100.6 mm pitch
    and 18.4 mm lower-hole height.
15. Two 78.7 x 45.7 mm belt-exit bays at X +/-80 mm, Z -17.6 mm = 54.9 mm above
    the bottom, with 4 rollers.
16. Optional belt tails 72 mm <= 75 mm limit; 2 cut tail slots probed.
17. Cable exits: two O16 holes at Y 42.6 mm, X +/-13.6 mm, O24 grommets giving
    51.2 mm outer width.
18. Logo depth stack-up: front face 100.8, logo plate 100.8..103.0, lettering
    to 104.4 mm.
19. Combined G-Belt holes equal the GS-5 middle + lowest holes; combined
    envelope 654.5 x 712.4 x 1002 mm; G-Belt origin (0, 608, 821.9).
20. Assembly counts with optional belts: 90 GS-5 + 41 G-Belt = 131 instances,
    42 unique part keys.
21. **35 of 35 printed dimension callouts** in the register (GS-5 sheet 15,
    G-Belt sheet 16, drill template 4) match the model with zero failed rows.
22. Published product facts recorded (weights, update rates, motors, belt
    width).

Use this repository as a planning reference for rigs, mounts, clearances and
viewer mock-ups - **not as a certified drawing or for fabrication**.
