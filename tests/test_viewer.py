# SPDX-License-Identifier: GPL-3.0-only
"""Checks for the interactive hardware-viewer assets, manifest and exports."""
from __future__ import annotations

import json
import struct
from pathlib import Path

from simxperience_gs5_gbelt.model import NODES, NODE_ORDER

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "viewer.json"
MODELS = ROOT / "models"
GLB = MODELS / "gs5-gbelt.glb"
GBELT_NODES = ("gbelt_housing", "gbelt_logo", "gbelt_belts")
GS5_NODES = tuple(n for n in NODE_ORDER if n.startswith("gs5_"))


def _glb_json(path: Path) -> dict:
    blob = path.read_bytes()
    assert blob[:4] == b"glTF", f"{path} is not a binary GLB"
    chunk_length = struct.unpack_from("<I", blob, 12)[0]
    return json.loads(blob[20 : 20 + chunk_length])


def test_glb_contains_all_nodes_materials_and_geometry():
    assert GLB.is_file() and GLB.stat().st_size > 1_500_000
    doc = _glb_json(GLB)
    nodes = {n.get("name"): n for n in doc["nodes"] if n.get("name")}
    root = nodes["simxperience_gs5_gbelt"]
    assert "GS-5" in root["extras"]["product"] and "G-Belt" in root["extras"]["product"]
    children = [doc["nodes"][i]["name"] for i in root["children"]]
    assert children == list(NODE_ORDER)
    assert set(NODE_ORDER) == set(NODES) and len(NODE_ORDER) == 8
    meshes = doc["meshes"]
    for name in NODE_ORDER:
        node = nodes[name]
        mesh = meshes[node["mesh"]]
        assert len(mesh["primitives"]) >= 1, name
    # multi-material and multi-part layers
    assert len(meshes[nodes["gs5_shell"]["mesh"]]["primitives"]) >= 3  # sheet, rubber trim, black bolts
    assert len(meshes[nodes["gs5_back_panels"]["mesh"]]["primitives"]) >= 2
    housing = meshes[nodes["gbelt_housing"]["mesh"]]
    assert len(housing["primitives"]) >= 5
    mats = {m["name"] for m in doc["materials"]}
    assert all(name.startswith("gs5gbelt_") for name in mats)
    assert len(mats) >= 15
    for required in (
        "gs5gbelt_gs5_coated_sheet_aluminium",
        "gs5gbelt_panel_graphite_coated_aluminium",
        "gs5gbelt_gbelt_satin_black",
        "gs5gbelt_logo_brushed_silver",
        "gs5gbelt_harness_red_webbing",
        "gs5gbelt_harness_black_webbing",
        "gs5gbelt_drive_bronze_grey_casting",
    ):
        assert required in mats
    # accessors carry the merged positions for each primitive
    total_tris = 0
    for mesh in meshes:
        for prim in mesh["primitives"]:
            assert prim["mode"] == 4
            acc = doc["accessors"][prim["attributes"]["POSITION"]]
            assert acc["count"] > 0 and acc["min"] and acc["max"]
            total_tris += acc["count"] // 3
    assert total_tris > 30_000


def test_glb_material_colours_are_plausible():
    doc = _glb_json(GLB)
    mats = {m["name"]: m["pbrMetallicRoughness"] for m in doc["materials"]}
    red = mats["gs5gbelt_harness_red_webbing"]["baseColorFactor"]
    assert red[0] > 0.4 and red[0] > 4 * red[1] and red[0] > 4 * red[2]
    comp = mats["gs5gbelt_gs5_coated_sheet_aluminium"]["baseColorFactor"]
    assert max(comp[:3]) < 0.05
    panel = mats["gs5gbelt_panel_graphite_coated_aluminium"]
    assert panel["metallicFactor"] > 0.4 and 0.25 < sum(panel["baseColorFactor"][:3]) < 0.8
    logo = mats["gs5gbelt_logo_brushed_silver"]
    assert logo["metallicFactor"] > 0.8
    for name, pbr in mats.items():
        assert pbr["baseColorFactor"][3] == 1.0, name
        assert 0.0 <= pbr["metallicFactor"] <= 1.0
        assert 0.0 <= pbr["roughnessFactor"] <= 1.0


