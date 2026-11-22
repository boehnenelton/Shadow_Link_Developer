#!/usr/bin/env python3
"""
Tool:          export_ss2_compatible_pack.py
Description:   Exports 1x-scale sprite/VFX assets into separated raw image and Base64
               data file sections, generates Base64 sprites manifests, and 2.0.0-105
               MFDB-compatible BEJSON combat registries for Shadow_Link_Awakening (SS2).
Project:       Gaming_Editor_Asset_Development
Version:       1.1.0
Author:        Elton Boehnen · boehnenelton2024@gmail.com · boehnenelton2024.pages.dev · github.com/boehnenelton
License:       PolyForm-Noncommercial-1.0.0
RELATIONAL_ID: 7a8b9c0d-1e2f-4a3b-8c4d-5e6f7a8b9c0d
Release_Version: 300
"""

import json
import os
import shutil
import sys
from pathlib import Path
from PIL import Image

# Dynamic paths anchored to SCRIPT_PATH
DEV_DIR = Path(__file__).resolve().parent
REPO_ROOT = DEV_DIR.parent
LIB_DIR = REPO_ROOT / "lib"

sys.path.insert(0, str(LIB_DIR))
sys.path.insert(0, str(LIB_DIR / "Core"))
sys.path.insert(0, str(LIB_DIR / "Graphics"))
sys.path.insert(0, str(LIB_DIR / "Gaming_Editors"))

from lib_bejson_asset_base64_converter import (
    export_asset_dual,
    build_sprites_manifest_105a,
)

DATA_DIR = REPO_ROOT / "data"
EXPORTS_DIR = REPO_ROOT / "exports" / "bad_guy_tri_color"
SS2_PACK_DIR = REPO_ROOT / "exports" / "ss2_compatible"

SPRITE_SPECS = [
    ("shadow_link_bow_sheet_32x32", "sprites", (128, 128), "DIRECTIONAL_4WAY", 32, 32, 16),
    ("shadow_arrow_flight_32x32", "sprites", (128, 32), "PROJECTILE_LOOP", 32, 32, 4),
    ("vfx_arrow_impact_dynamics_48x48", "vfx", (192, 192), "VFX_IMPACT_MATRIX", 48, 48, 16),
]

REGISTRY_META = {
    "shadow_link_combat_animations.105a.bejson": {
        "pk_field": "anim_uuid",
        "pk_uuid": "d1a10001-1111-4000-8000-000000000001",
        "type_field": "anim_record_type",
        "domain_field": "direction",
        "write_owner": "lib_bejson_Gaming_bejson_assets.js",
    },
    "weapons_combat_registry.105a.bejson": {
        "pk_field": "wpn_uuid",
        "pk_uuid": "d2a20001-2222-4000-8000-000000000001",
        "type_field": "wpn_record_type",
        "domain_field": "category",
        "write_owner": "lib_bejson_Gaming_inventory_manager.js",
    },
    "projectile_combat_registry.105a.bejson": {
        "pk_field": "proj_uuid",
        "pk_uuid": "d3a30001-3333-4000-8000-000000000001",
        "type_field": "proj_record_type",
        "domain_field": "faction",
        "write_owner": "lib_bejson_Gaming_projectile_physics.js",
    },
    "projectile_impact_dynamics.105a.bejson": {
        "pk_field": "imp_uuid",
        "pk_uuid": "c4a5b6c7-4444-4000-8000-000000000000",
        "type_field": "imp_record_type",
        "domain_field": "penetration_behavior",
        "write_owner": "lib_bejson_Gaming_projectile_physics.js",
    },
}

SFX_MAP = {
    "sfx_footstep_stone": "bush_cut",
    "sfx_sword_slash_01": "sword_slash",
    "sfx_spin_whoosh_01": "spin_attack",
    "sfx_bow_loose_01": "bow_loose",
    "sfx_arrow_whistle": "arrow_whistle",
    "sfx_flesh_pierce_01": "flesh_pierce",
    "sfx_stone_chink_01": "pot_break",
    "sfx_wood_thud_01": "enemy_hit",
    "sfx_metal_clang_01": "enemy_hit",
    "sfx_sacred_glass_01": "dark_aura",
    "sfx_water_plop_01": "bush_cut",
    "sfx_energy_cleave": "sword_slash",
    "sfx_bomb_fuse": "enemy_death",
    "sfx_sacred_beam": "dark_aura",
}


