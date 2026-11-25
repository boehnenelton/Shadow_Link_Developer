#!/usr/bin/env python3
# ==============================================================================
# Map Editor Procedural Generator CLI | Targeted Chunk Synthesis & Verification
# Version 1.0.0 | Date Created: 2026-11-25
# Author: Elton Boehnen · boehnenelton2024@gmail.com · boehnenelton2024.pages.dev · github.com/boehnenelton
# License: PolyForm Noncommercial License 1.0.0 (PolyForm-Noncommercial-1.0.0)
# RELATIONAL_ID: CLI_MAP_EDITOR_PROCGEN_105_V100
# ==============================================================================

from __future__ import annotations

import os
import sys
import json
import uuid
import logging
import argparse
import datetime
from typing import Any, Dict, List, Optional

if sys.version_info < (3, 10):
    sys.stderr.write("[X] python 3.10+ is required to run procgen_cli.py\n")
    sys.exit(20)

SCRIPT_DIRECTORY_PATH = os.path.dirname(os.path.abspath(__file__))
LIBRARY_DIRECTORY_PATH = os.path.join(SCRIPT_DIRECTORY_PATH, "lib")
CONFIG_DIRECTORY_PATH = os.path.join(SCRIPT_DIRECTORY_PATH, "config")
TARGET_STATE_FILE_PATH = os.path.join(CONFIG_DIRECTORY_PATH, "procgen_target_state.105a.bejson")

for library_family_name in ("", "Core", "Standards", "Graphics", "Gaming_Editors", "AI_Core"):
    candidate_library_path = os.path.normpath(os.path.join(LIBRARY_DIRECTORY_PATH, library_family_name))
    if os.path.isdir(candidate_library_path) and candidate_library_path not in sys.path:
        sys.path.insert(0, candidate_library_path)

from lib_bejson_Core_bejson_core import bejson_core_atomic_write
from lib_bejson_Core_bejson_validator import validate_bejson
from lib_bejson_Gaming_Editors_validator import validate_gaming_editors_barrier
from map_editor_core import (
    resolve_doc_field_map,
    load_game_levels,
    list_chunk_files,
    load_chunk_data,
    save_chunk_data,
    load_tile_assets,
)
from map_editor_procgen import (
    load_biome_catalog,
    generate_targeted_chunk,
    render_chunk_ascii_preview,
    TILE_ID_ASCII_GLYPH_MAP,
)

# Deterministic Exit Codes
EXIT_OK = 0
EXIT_TARGET_FAILURE = 1
EXIT_SYNTAX_FAILURE = 2
EXIT_ENV_FAILURE = 20
EXIT_SCHEMA_FAILURE = 30

# 49-Column Terminal Width Discipline
DIVIDER_49 = "=" * 49
SUBDIVIDER_49 = "-" * 49

cli_output_logger = logging.getLogger("ProcGenCLI")
if not cli_output_logger.handlers:
    stdout_handler = logging.StreamHandler(sys.stdout)
    stdout_handler.setFormatter(logging.Formatter("%(message)s"))
    cli_output_logger.addHandler(stdout_handler)
    cli_output_logger.setLevel(logging.INFO)


def emit_line(message_text: str = "") -> None:
    """Emit a single terminal line via structured stdout logger."""
    cli_output_logger.info(message_text)


def load_persistent_target_state() -> Dict[str, Any]:
    """Load persistent target chunk context from Format 105a BEJSON state file."""
    default_state = {
        "target_level_slug": "overworld_grid",
        "target_coord_x": 0,
        "target_coord_y": 0,
        "target_biome_slug": "forest",
        "target_algorithm_mode": "auto",
        "target_chunk_filepath": "",
    }
    if not os.path.isfile(TARGET_STATE_FILE_PATH):
        return default_state
    try:
        with open(TARGET_STATE_FILE_PATH, "r", encoding="utf-8") as state_handle:
            state_doc = json.load(state_handle)
        field_map = resolve_doc_field_map(state_doc)
        values_list = state_doc.get("Values", [])
        if not values_list:
            return default_state
        row = values_list[0]
        return {
            "target_level_slug": row[field_map["target_level_slug"]] if "target_level_slug" in field_map else "overworld_grid",
            "target_coord_x": int(row[field_map["target_coord_x"]]) if "target_coord_x" in field_map else 0,
            "target_coord_y": int(row[field_map["target_coord_y"]]) if "target_coord_y" in field_map else 0,
            "target_biome_slug": row[field_map["target_biome_slug"]] if "target_biome_slug" in field_map else "forest",
            "target_algorithm_mode": row[field_map["target_algorithm_mode"]] if "target_algorithm_mode" in field_map else "auto",
            "target_chunk_filepath": row[field_map["target_chunk_filepath"]] if "target_chunk_filepath" in field_map else "",
        }
    except Exception:
        return default_state