def test_manifest_controls_layers_and_build_outputs():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    assert manifest["schema"] == "fortney.hardware-viewer/v1"
    controls = {c["id"]: c for c in manifest["controls"]}
    assert set(controls) == {f"show_{node}" for node in NODE_ORDER}
    for node in NODE_ORDER:
        c = controls[f"show_{node}"]
        assert c["type"] == "checkbox" and c["label"] and c["section"]
        assert isinstance(c["default"], bool)
    assert controls["show_gbelt_belts"]["default"] is False
    assert all(controls[f"show_{n}"]["default"] is True for n in NODE_ORDER if n != "gbelt_belts")
    assert "not included" in controls["show_gbelt_belts"]["section"].lower()

    layers = manifest["layers"]
    assert len(layers) == 8
    assert {layer["node"] for layer in layers} == set(NODE_ORDER)
    for layer in layers:
        node = layer["node"]
        assert layer["glb"] == "models/gs5-gbelt.glb"
        assert layer["when"] == {f"show_{node}": True}
        assert 0.0 <= layer["explode"] <= 1.0
    assert next(l for l in layers if l["node"] == "gs5_shell")["explode"] == 0.0
    assert next(l for l in layers if l["node"] == "gbelt_belts")["explode"] > 0.5
    assert manifest["build"]["outputs"] == ["docs/index.html", "exports/simxperience-gs5-gbelt-viewer.html"]
    assert manifest["explode"]["enabled"] is True and manifest["explode"]["max_mm"] > 0
    assert manifest["camera"]["default_view"] == "front34"
    assert set(manifest["camera"]["views"]) >= {"front34", "rear", "side", "front"}


def test_page_metadata_is_consistent_with_the_published_numbers():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    page = manifest["page"]
    assert "GS-5" in page["title"] and "G-Belt" in page["title"]
    assert "654.5" in page["lead_html"] and "1002" in page["lead_html"]
    assert "429" in page["lead_html"] and "104.4" in page["lead_html"] and "151.1" in page["lead_html"]
    assert "345" in page["lead_html"] and "270" in page["lead_html"] and "100.6" in page["lead_html"]
    assert "not for fabrication" in page["lead_html"]
    assert "Unofficial" in page["note_html"] and "SimXperience" in page["note_html"]
    assert page["eyebrow"] == ["Open reference", "build123d", "CERN-OHL-S-2.0"]


def test_presets_cover_the_stack_gs5_and_gbelt_with_valid_control_values():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    controls = {c["id"] for c in manifest["controls"]}
    views = set(manifest["camera"]["views"])
    presets = {p["id"]: p for p in manifest["presets"]}
    assert len(presets) == 10
    for preset in presets.values():
        assert set(preset["controls"]) == controls
        assert preset["view"] in views
        assert preset["label"] and preset["description"]
        assert all(isinstance(v, bool) for v in preset["controls"].values())

    def visible(pid):
        return {k[5:] for k, v in presets[pid]["controls"].items() if v}

    assert visible("stack-complete") == set(GS5_NODES) | set(GBELT_NODES) - {"gbelt_belts"}
    assert visible("stack-rear") == visible("stack-complete") and presets["stack-rear"]["view"] == "rear"
    assert visible("stack-belts") == set(NODE_ORDER) and presets["stack-belts"]["view"] == "rear"
    assert visible("gs5-front") == set(GS5_NODES) and presets["gs5-front"]["view"] == "front34"
    assert visible("gs5-rear") == set(GS5_NODES) and presets["gs5-rear"]["view"] == "rear"
    assert visible("gs5-shell") == {"gs5_shell"}
    assert visible("gs5-drive") == {"gs5_shell", "gs5_drive"}
    assert visible("gbelt-rear") == set(GBELT_NODES) and presets["gbelt-rear"]["view"] == "rear"
    assert visible("gbelt-body") == {"gbelt_housing", "gbelt_logo"}
    assert visible("gbelt-side") == {"gbelt_housing", "gbelt_logo"} and presets["gbelt-side"]["view"] == "side"


def test_built_viewer_pages_exist_and_are_self_contained():
    for rel, minimum in (
        ("docs/index.html", 2_500_000),
        ("exports/simxperience-gs5-gbelt-viewer.html", 2_500_000),
    ):
        page = ROOT / rel
        assert page.is_file() and page.stat().st_size > minimum, rel
        text = page.read_text(encoding="utf-8", errors="ignore")
        assert "SimXperience" in text and "GS-5" in text and "G-Belt" in text
        assert "viewer" in text.lower()
        assert "base64" in text.lower() and "glb" in text.lower()
