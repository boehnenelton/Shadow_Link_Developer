#!/usr/bin/env python3
"""
Tool:          build_combat_data_registries.py
Description:   Generates and validates canonical BEJSON 105a data files for:
               1. shadow_link_combat_animations.105a.bejson (animation states, frame timing, hitboxes, hurtboxes)
               2. weapons_combat_registry.105a.bejson (weapon stats, reach, elemental affinity, cadence)
               3. projectile_combat_registry.105a.bejson (projectile speeds, flight mechanics, collision boxes)
Project:       Gaming_Editor_Asset_Development
Version:       1.0.0
Author:        Elton Boehnen · boehnenelton2024@gmail.com · boehnenelton2024.pages.dev · github.com/boehnenelton
License:       PolyForm-Noncommercial-1.0.0
RELATIONAL_ID: 1d2e3f4a-5b6c-7d8e-9f0a-1b2c3d4e5f6a
"""

import json
import os
import sys
from pathlib import Path

# Insert library path dynamically from local lib
DEV_DIR = Path(__file__).resolve().parent
REPO_ROOT = DEV_DIR.parent
LIB_DIR = REPO_ROOT / "lib"

sys.path.insert(0, str(LIB_DIR / "Gaming_Editors"))
sys.path.insert(0, str(LIB_DIR / "Graphics"))
sys.path.insert(0, str(LIB_DIR / "Core"))
sys.path.insert(0, str(LIB_DIR / "Standards"))
from lib_bejson_Gaming_Editors_validator import validate_gaming_editors_barrier

DATA_DIR = REPO_ROOT / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# 1. Shadow Link Top-Down Combat Animation States (105a)
# ---------------------------------------------------------------------------

def build_shadow_link_combat_animations() -> dict:
    fields = [
        {"name": "anim_id",                   "type": "string",  "field_uuid": "d1a10001-1111-4000-8000-000000000002"},
        {"name": "direction",                 "type": "string",  "field_uuid": "d1a10001-1111-4000-8000-000000000003"},
        {"name": "frame_count",               "type": "integer", "field_uuid": "d1a10001-1111-4000-8000-000000000004"},
        {"name": "frame_duration_ms",         "type": "integer", "field_uuid": "d1a10001-1111-4000-8000-000000000005"},
        {"name": "hitbox_active_start_frame", "type": "integer", "field_uuid": "d1a10001-1111-4000-8000-000000000006"},
        {"name": "hitbox_active_end_frame",   "type": "integer", "field_uuid": "d1a10001-1111-4000-8000-000000000007"},
        {"name": "hitbox_relative_box_json",  "type": "string",  "field_uuid": "d1a10001-1111-4000-8000-000000000008"},
        {"name": "damage_value",              "type": "number",  "field_uuid": "d1a10001-1111-4000-8000-000000000009"},
        {"name": "knockback_speed",           "type": "number",  "field_uuid": "d1a10001-1111-4000-8000-000000000010"},
        {"name": "stamina_cost",              "type": "number",  "field_uuid": "d1a10001-1111-4000-8000-000000000011"},
        {"name": "vfx_trigger_key",           "type": "string",  "field_uuid": "d1a10001-1111-4000-8000-000000000012"},
        {"name": "sfx_cue",                   "type": "string",  "field_uuid": "d1a10001-1111-4000-8000-000000000013"}
    ]

    values = [
        # Walk Cycles (No hitbox)
        ["d1000001-0001-4000-8000-000000000001", "walk_down",   "down",  4, 125, -1, -1, "[]", 0.0, 0.0, 0.0, "none", "sfx_footstep_stone"],
        ["d1000001-0002-4000-8000-000000000002", "walk_up",     "up",    4, 125, -1, -1, "[]", 0.0, 0.0, 0.0, "none", "sfx_footstep_stone"],
        ["d1000001-0003-4000-8000-000000000003", "walk_left",   "left",  4, 125, -1, -1, "[]", 0.0, 0.0, 0.0, "none", "sfx_footstep_stone"],
        ["d1000001-0004-4000-8000-000000000004", "walk_right",  "right", 4, 125, -1, -1, "[]", 0.0, 0.0, 0.0, "none", "sfx_footstep_stone"],

        # Sword Slashes (Top-Down Directional)
        ["d1000001-0005-4000-8000-000000000005", "slash_down",  "down",  4, 80, 1, 2, "[-12, 12, 24, 16]", 40.0, 4.0, 5.0, "vfx_blood_slash_arc_down", "sfx_sword_slash_01"],
        ["d1000001-0006-4000-8000-000000000006", "slash_up",    "up",    4, 80, 1, 2, "[-12, -24, 24, 16]", 40.0, 4.0, 5.0, "vfx_blood_slash_arc_up", "sfx_sword_slash_01"],
        ["d1000001-0007-4000-8000-000000000007", "slash_left",  "left",  4, 80, 1, 2, "[-24, -12, 16, 24]", 40.0, 4.0, 5.0, "vfx_blood_slash_arc_left", "sfx_sword_slash_01"],
        ["d1000001-0008-4000-8000-000000000008", "slash_right", "right", 4, 80, 1, 2, "[12, -12, 16, 24]",  40.0, 4.0, 5.0, "vfx_blood_slash_arc_right", "sfx_sword_slash_01"],

        # 360-Degree Dark Spin Attack
        ["d1000001-0009-4000-8000-000000000009", "dark_spin_attack", "all", 12, 42, 3, 10, "[-36, -36, 72, 72]", 95.0, 8.5, 20.0, "vfx_dark_spin_burst", "sfx_spin_whoosh_01"],

        # Archery Bow Shooting (Top-Down Directional)
        ["d1000001-0010-4000-8000-000000000010", "bow_shoot_down",  "down",  4, 65, 3, 3, "[0, 16, 8, 8]",  25.0, 2.0, 8.0, "spawn_shadow_arrow_down", "sfx_bow_loose_01"],
        ["d1000001-0011-4000-8000-000000000011", "bow_shoot_up",    "up",    4, 65, 3, 3, "[0, -16, 8, 8]", 25.0, 2.0, 8.0, "spawn_shadow_arrow_up", "sfx_bow_loose_01"],
        ["d1000001-0012-4000-8000-000000000012", "bow_shoot_left",  "left",  4, 65, 3, 3, "[-16, 0, 8, 8]", 25.0, 2.0, 8.0, "spawn_shadow_arrow_left", "sfx_bow_loose_01"],
        ["d1000001-0013-4000-8000-000000000013", "bow_shoot_right", "right", 4, 65, 3, 3, "[16, 0, 8, 8]",  25.0, 2.0, 8.0, "spawn_shadow_arrow_right", "sfx_bow_loose_01"]
    ]

    return {
        "Format": "BEJSON",
        "Format_Version": "105a",
        "Format_Creator": "Elton Boehnen",
        "Records_Type": ["GamingCombatAnimationState"],
        "Schema_Name": "Shadow_Link_Combat_Animations",
        "Schema_Version": "10501",
        "Fields": fields,
        "Values": values
    }