def save_persistent_target_state(target_state_dict: Dict[str, Any]) -> None:
    """Atomically persist target chunk state in Format 105a BEJSON."""
    os.makedirs(CONFIG_DIRECTORY_PATH, exist_ok=True)
    utc_now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    bejson_state_doc = {
        "Format": "BEJSON",
        "Format_Version": "105a",
        "Format_Creator": "Elton Boehnen",
        "Records_Type": ["ProcGenTargetContext"],
        "Fields": [
            {"name": "target_level_slug", "type": "string", "field_uuid": "a1b2c3d4-2222-4000-8000-000000000001"},
            {"name": "target_coord_x", "type": "integer", "field_uuid": "a1b2c3d4-2222-4000-8000-000000000002"},
            {"name": "target_coord_y", "type": "integer", "field_uuid": "a1b2c3d4-2222-4000-8000-000000000003"},
            {"name": "target_biome_slug", "type": "string", "field_uuid": "a1b2c3d4-2222-4000-8000-000000000004"},
            {"name": "target_algorithm_mode", "type": "string", "field_uuid": "a1b2c3d4-2222-4000-8000-000000000005"},
            {"name": "target_chunk_filepath", "type": "string", "field_uuid": "a1b2c3d4-2222-4000-8000-000000000006"},
            {"name": "updated_utc_timestamp", "type": "string", "field_uuid": "a1b2c3d4-2222-4000-8000-000000000007"},
        ],
        "Values": [
            [
                str(uuid.uuid4()),
                str(target_state_dict.get("target_level_slug", "overworld_grid")),
                int(target_state_dict.get("target_coord_x", 0)),
                int(target_state_dict.get("target_coord_y", 0)),
                str(target_state_dict.get("target_biome_slug", "forest")),
                str(target_state_dict.get("target_algorithm_mode", "auto")),
                str(target_state_dict.get("target_chunk_filepath", "")),
                utc_now,
            ]
        ],
    }
    bejson_core_atomic_write(TARGET_STATE_FILE_PATH, bejson_state_doc)


def build_argument_parser() -> argparse.ArgumentParser:
    """Build CLI argument parser before any directory mutation."""
    parser = argparse.ArgumentParser(
        prog="procgen_cli.py",
        description="Targeted Chunk Procedural & AI_Core Generator CLI (49-Col Standard)",
    )
    parser.add_argument("-v", "--version", action="store_true", help="Display tool version")
    parser.add_argument("--about", action="store_true", help="Display author credit and license")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON output")

    # Discovery commands
    parser.add_argument("--list-biomes", action="store_true", help="List available biome presets")
    parser.add_argument("--list-tiles", action="store_true", help="List tile catalog with ASCII glyphs")
    parser.add_argument("--list-chunks", action="store_true", help="List available chunk BEJSON files")

    # Persistent Target Context
    parser.add_argument("--set-target", action="store_true", help="Persist target level/chunk/biome context")
    parser.add_argument("--show-target", action="store_true", help="Display active target chunk context")
    parser.add_argument("--clear-target", action="store_true", help="Reset persistent target context")

    # Target selection
    parser.add_argument("--level", type=str, default=None, help="Target level slug (e.g. overworld_grid, shadow_cave)")
    parser.add_argument("-x", "--coord-x", type=int, default=None, help="Target chunk grid X coordinate")
    parser.add_argument("-y", "--coord-y", type=int, default=None, help="Target chunk grid Y coordinate")
    parser.add_argument("--chunk-file", type=str, default=None, help="Existing chunk BEJSON file to target")

    # Generation parameters
    parser.add_argument("--generate", action="store_true", help="Run procedural generation on targeted chunk")
    parser.add_argument("--biome", type=str, default=None, help="Biome preset slug (forest, cave, castle, desert_sand, etc.)")
    parser.add_argument(
        "--algorithm",
        type=str,
        choices=["auto", "organic_cluster", "cellular_cave", "bsp_rooms", "ai_prompt"],
        default=None,
        help="Procedural synthesis algorithm",
    )
    parser.add_argument("--seed", type=int, default=None, help="Deterministic RNG seed integer")
    parser.add_argument("--cluster-density", type=float, default=1.0, help="Cluster density multiplier (0.25-2.5)")
    parser.add_argument("--scatter-rate", type=float, default=1.0, help="Decor scatter rate multiplier (0.0-3.0)")
    parser.add_argument("--wall-ratio", type=float, default=0.42, help="Cellular cave initial wall ratio (0.20-0.65)")
    parser.add_argument("--carve-path", action="store_true", help="Force meandering trail across chunk")
    parser.add_argument("--perimeter-walls", action="store_true", help="Enforce solid outer perimeter walls")

    # AI_Core prompt parameters
    parser.add_argument("--prompt", type=str, default=None, help="Natural language prompt for AI_Core chunk generation")
    parser.add_argument("--live-ai", action="store_true", help="Dispatch live Gemini REST call via AI_Core")
    parser.add_argument("--model", type=str, default="Gemini_3_6_Flash", help="AI_Core model Name_Case or ID")

    # Output & persistence
    parser.add_argument("--preview", action="store_true", help="Render 49-col ASCII preview of generated chunk")
    parser.add_argument("--save", action="store_true", help="Atomically validate and write generated chunk to disk")
    parser.add_argument("--dry-run", action="store_true", help="Validate generated chunk in-memory without writing file")
    return parser