def export_sprites_dual_sections() -> None:
    """Exports raw images to raw_images/ and Base64 converted data to base64_data/."""
    legacy_assets_dir = SS2_PACK_DIR / "assets"
    raw_images_dir = SS2_PACK_DIR / "raw_images"
    base64_data_dir = SS2_PACK_DIR / "base64_data"

    manifest_records = []

    for stem, subdir, target_size, sheet_type, fw, fh, total_frames in SPRITE_SPECS:
        raw_subdir = raw_images_dir / subdir
        b64_subdir = base64_data_dir / subdir
        legacy_subdir = legacy_assets_dir / subdir

        raw_subdir.mkdir(parents=True, exist_ok=True)
        b64_subdir.mkdir(parents=True, exist_ok=True)
        legacy_subdir.mkdir(parents=True, exist_ok=True)

        svg_src = EXPORTS_DIR / f"{stem}.svg"
        png_src = EXPORTS_DIR / f"{stem}.png"

        # 1. Process SVG
        if svg_src.exists():
            shutil.copy2(svg_src, raw_subdir / f"{stem}.svg")
            shutil.copy2(svg_src, legacy_subdir / f"{stem}.svg")
            export_asset_dual(
                svg_src,
                f"{stem}.svg",
                raw_subdir,
                b64_subdir,
                slug=stem,
                metadata={"sheet_type": sheet_type, "target_size": list(target_size)},
            )

        # 2. Process PNG (1x rescaled)
        if png_src.exists():
            with Image.open(png_src) as img:
                resized = img.resize(target_size, Image.Resampling.NEAREST)
                target_png = raw_subdir / f"{stem}.png"
                resized.save(target_png)
                # Legacy mirror
                shutil.copy2(target_png, legacy_subdir / f"{stem}.png")

            # Convert to Base64 data file
            dual_info = export_asset_dual(
                target_png,
                f"{stem}.png",
                raw_subdir,
                b64_subdir,
                slug=stem,
                metadata={
                    "sheet_type": sheet_type,
                    "target_size": list(target_size),
                    "frame_width": fw,
                    "frame_height": fh,
                    "total_frames": total_frames,
                },
            )

            manifest_records.append({
                "slug": stem,
                "data_uri": dual_info["data_uri"],
                "spr_animation_sheet_type": sheet_type,
                "frame_width": fw,
                "frame_height": fh,
                "total_frames": total_frames,
            })

    # 3. Build Base64 Sprites Manifest
    if manifest_records:
        manifest_path = base64_data_dir / "manifests" / "sprites_base64_manifest.105a.bejson"
        build_sprites_manifest_105a(manifest_records, manifest_path)
        # Also copy to data/sprites/ for direct game engine drop-in
        game_data_sprites = SS2_PACK_DIR / "data" / "sprites"
        game_data_sprites.mkdir(parents=True, exist_ok=True)
        shutil.copy2(manifest_path, game_data_sprites / "sprites_manifest.105a.bejson")


def convert_registry(src_path: Path, dst_path: Path, meta: dict) -> None:
    with open(src_path, "r", encoding="utf-8") as f:
        doc = json.load(f)

    record_type = doc["Records_Type"][0]
    new_fields = [
        {
            "name": meta["pk_field"],
            "type": "string",
            "required": True,
            "primary_key": True,
            "field_uuid": meta["pk_uuid"],
        },
        {
            "name": meta["type_field"],
            "type": "string",
            "required": True,
            "enum": [record_type],
        },
    ]

    for field in doc["Fields"]:
        f_copy = dict(field)
        f_copy["required"] = True
        new_fields.append(f_copy)

    new_values = []
    for row in doc["Values"]:
        pk_val = row[0]
        rest = [SFX_MAP.get(v, v) if isinstance(v, str) else v for v in row[1:]]
        if src_path.name == "weapons_combat_registry.105a.bejson" and rest[0] == "recurve_void_bow":
            rest[0] = "dark_bow"
        new_row = [pk_val, record_type, *rest]
        assert len(new_row) == len(new_fields), f"Row length mismatch in {src_path.name}"
        new_values.append(new_row)

    converted = {
        "Format": "BEJSON",
        "Format_Version": "105a",
        "Format_Creator": "Elton Boehnen",
        "Schema_Version": "2.0.0-105",
        "Parent_Hierarchy": "../manifest/105a.mfdb.bejson",
        "Write_Owner_Module": meta["write_owner"],
        "Primary_Key_Field": meta["pk_field"],
        "Type_Discriminator_Field": meta["type_field"],
        "Domain_Type_Field": meta["domain_field"],
        "Records_Type": doc["Records_Type"],
        "Schema_Name": doc.get("Schema_Name", src_path.stem),
        "Fields": new_fields,
        "Values": new_values,
    }

    dst_path.parent.mkdir(parents=True, exist_ok=True)
    with open(dst_path, "w", encoding="utf-8") as f:
        json.dump(converted, f, indent=2)


def main() -> None:
    export_sprites_dual_sections()
    combat_out = SS2_PACK_DIR / "data" / "combat"
    for fname, meta in REGISTRY_META.items():
        convert_registry(DATA_DIR / fname, combat_out / fname, meta)
    print(f"Exported SS2-compatible pack with raw images and Base64 data to {SS2_PACK_DIR}")


if __name__ == "__main__":
    main()