# ---------------------------------------------------------------------------
# 2. Weapons Combat Registry (105a)
# ---------------------------------------------------------------------------

def build_weapons_combat_registry() -> dict:
    fields = [
        {"name": "weapon_id",            "type": "string",  "field_uuid": "d2a20001-2222-4000-8000-000000000002"},
        {"name": "faction",              "type": "string",  "field_uuid": "d2a20001-2222-4000-8000-000000000003"},
        {"name": "category",             "type": "string",  "field_uuid": "d2a20001-2222-4000-8000-000000000004"},
        {"name": "base_damage",          "type": "number",  "field_uuid": "d2a20001-2222-4000-8000-000000000005"},
        {"name": "reach_px",             "type": "integer", "field_uuid": "d2a20001-2222-4000-8000-000000000006"},
        {"name": "swing_cadence_ms",     "type": "integer", "field_uuid": "d2a20001-2222-4000-8000-000000000007"},
        {"name": "block_absorption_pct", "type": "number",  "field_uuid": "d2a20001-2222-4000-8000-000000000008"},
        {"name": "elemental_affinity",   "type": "string",  "field_uuid": "d2a20001-2222-4000-8000-000000000009"},
        {"name": "sprite_key",           "type": "string",  "field_uuid": "d2a20001-2222-4000-8000-000000000010"},
        {"name": "projectile_ref",       "type": "string",  "field_uuid": "d2a20001-2222-4000-8000-000000000011"}
    ]

    values = [
        # Bad Guy Tri-Color Weapons
        ["d2000001-0001-4000-8000-000000000001", "shadow_blade",      "bad_guy_tri_color", "sword",   40.0, 28, 320,  0.0, "dark",  "item_shadow_blade_16x16",   "none"],
        ["d2000001-0002-4000-8000-000000000002", "recurve_void_bow",  "bad_guy_tri_color", "bow",     25.0, 320, 260, 0.0, "void",  "item_void_bow_16x16",       "shadow_arrow"],
        ["d2000001-0003-4000-8000-000000000003", "obsidian_shield",   "bad_guy_tri_color", "shield",  15.0, 16, 200,  1.0, "dark",  "item_obsidian_shield_16x16","none"],

        # Hyrule Forces Weapons
        ["d2000001-0004-4000-8000-000000000004", "master_broadsword", "hyrule_forces",     "sword",   45.0, 26, 340,  0.0, "holy",  "item_master_broadsword_16x16","none"],
        ["d2000001-0005-4000-8000-000000000005", "hyrule_halberd",    "hyrule_forces",     "halberd", 35.0, 38, 480,  0.2, "holy",  "item_hyrule_halberd_16x16", "none"],
        ["d2000001-0006-4000-8000-000000000006", "royal_kite_shield", "hyrule_forces",     "shield",  10.0, 14, 200,  0.9, "holy",  "item_royal_kite_shield_16x16","none"],
        ["d2000001-0007-4000-8000-000000000007", "sacred_light_staff","hyrule_forces",     "staff",   60.0, 240, 450, 0.0, "holy_radiance", "item_triforce_seal_16x16", "holy_light_beam"]
    ]

    return {
        "Format": "BEJSON",
        "Format_Version": "105a",
        "Format_Creator": "Elton Boehnen",
        "Records_Type": ["GamingWeaponCombatRecord"],
        "Schema_Name": "Weapons_Combat_Registry",
        "Schema_Version": "10501",
        "Fields": fields,
        "Values": values
    }