def main() -> int:
    parser = build_argument_parser()
    parsed_args = parser.parse_args()

    if parsed_args.version:
        emit_line("Map Editor ProcGen CLI v1.0.0 (PKG 101)")
        return EXIT_OK

    if parsed_args.about:
        emit_line(DIVIDER_49)
        emit_line(" MAP EDITOR PROCEDURAL GENERATOR CLI V1.0.0")
        emit_line(SUBDIVIDER_49)
        emit_line(" Author : Elton Boehnen")
        emit_line(" Email  : boehnenelton2024@gmail.com")
        emit_line(" Web    : boehnenelton2024.pages.dev")
        emit_line(" GitHub : github.com/boehnenelton")
        emit_line(" License: PolyForm-Noncommercial-1.0.0")
        emit_line(DIVIDER_49)
        return EXIT_OK

    if parsed_args.clear_target:
        if os.path.isfile(TARGET_STATE_FILE_PATH):
            os.remove(TARGET_STATE_FILE_PATH)
        emit_line("[✓] TARGET CONTEXT CLEARED")
        return EXIT_OK

    active_state = load_persistent_target_state()

    if parsed_args.set_target:
        if parsed_args.level is not None:
            active_state["target_level_slug"] = parsed_args.level
        if parsed_args.coord_x is not None:
            active_state["target_coord_x"] = parsed_args.coord_x
        if parsed_args.coord_y is not None:
            active_state["target_coord_y"] = parsed_args.coord_y
        if parsed_args.biome is not None:
            active_state["target_biome_slug"] = parsed_args.biome
        if parsed_args.algorithm is not None:
            active_state["target_algorithm_mode"] = parsed_args.algorithm
        if parsed_args.chunk_file is not None:
            active_state["target_chunk_filepath"] = parsed_args.chunk_file
        save_persistent_target_state(active_state)
        emit_line("[✓] TARGET CHUNK CONTEXT LOCKED")
        emit_line(
            f"[*] Level={active_state['target_level_slug']} "
            f"Coord=[{active_state['target_coord_x']},{active_state['target_coord_y']}] "
            f"Biome={active_state['target_biome_slug']}"[:49]
        )
        return EXIT_OK

    if parsed_args.show_target:
        if parsed_args.json:
            emit_line(json.dumps(active_state, indent=2))
        else:
            emit_line(DIVIDER_49)
            emit_line(" ACTIVE TARGET CHUNK CONTEXT")
            emit_line(SUBDIVIDER_49)
            emit_line(f" Level Slug : {active_state['target_level_slug']}"[:49])
            emit_line(f" Chunk Grid : [{active_state['target_coord_x']}, {active_state['target_coord_y']}]"[:49])
            emit_line(f" Biome Slug : {active_state['target_biome_slug']}"[:49])
            emit_line(f" Algorithm  : {active_state['target_algorithm_mode']}"[:49])
            emit_line(DIVIDER_49)
        return EXIT_OK

    if parsed_args.list_biomes:
        biomes_list = load_biome_catalog()
        if parsed_args.json:
            emit_line(json.dumps(biomes_list, indent=2))
            return EXIT_OK
        emit_line(DIVIDER_49)
        emit_line(" AVAILABLE BIOME PRESETS (104/105 CATALOG)")
        emit_line(SUBDIVIDER_49)
        emit_line(f" {'SLUG':<18} | {'MODE':<10} | {'ALGO':<14}")
        emit_line(SUBDIVIDER_49)
        for biome_item in biomes_list:
            slug_str = str(biome_item.get("biome_slug_code", ""))[:18]
            mode_str = str(biome_item.get("generation_mode", ""))[:10]
            algo_str = str(biome_item.get("default_algorithm", ""))[:14]
            emit_line(f" {slug_str:<18} | {mode_str:<10} | {algo_str:<14}"[:49])
        emit_line(DIVIDER_49)
        return EXIT_OK

    if parsed_args.list_tiles:
        tiles_list = load_tile_assets()
        if parsed_args.json:
            emit_line(json.dumps(tiles_list, indent=2))
            return EXIT_OK
        emit_line(DIVIDER_49)
        emit_line(" TILE CATALOG & ASCII GLYPHS")
        emit_line(SUBDIVIDER_49)
        emit_line(f" {'ID':<2} | {'G':<1} | {'SLUG':<16} | {'CATEGORY':<14} | {'SLD'}")
        emit_line(SUBDIVIDER_49)
        for tile_entry in tiles_list:
            tile_id_int = int(tile_entry["tile_id"])
            glyph_str = TILE_ID_ASCII_GLYPH_MAP.get(tile_id_int, "?")
            slug_str = str(tile_entry["slug"])[:16]
            cat_str = str(tile_entry["category"])[:14]
            solid_str = "YES" if tile_entry.get("solid") else "NO"
            emit_line(f" {tile_id_int:<2} | {glyph_str:<1} | {slug_str:<16} | {cat_str:<14} | {solid_str}"[:49])
        emit_line(DIVIDER_49)
        return EXIT_OK

    if parsed_args.list_chunks:
        chunks_list = list_chunk_files()
        if parsed_args.json:
            emit_line(json.dumps(chunks_list, indent=2))
            return EXIT_OK
        emit_line(DIVIDER_49)
        emit_line(" DISCOVERED CHUNK FILES")
        emit_line(SUBDIVIDER_49)
        for chunk_info in chunks_list:
            tag_label = "[GAME]" if chunk_info.get("is_game_file") else "[EXP] "
            emit_line(f" {tag_label} {chunk_info['filename']}"[:49])
        emit_line(DIVIDER_49)
        return EXIT_OK

    if parsed_args.generate or parsed_args.prompt:
        resolved_level_slug = parsed_args.level or active_state["target_level_slug"]
        resolved_coord_x = parsed_args.coord_x if parsed_args.coord_x is not None else active_state["target_coord_x"]
        resolved_coord_y = parsed_args.coord_y if parsed_args.coord_y is not None else active_state["target_coord_y"]
        resolved_biome_slug = parsed_args.biome or active_state["target_biome_slug"]
        resolved_algorithm = parsed_args.algorithm or active_state["target_algorithm_mode"]
        resolved_chunk_file = parsed_args.chunk_file or active_state["target_chunk_filepath"]

        base_chunk_dict: Optional[Dict[str, Any]] = None
        if resolved_chunk_file and os.path.isfile(resolved_chunk_file):
            try:
                base_chunk_dict = load_chunk_data(resolved_chunk_file)
                resolved_level_slug = base_chunk_dict.get("chk_lvl_slug_code", resolved_level_slug)
                resolved_coord_x = int(base_chunk_dict.get("chk_grid_coord_x_index", resolved_coord_x))
                resolved_coord_y = int(base_chunk_dict.get("chk_grid_coord_y_index", resolved_coord_y))
            except Exception as exc:
                emit_line(f"[X] failed to load target chunk file: {exc}")
                return EXIT_TARGET_FAILURE

        levels_catalog = load_game_levels()
        matched_level = next(
            (lvl for lvl in levels_catalog if lvl.get("lvl_slug_code") == resolved_level_slug),
            None,
        )
        resolved_lvl_uuid = (
            matched_level["lvl_uuid"]
            if matched_level
            else "fa8b5962-afc8-439c-966a-470241c6d3f2"
        )

        generated_chunk = generate_targeted_chunk(
            base_chunk_data=base_chunk_dict,
            lvl_slug_code=resolved_level_slug,
            lvl_uuid_fk=resolved_lvl_uuid,
            coord_x=resolved_coord_x,
            coord_y=resolved_coord_y,
            biome_slug=resolved_biome_slug,
            algorithm_mode=resolved_algorithm,
            seed_number=parsed_args.seed,
            cluster_density_multiplier=parsed_args.cluster_density,
            scatter_rate_multiplier=parsed_args.scatter_rate,
            wall_fill_ratio=parsed_args.wall_ratio,
            carve_path_flag=True if parsed_args.carve_path else None,
            perimeter_wall_flag=True if parsed_args.perimeter_walls else None,
            prompt_instruction_text=parsed_args.prompt,
            use_live_ai=parsed_args.live_ai,
            ai_model_name=parsed_args.model,
        )

        # Validate generated structure through Core & Gaming_Editors barrier
        saved_filepath = ""
        if parsed_args.save and not parsed_args.dry_run:
            target_save_path = resolved_chunk_file if resolved_chunk_file else None
            try:
                saved_filepath, core_val_result = save_chunk_data(generated_chunk, target_path=target_save_path)
                barrier_valid = validate_gaming_editors_barrier(saved_filepath)
            except Exception as exc:
                emit_line(f"[X] chunk save validation failed: {exc}")
                return EXIT_SCHEMA_FAILURE
        else:
            # In-memory dry-run validation
            temp_preview_path = os.path.join(SCRIPT_DIRECTORY_PATH, "exports", ".dry_run_chunk.105a.bejson")
            try:
                saved_filepath, core_val_result = save_chunk_data(generated_chunk, target_path=temp_preview_path)
                barrier_valid = validate_gaming_editors_barrier(saved_filepath)
                if os.path.isfile(temp_preview_path):
                    os.remove(temp_preview_path)
            except Exception as exc:
                emit_line(f"[X] dry-run schema validation failed: {exc}")
                return EXIT_SCHEMA_FAILURE

        generated_chunk["is_valid"] = bool(core_val_result.valid and barrier_valid)
        if saved_filepath and parsed_args.save and not parsed_args.dry_run:
            generated_chunk["filepath"] = saved_filepath
            generated_chunk["filename"] = os.path.basename(saved_filepath)

        if parsed_args.json:
            emit_line(json.dumps(generated_chunk, indent=2))
            return EXIT_OK if generated_chunk["is_valid"] else EXIT_SCHEMA_FAILURE

        proc_meta = generated_chunk.get("procgen_metadata", {})
        emit_line(DIVIDER_49)
        emit_line(" [✓] TARGETED CHUNK SYNTHESIS COMPLETE")
        emit_line(SUBDIVIDER_49)
        emit_line(f" Level / Grid : {resolved_level_slug} [{resolved_coord_x},{resolved_coord_y}]"[:49])
        emit_line(f" Biome / Algo : {proc_meta.get('biome_slug')} / {proc_meta.get('algorithm_mode')}"[:49])
        emit_line(f" Seed Number  : {proc_meta.get('seed_number')}"[:49])
        if proc_meta.get("ai_dispatch_mode"):
            emit_line(f" AI_Core Mode : {proc_meta.get('ai_dispatch_mode')}"[:49])
            emit_line(f" AI Model ID  : {proc_meta.get('ai_model_id')}"[:49])
        emit_line(
            f" Core Valid   : {'PASS' if core_val_result.valid else 'FAIL'} | "
            f"Barrier: {'PASS' if barrier_valid else 'FAIL'}"[:49]
        )
        if parsed_args.save and not parsed_args.dry_run:
            emit_line(f" Saved File   : {os.path.basename(saved_filepath)}"[:49])
        else:
            emit_line(" Persist Mode : IN-MEMORY DRY-RUN (NOT SAVED)")

        if parsed_args.preview or not parsed_args.json:
            emit_line(SUBDIVIDER_49)
            for ascii_line in render_chunk_ascii_preview(generated_chunk):
                emit_line(ascii_line)
        emit_line(DIVIDER_49)
        return EXIT_OK if generated_chunk["is_valid"] else EXIT_SCHEMA_FAILURE

    parser.print_help()
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
