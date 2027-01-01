<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Third-Party Notices

First-party material is licensed as described in `NOTICE`. Third-party tools
and dependencies are **not** relicensed by the first-party licenses and are not
bundled here:

| Component | Use in this repo | Third-party terms |
|---|---|---|
| [build123d](https://github.com/gumyr/build123d) | CAD modelling (via `fortney-cad`) | Apache-2.0 |
| OpenCascade (OCP / OCCT) | Geometry kernel (via `build123d`) | LGPL-2.1 with OCCT exception |
| [fortney-cad](https://github.com/FortneyManufacturingLLC/fortney-cad) | STEP export and shape metrics toolkit | see upstream repository |
| [uv](https://docs.astral.sh/uv/) | Python environment and lockfile | Apache-2.0 / MIT |
| pytest | Tests | MIT |
| numpy, pygltflib | GLB generation for the hardware viewer (`tools/`) | BSD-3-Clause / MIT |
| [hardware-viewer](https://github.com/FortneyManufacturingLLC/hardware-viewer) | Shared viewer shell/engine embedded into `docs/index.html` and `exports/simxperience-gs5-gbelt-viewer.html` | GPL-3.0-only (engine); brand marks all rights reserved; embedded in the viewer HTML by its own builder |

## Product information

SimXperience's dimension sheets (`SX-GS5-ASM.A` sheets 5-6 of 6, `SX-SBT
ASM.F` sheet 9 of 10), the G-Belt / GS-5 headrest drill template (4/17/20),
the GS-5 and G-Belt quick start guides, the Universal Seat / T-bar mount
instructions and product pages were consulted for dimensions and layout and
are linked (not redistributed) in `docs/PRODUCT_RESEARCH.md`. SimXperience,
GS-5, G-Belt, AccuMotion and related marks belong to SimXperience. No vendor
CAD, vendor photos, vendor manuals or other third-party files are
redistributed in this repository.

## First-party re-use

The viewer generator in `tools/generate_viewer.py`, the stroke font in
`src/simxperience_gs5_gbelt/font.py` and the repository policy documents
follow the conventions of Fortney Manufacturing's own CAD repositories
(`rsl-speedwoofer-10s-mkii`, `simxperience-controller`, `tk-racing-pro`,
`sim-rig`) and the `fortney-cad` product template (first-party work;
GPL-3.0-only for scripts, CC-BY-SA-4.0 for docs).

Add a row here with source and license before adding any third-party CAD,
images or code.