# ---------------------------------------------------------------------------
# 3. Projectile Combat Registry (105a)
# ---------------------------------------------------------------------------

def build_projectile_combat_registry() -> dict:
    fields = [
        {"name": "projectile_id",        "type": "string",  "field_uuid": "d3a30001-3333-4000-8000-000000000002"},
        {"name": "faction",              "type": "string",  "field_uuid": "d3a30001-3333-4000-8000-000000000003"},
        {"name": "flight_speed_px_s",    "type": "number",  "field_uuid": "d3a30001-3333-4000-8000-000000000004"},
        {"name": "collision_radius_px",  "type": "integer", "field_uuid": "d3a30001-3333-4000-8000-000000000005"},
        {"name": "max_range_px",         "type": "integer", "field_uuid": "d3a30001-3333-4000-8000-000000000006"},
        {"name": "pierce_limit",         "type": "integer", "field_uuid": "d3a30001-3333-4000-8000-000000000007"},
        {"name": "topdown_elevation_z",  "type": "number",  "field_uuid": "d3a30001-3333-4000-8000-000000000008"},
        {"name": "wake_particle_color",  "type": "string",  "field_uuid": "d3a30001-3333-4000-8000-000000000009"},
        {"name": "impact_dynamics_key",  "type": "string",  "field_uuid": "d3a30001-3333-4000-8000-000000000010"},
        {"name": "sfx_flight",           "type": "string",  "field_uuid": "d3a30001-3333-4000-8000-000000000011"}
    ]

    values = [
        ["d3000001-0001-4000-8000-000000000001", "shadow_arrow",     "bad_guy_tri_color", 480.0, 6, 360, 1,  8.0, "#DE2626", "projectile_impact_dynamics", "sfx_arrow_whistle"],
        ["d3000001-0002-4000-8000-000000000002", "blood_slash_wave", "bad_guy_tri_color", 320.0, 14, 120, 99, 4.0, "#DE2626", "projectile_impact_dynamics", "sfx_energy_cleave"],
        ["d3000001-0003-4000-8000-000000000003", "void_bomb_lob",    "bad_guy_tri_color", 180.0, 10, 140, 0, 16.0, "#000000", "projectile_impact_dynamics", "sfx_bomb_fuse"],
        ["d3000001-0004-4000-8000-000000000004", "royal_arrow",      "hyrule_forces",     460.0, 6, 340, 1,  8.0, "#F59E0B", "projectile_impact_dynamics", "sfx_arrow_whistle"],
        ["d3000001-0005-4000-8000-000000000005", "holy_light_beam",  "hyrule_forces",     640.0, 12, 280, 5, 10.0, "#FFFFFF", "projectile_impact_dynamics", "sfx_sacred_beam"]
    ]

    return {
        "Format": "BEJSON",
        "Format_Version": "105a",
        "Format_Creator": "Elton Boehnen",
        "Records_Type": ["GamingProjectileRecord"],
        "Schema_Name": "Projectile_Combat_Registry",
        "Schema_Version": "10501",
        "Fields": fields,
        "Values": values
    }


def main():
    print("Generating and validating BEJSON 105a combat registries...")

    files_to_build = {
        "shadow_link_combat_animations.105a.bejson": build_shadow_link_combat_animations(),
        "weapons_combat_registry.105a.bejson": build_weapons_combat_registry(),
        "projectile_combat_registry.105a.bejson": build_projectile_combat_registry(),
    }

    for fname, doc in files_to_build.items():
        out_path = DATA_DIR / fname
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(doc, f, indent=2)

        # Validate with Two-Tier Barrier
        res = validate_gaming_editors_barrier(out_path, is_file=True)
        if not res.valid:
            print(f"FAILED validation for {fname}: {res.errors}")
            sys.exit(1)
        print(f"Validated {fname}: OK (0 errors, Format 105a, UUIDv4 verified)")

    print("All combat data registries created and passed barrier validation.")

if __name__ == "__main__":
    main()
