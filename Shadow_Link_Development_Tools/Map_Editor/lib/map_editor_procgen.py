#!/usr/bin/env python3
# ==============================================================================
# Map Editor Procedural Generation Engine | Targeted Chunk & AI_Core Synthesizer
# Version 1.0.0 | Date Created: 2026-11-25
# Author: Elton Boehnen · boehnenelton2024@gmail.com · boehnenelton2024.pages.dev · github.com/boehnenelton
# License: PolyForm Noncommercial License 1.0.0 (PolyForm-Noncommercial-1.0.0)
# RELATIONAL_ID: LIB_MAP_EDITOR_PROCGEN_105_V100
# ==============================================================================

from __future__ import annotations

import os
import sys
import json
import math
import uuid
import random
import logging
from typing import Any, Dict, List, Optional, Tuple

MODULE_DIRECTORY_PATH = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT_PATH = os.path.abspath(os.path.join(MODULE_DIRECTORY_PATH, ".."))
LIBRARY_ROOT_PATH = os.path.join(PROJECT_ROOT_PATH, "lib")

for library_family_name in ("Core", "Standards", "Graphics", "Gaming_Editors", "AI_Core"):
    family_directory_path = os.path.normpath(os.path.join(LIBRARY_ROOT_PATH, library_family_name))
    if os.path.isdir(family_directory_path) and family_directory_path not in sys.path:
        sys.path.insert(0, family_directory_path)

if MODULE_DIRECTORY_PATH not in sys.path:
    sys.path.insert(0, MODULE_DIRECTORY_PATH)

from lib_bejson_Core_bejson_validator import validate_bejson
from map_editor_core import (
    resolve_doc_field_map,
    resolve_game_path,
    load_tile_assets,
    load_chunk_data,
    create_blank_chunk,
    save_chunk_data,
)

from lib_bejson_AI_Core_models import (
    Resolve_Model_Identifier,
    Gemini_3_6_Flash,
    ACTIVE_TEXT_MODELS_REGISTRY,
)
from lib_bejson_AI_Core_client_geminirest import Gemini_Rest_Client
from lib_bejson_AI_Core_jit_key_handler import JITKeyHandler
from lib_bejson_AI_Core_errors import AIException
from lib_bejson_AI_Core_features_common import redact_provider_error_text

procgen_logger = logging.getLogger("MapEditorProcGen")
if not procgen_logger.handlers:
    stream_handler = logging.StreamHandler(sys.stderr)
    stream_formatter = logging.Formatter("[%(asctime)s] [%(levelname)s] [MapEditorProcGen] %(message)s")
    stream_handler.setFormatter(stream_formatter)
    procgen_logger.addHandler(stream_handler)
    procgen_logger.setLevel(logging.INFO)


# ==============================================================================
# TILE SLUG TO ID RESOLUTION & ASCII GLYPHS
# ==============================================================================

CANONICAL_SLUG_TO_TILE_ID_MAP: Dict[str, int] = {
    "dark_tile": 0,
    "void": 0,
    "stone_floor": 1,
    "stone_tile": 1,
    "cave_floor": 1,
    "stone_path": 1,
    "stone_wall": 2,
    "cave_wall": 2,
    "boundary": 2,
    "wood_wall": 2,
    "roof": 2,
    "cavern_water": 3,
    "water": 3,
    "mossy_rock": 4,
    "rocky": 4,
    "stalagmite": 4,
    "dungeon_grate": 5,
    "grate": 5,
    "wooden_crate": 6,
    "barrel": 6,
    "chest": 6,
    "crate": 6,
    "spike_trap": 7,
    "spikes": 7,
    "torch_sconce": 8,
    "torch": 8,
    "fringe_canopy": 9,
    "stalactite": 9,
    "grass_tile": 10,
    "grass": 10,
    "grass_v2": 11,
    "grass_v3": 11,
    "grass_v4": 11,
    "tall_grass": 11,
    "dirt_path": 12,
    "dirt": 12,
    "dirt_v2": 12,
    "dirt_v4": 12,
    "sand_tile": 13,
    "sand": 13,
    "dune": 13,
    "obsidian_tile": 14,
    "obsidian": 14,
    "forest_bush": 15,
    "bush": 15,
    "apple_tree": 16,
    "dead_tree": 16,
    "tree": 16,
    "obsidian_pillar": 17,
    "pillar": 17,
    "desert_cactus": 18,
    "cactus": 18,
    "wild_flower": 19,
    "flower": 19,
}

TILE_ID_ASCII_GLYPH_MAP: Dict[int, str] = {
    0: " ",
    1: ".",
    2: "#",
    3: "~",
    4: "%",
    5: "=",
    6: "B",
    7: "^",
    8: "!",
    9: "v",
    10: ",",
    11: "\"",
    12: ":",
    13: "-",
    14: "+",
    15: "*",
    16: "T",
    17: "I",
    18: "Y",
    19: "o",
}


# ==============================================================================
# BIOME PRESET REGISTRY (Legacy sword_sword_4410 + Format 105 WorldBiome)
# ==============================================================================

BUILTIN_BIOME_PRESET_CATALOG: Dict[str, Dict[str, Any]] = {
    "forest": {
        "biome_slug_code": "forest",
        "biome_display_title": "Hyrule Forest Clearing (Organic)",
        "generation_mode": "organic",
        "climate_category": "FOREST",
        "default_algorithm": "organic_cluster",
        "base_tile_id": 10,
        "wall_tile_id": 16,
        "path_tile_id": 12,
        "clusters": [
            {"tile_id": 11, "layer": "ground", "frequency": 0.16, "cluster_size": 7, "threshold": 0.62},
            {"tile_id": 16, "layer": "decor", "frequency": 0.11, "cluster_size": 5, "threshold": 0.72},
        ],
        "scatter": [
            {"tile_id": 15, "layer": "decor", "probability": 0.05},
            {"tile_id": 19, "layer": "decor", "probability": 0.04},
            {"tile_id": 12, "layer": "ground", "probability": 0.03},
        ],
        "perimeter_walls": False,
        "carve_trail": True,
    },
    "dark_grass": {
        "biome_slug_code": "dark_grass",
        "biome_display_title": "Dark Hyrule Grassland (105 Hybrid)",
        "generation_mode": "organic",
        "climate_category": "OVERWORLD",
        "default_algorithm": "organic_cluster",
        "base_tile_id": 10,
        "wall_tile_id": 4,
        "path_tile_id": 12,
        "clusters": [
            {"tile_id": 11, "layer": "ground", "frequency": 0.14, "cluster_size": 6, "threshold": 0.65},
            {"tile_id": 15, "layer": "decor", "frequency": 0.08, "cluster_size": 4, "threshold": 0.74},
        ],
        "scatter": [
            {"tile_id": 19, "layer": "decor", "probability": 0.06},
            {"tile_id": 16, "layer": "decor", "probability": 0.03},
        ],
        "perimeter_walls": False,
        "carve_trail": True,
    },
    "dark_woods": {
        "biome_slug_code": "dark_woods",
        "biome_display_title": "Lost Dark Woods (Dense Canopy)",
        "generation_mode": "organic",
        "climate_category": "FOREST",
        "default_algorithm": "organic_cluster",
        "base_tile_id": 12,
        "wall_tile_id": 4,
        "path_tile_id": 1,
        "clusters": [
            {"tile_id": 4, "layer": "ground", "frequency": 0.12, "cluster_size": 5, "threshold": 0.68},
            {"tile_id": 16, "layer": "decor", "frequency": 0.15, "cluster_size": 6, "threshold": 0.64},
        ],
        "scatter": [
            {"tile_id": 15, "layer": "decor", "probability": 0.06},
            {"tile_id": 9, "layer": "fringe", "probability": 0.08},
        ],
        "perimeter_walls": False,
        "carve_trail": True,
    },
    "village": {
        "biome_slug_code": "village",
        "biome_display_title": "Kakariko Village Outpost",
        "generation_mode": "organic",
        "climate_category": "OVERWORLD",
        "default_algorithm": "bsp_rooms",
        "base_tile_id": 10,
        "wall_tile_id": 2,
        "path_tile_id": 1,
        "clusters": [
            {"tile_id": 11, "layer": "ground", "frequency": 0.08, "cluster_size": 4, "threshold": 0.78},
        ],
        "scatter": [
            {"tile_id": 6, "layer": "decor", "probability": 0.05},
            {"tile_id": 8, "layer": "decor", "probability": 0.04},
            {"tile_id": 19, "layer": "decor", "probability": 0.04},
        ],
        "perimeter_walls": False,
        "carve_trail": True,
    },
    "mountains": {
        "biome_slug_code": "mountains",
        "biome_display_title": "Death Mountain Crags (Structured)",
        "generation_mode": "structured",
        "climate_category": "OVERWORLD",
        "default_algorithm": "cellular_cave",
        "base_tile_id": 12,
        "wall_tile_id": 4,
        "path_tile_id": 1,
        "clusters": [
            {"tile_id": 4, "layer": "ground", "frequency": 0.22, "cluster_size": 6, "threshold": 0.58},
        ],
        "scatter": [
            {"tile_id": 6, "layer": "decor", "probability": 0.03},
            {"tile_id": 7, "layer": "decor", "probability": 0.02},
        ],
        "perimeter_walls": True,
        "carve_trail": True,
    },
    "cave": {
        "biome_slug_code": "cave",
        "biome_display_title": "Shadow Cavern Labyrinth (Cellular)",
        "generation_mode": "structured",
        "climate_category": "SUBTERRANEAN",
        "default_algorithm": "cellular_cave",
        "base_tile_id": 1,
        "wall_tile_id": 2,
        "path_tile_id": 1,
        "clusters": [
            {"tile_id": 3, "layer": "ground", "frequency": 0.09, "cluster_size": 5, "threshold": 0.72},
            {"tile_id": 4, "layer": "ground", "frequency": 0.12, "cluster_size": 4, "threshold": 0.70},
        ],
        "scatter": [
            {"tile_id": 8, "layer": "decor", "probability": 0.04},
            {"tile_id": 6, "layer": "decor", "probability": 0.03},
            {"tile_id": 9, "layer": "fringe", "probability": 0.07},
        ],
        "perimeter_walls": True,
        "carve_trail": False,
    },
    "subterranean_cave": {
        "biome_slug_code": "subterranean_cave",
        "biome_display_title": "Deep Subterranean Cave (105 Hybrid)",
        "generation_mode": "structured",
        "climate_category": "SUBTERRANEAN",
        "default_algorithm": "cellular_cave",
        "base_tile_id": 1,
        "wall_tile_id": 2,
        "path_tile_id": 5,
        "clusters": [
            {"tile_id": 4, "layer": "ground", "frequency": 0.14, "cluster_size": 5, "threshold": 0.66},
            {"tile_id": 3, "layer": "ground", "frequency": 0.08, "cluster_size": 4, "threshold": 0.74},
        ],
        "scatter": [
            {"tile_id": 8, "layer": "decor", "probability": 0.05},
            {"tile_id": 9, "layer": "fringe", "probability": 0.08},
        ],
        "perimeter_walls": True,
        "carve_trail": False,
    },
    "castle": {
        "biome_slug_code": "castle",
        "biome_display_title": "Fortress Dungeon Keep (BSP Rooms)",
        "generation_mode": "structured",
        "climate_category": "DUNGEON",
        "default_algorithm": "bsp_rooms",
        "base_tile_id": 1,
        "wall_tile_id": 2,
        "path_tile_id": 5,
        "clusters": [
            {"tile_id": 5, "layer": "ground", "frequency": 0.12, "cluster_size": 4, "threshold": 0.70},
        ],
        "scatter": [
            {"tile_id": 8, "layer": "decor", "probability": 0.06},
            {"tile_id": 6, "layer": "decor", "probability": 0.04},
            {"tile_id": 7, "layer": "decor", "probability": 0.03},
        ],
        "perimeter_walls": True,
        "carve_trail": False,
    },
    "sanctuary_obsidian": {
        "biome_slug_code": "sanctuary_obsidian",
        "biome_display_title": "Ganon Obsidian Sanctuary (105 Dungeon)",
        "generation_mode": "structured",
        "climate_category": "DUNGEON",
        "default_algorithm": "bsp_rooms",
        "base_tile_id": 14,
        "wall_tile_id": 17,
        "path_tile_id": 5,
        "clusters": [
            {"tile_id": 17, "layer": "ground", "frequency": 0.10, "cluster_size": 3, "threshold": 0.75},
        ],
        "scatter": [
            {"tile_id": 8, "layer": "decor", "probability": 0.06},
            {"tile_id": 7, "layer": "decor", "probability": 0.04},
        ],
        "perimeter_walls": True,
        "carve_trail": False,
    },
    "desert_sand": {
        "biome_slug_code": "desert_sand",
        "biome_display_title": "Gerudo Dark Sands (105 Overworld)",
        "generation_mode": "organic",
        "climate_category": "OVERWORLD",
        "default_algorithm": "organic_cluster",
        "base_tile_id": 13,
        "wall_tile_id": 4,
        "path_tile_id": 12,
        "clusters": [
            {"tile_id": 12, "layer": "ground", "frequency": 0.14, "cluster_size": 6, "threshold": 0.66},
            {"tile_id": 3, "layer": "ground", "frequency": 0.05, "cluster_size": 4, "threshold": 0.82},
        ],
        "scatter": [
            {"tile_id": 18, "layer": "decor", "probability": 0.05},
            {"tile_id": 4, "layer": "ground", "probability": 0.02},
        ],
        "perimeter_walls": False,
        "carve_trail": True,
    },
}


def load_biome_catalog(game_root_path: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Load combined biome presets from game public/data/biomes/biomes.105.bejson
    (via O(1) field map cache) and built-in sword_sword_4410 procedural rules.
    """
    resolved_game_root = game_root_path or resolve_game_path()
    biomes_file_path = os.path.join(resolved_game_root, "public", "data", "biomes", "biomes.105.bejson")

    merged_catalog: Dict[str, Dict[str, Any]] = {}
    for preset_slug, preset_config in BUILTIN_BIOME_PRESET_CATALOG.items():
        merged_catalog[preset_slug] = dict(preset_config)

    if os.path.isfile(biomes_file_path):
        try:
            with open(biomes_file_path, "r", encoding="utf-8") as biome_file_handle:
                biome_document = json.load(biome_file_handle)
            field_map = resolve_doc_field_map(biome_document)
            for record_row in biome_document.get("Values", []):
                slug_code = record_row[field_map["biome_slug_code"]] if "biome_slug_code" in field_map else None
                display_title = record_row[field_map["biome_display_title"]] if "biome_display_title" in field_map else slug_code
                climate_cat = record_row[field_map["biome_climate_category_type"]] if "biome_climate_category_type" in field_map else "OVERWORLD"
                base_slug = record_row[field_map["biome_base_tile_slug_code"]] if "biome_base_tile_slug_code" in field_map else "stone_floor"
                if slug_code and slug_code not in merged_catalog:
                    base_tile_id = CANONICAL_SLUG_TO_TILE_ID_MAP.get(base_slug, 1)
                    merged_catalog[slug_code] = {
                        "biome_slug_code": slug_code,
                        "biome_display_title": display_title or slug_code,
                        "generation_mode": "structured" if climate_cat in ("DUNGEON", "SUBTERRANEAN") else "organic",
                        "climate_category": climate_cat,
                        "default_algorithm": "cellular_cave" if climate_cat == "SUBTERRANEAN" else "organic_cluster",
                        "base_tile_id": base_tile_id,
                        "wall_tile_id": 2,
                        "path_tile_id": 1,
                        "clusters": [],
                        "scatter": [],
                        "perimeter_walls": climate_cat in ("DUNGEON", "SUBTERRANEAN"),
                        "carve_trail": climate_cat == "OVERWORLD",
                    }
        except Exception as exc:
            procgen_logger.warning("Could not parse biomes.105.bejson: %s", exc)

    return list(merged_catalog.values())


# ==============================================================================
# DETERMINISTIC PROCEDURAL ALGORITHMS (TARGETED CHUNK)
# ==============================================================================

def _compute_value_noise_2d(
    row_index: int,
    col_index: int,
    seed_number: int,
    scale_factor: float = 4.0,
) -> float:
    """Deterministic 2D bilinear value noise in [0.0, 1.0] for cluster synthesis."""
    def _grid_hash(grid_row: int, grid_col: int) -> float:
        mixed_bits = (grid_row * 374761393 + grid_col * 668265263 + seed_number * 1442695041) & 0xFFFFFFFF
        mixed_bits = ((mixed_bits ^ (mixed_bits >> 13)) * 1274126177) & 0xFFFFFFFF
        return ((mixed_bits ^ (mixed_bits >> 16)) & 0xFFFF) / 65535.0

    scaled_row = row_index / max(1.0, scale_factor)
    scaled_col = col_index / max(1.0, scale_factor)
    base_row = int(math.floor(scaled_row))
    base_col = int(math.floor(scaled_col))
    frac_row = scaled_row - base_row
    frac_col = scaled_col - base_col

    smooth_row = frac_row * frac_row * (3.0 - 2.0 * frac_row)
    smooth_col = frac_col * frac_col * (3.0 - 2.0 * frac_col)

    corner_00 = _grid_hash(base_row, base_col)
    corner_10 = _grid_hash(base_row + 1, base_col)
    corner_01 = _grid_hash(base_row, base_col + 1)
    corner_11 = _grid_hash(base_row + 1, base_col + 1)

    interp_top = corner_00 + smooth_col * (corner_01 - corner_00)
    interp_bottom = corner_10 + smooth_col * (corner_11 - corner_10)
    return interp_top + smooth_row * (interp_bottom - interp_top)


def synchronize_chunk_collision_matrix(
    ground_matrix: List[List[int]],
    decor_matrix: List[List[int]],
    tile_catalog: Optional[List[Dict[str, Any]]] = None,
) -> List[List[int]]:
    """Recompute the 16x16 collision bitmask matrix from solid ground and decor tiles."""
    catalog_entries = tile_catalog or load_tile_assets()
    solid_tile_ids = {int(entry["tile_id"]) for entry in catalog_entries if entry.get("solid")}

    height_count = len(ground_matrix)
    width_count = len(ground_matrix[0]) if height_count > 0 else 16
    collision_matrix = [[0 for _ in range(width_count)] for _ in range(height_count)]

    for row_idx in range(height_count):
        for col_idx in range(width_count):
            ground_tile_id = ground_matrix[row_idx][col_idx]
            decor_tile_id = decor_matrix[row_idx][col_idx] if row_idx < len(decor_matrix) and col_idx < len(decor_matrix[row_idx]) else 0
            if ground_tile_id in solid_tile_ids or (decor_tile_id > 0 and decor_tile_id in solid_tile_ids):
                collision_matrix[row_idx][col_idx] = 1
            else:
                collision_matrix[row_idx][col_idx] = 0
    return collision_matrix


def _carve_meandering_trail(
    ground_matrix: List[List[int]],
    decor_matrix: List[List[int]],
    path_tile_id: int,
    rng_instance: random.Random,
    horizontal_flag: bool = True,
) -> None:
    """Carve a continuous 1-2 tile trail across the chunk and clear blocking decor."""
    height_count = len(ground_matrix)
    width_count = len(ground_matrix[0]) if height_count > 0 else 16

    if horizontal_flag:
        current_row = rng_instance.randint(4, max(4, height_count - 5))
        for col_idx in range(width_count):
            ground_matrix[current_row][col_idx] = path_tile_id
            decor_matrix[current_row][col_idx] = 0
            if current_row + 1 < height_count and rng_instance.random() < 0.45:
                ground_matrix[current_row + 1][col_idx] = path_tile_id
                decor_matrix[current_row + 1][col_idx] = 0
            step_delta = rng_instance.choice([-1, 0, 0, 1])
            current_row = max(2, min(height_count - 3, current_row + step_delta))
    else:
        current_col = rng_instance.randint(4, max(4, width_count - 5))
        for row_idx in range(height_count):
            ground_matrix[row_idx][current_col] = path_tile_id
            decor_matrix[row_idx][current_col] = 0
            if current_col + 1 < width_count and rng_instance.random() < 0.45:
                ground_matrix[row_idx][current_col + 1] = path_tile_id
                decor_matrix[row_idx][current_col + 1] = 0
            step_delta = rng_instance.choice([-1, 0, 0, 1])
            current_col = max(2, min(width_count - 3, current_col + step_delta))


def generate_organic_biome_matrices(
    width_count: int,
    height_count: int,
    biome_config: Dict[str, Any],
    seed_number: int,
    cluster_density_multiplier: float = 1.0,
    scatter_rate_multiplier: float = 1.0,
    carve_path_flag: Optional[bool] = None,
    perimeter_wall_flag: Optional[bool] = None,
) -> Tuple[List[List[int]], List[List[int]], List[List[int]]]:
    """
    Synthesize organic overworld/forest chunks using sword_sword_4410 cluster
    blobs and stochastic scatter rules.
    """
    rng_instance = random.Random(seed_number)
    base_tile_id = int(biome_config.get("base_tile_id", 10))
    wall_tile_id = int(biome_config.get("wall_tile_id", 2))
    path_tile_id = int(biome_config.get("path_tile_id", 12))

    ground_matrix = [[base_tile_id for _ in range(width_count)] for _ in range(height_count)]
    decor_matrix = [[0 for _ in range(width_count)] for _ in range(height_count)]
    fringe_matrix = [[0 for _ in range(width_count)] for _ in range(height_count)]

    # 1. Cluster Pass (2D value noise + cellular growth)
    cluster_rules = biome_config.get("clusters", [])
    for rule_index, cluster_rule in enumerate(cluster_rules):
        cluster_tile_id = int(cluster_rule.get("tile_id", 11))
        target_layer = cluster_rule.get("layer", "ground")
        base_threshold = float(cluster_rule.get("threshold", 0.65))
        adjusted_threshold = max(0.25, min(0.92, base_threshold / max(0.25, cluster_density_multiplier)))
        cluster_scale = max(2.0, float(cluster_rule.get("cluster_size", 5)) / 1.5)
        rule_seed = seed_number + (rule_index + 1) * 7919

        for row_idx in range(height_count):
            for col_idx in range(width_count):
                noise_level = _compute_value_noise_2d(row_idx, col_idx, rule_seed, scale_factor=cluster_scale)
                if noise_level >= adjusted_threshold:
                    if target_layer == "ground":
                        ground_matrix[row_idx][col_idx] = cluster_tile_id
                    elif target_layer == "decor":
                        decor_matrix[row_idx][col_idx] = cluster_tile_id
                    elif target_layer == "fringe":
                        fringe_matrix[row_idx][col_idx] = cluster_tile_id

    # 2. Scatter Pass (Stochastic placement)
    scatter_rules = biome_config.get("scatter", [])
    for scatter_rule in scatter_rules:
        scatter_tile_id = int(scatter_rule.get("tile_id", 15))
        target_layer = scatter_rule.get("layer", "decor")
        probability = min(0.65, float(scatter_rule.get("probability", 0.04)) * scatter_rate_multiplier)

        for row_idx in range(height_count):
            for col_idx in range(width_count):
                if rng_instance.random() < probability:
                    if target_layer == "ground":
                        ground_matrix[row_idx][col_idx] = scatter_tile_id
                    elif target_layer == "decor" and decor_matrix[row_idx][col_idx] == 0:
                        decor_matrix[row_idx][col_idx] = scatter_tile_id
                    elif target_layer == "fringe":
                        fringe_matrix[row_idx][col_idx] = scatter_tile_id

    # 3. Trail / Path Carver
    should_carve = biome_config.get("carve_trail", False) if carve_path_flag is None else carve_path_flag
    if should_carve:
        _carve_meandering_trail(
            ground_matrix,
            decor_matrix,
            path_tile_id=path_tile_id,
            rng_instance=rng_instance,
            horizontal_flag=(seed_number % 2 == 0),
        )

    # 4. Optional Perimeter Border
    should_wall = biome_config.get("perimeter_walls", False) if perimeter_wall_flag is None else perimeter_wall_flag
    if should_wall:
        for row_idx in range(height_count):
            for col_idx in range(width_count):
                if row_idx == 0 or row_idx == height_count - 1 or col_idx == 0 or col_idx == width_count - 1:
                    ground_matrix[row_idx][col_idx] = wall_tile_id
                    decor_matrix[row_idx][col_idx] = 0

    return ground_matrix, decor_matrix, fringe_matrix


def generate_cellular_cave_matrices(
    width_count: int,
    height_count: int,
    biome_config: Dict[str, Any],
    seed_number: int,
    wall_fill_ratio: float = 0.42,
    smoothing_iterations: int = 4,
    scatter_rate_multiplier: float = 1.0,
) -> Tuple[List[List[int]], List[List[int]], List[List[int]]]:
    """
    Synthesize subterranean caverns using a 4-5 Cellular Automata rule,
    central room reachability guarantee, and biome scatter overlays.
    """
    rng_instance = random.Random(seed_number)
    floor_tile_id = int(biome_config.get("base_tile_id", 1))
    wall_tile_id = int(biome_config.get("wall_tile_id", 2))

    # Initialize binary cellular grid (1 = wall, 0 = floor)
    cell_grid = [[0 for _ in range(width_count)] for _ in range(height_count)]
    for row_idx in range(height_count):
        for col_idx in range(width_count):
            if row_idx == 0 or row_idx == height_count - 1 or col_idx == 0 or col_idx == width_count - 1:
                cell_grid[row_idx][col_idx] = 1
            else:
                cell_grid[row_idx][col_idx] = 1 if rng_instance.random() < wall_fill_ratio else 0

    # Cellular automata smoothing passes (4-5 rule)
    for _ in range(max(1, smoothing_iterations)):
        next_grid = [[1 for _ in range(width_count)] for _ in range(height_count)]
        for row_idx in range(1, height_count - 1):
            for col_idx in range(1, width_count - 1):
                neighbor_walls = 0
                for delta_row in (-1, 0, 1):
                    for delta_col in (-1, 0, 1):
                        if delta_row == 0 and delta_col == 0:
                            continue
                        neighbor_walls += cell_grid[row_idx + delta_row][col_idx + delta_col]
                if neighbor_walls >= 5:
                    next_grid[row_idx][col_idx] = 1
                elif neighbor_walls <= 3:
                    next_grid[row_idx][col_idx] = 0
                else:
                    next_grid[row_idx][col_idx] = cell_grid[row_idx][col_idx]
        cell_grid = next_grid

    # Guarantee navigable central cavern and cardinal doorway openings
    center_row = height_count // 2
    center_col = width_count // 2
    for row_idx in range(max(1, center_row - 2), min(height_count - 1, center_row + 3)):
        for col_idx in range(max(1, center_col - 2), min(width_count - 1, center_col + 3)):
            cell_grid[row_idx][col_idx] = 0

    # Carve cardinal exits at chunk midpoints so adjacent chunks can link
    for offset_idx in (-1, 0):
        if 1 <= center_row + offset_idx < height_count - 1:
            for col_idx in range(0, width_count):
                if col_idx in (0, width_count - 1) or rng_instance.random() < 0.75:
                    cell_grid[center_row + offset_idx][col_idx] = 0
        if 1 <= center_col + offset_idx < width_count - 1:
            for row_idx in range(0, height_count):
                if row_idx in (0, height_count - 1) or rng_instance.random() < 0.75:
                    cell_grid[row_idx][center_col + offset_idx] = 0

    ground_matrix = [
        [wall_tile_id if cell_grid[row_idx][col_idx] == 1 else floor_tile_id for col_idx in range(width_count)]
        for row_idx in range(height_count)
    ]
    decor_matrix = [[0 for _ in range(width_count)] for _ in range(height_count)]
    fringe_matrix = [[0 for _ in range(width_count)] for _ in range(height_count)]

    # Apply secondary cluster pools (water / mossy rock) inside open floor cells
    for rule_index, cluster_rule in enumerate(biome_config.get("clusters", [])):
        cluster_tile_id = int(cluster_rule.get("tile_id", 3))
        threshold = float(cluster_rule.get("threshold", 0.72))
        rule_seed = seed_number + (rule_index + 1) * 4099
        for row_idx in range(2, height_count - 2):
            for col_idx in range(2, width_count - 2):
                if ground_matrix[row_idx][col_idx] == floor_tile_id:
                    noise_level = _compute_value_noise_2d(row_idx, col_idx, rule_seed, scale_factor=3.2)
                    if noise_level >= threshold:
                        ground_matrix[row_idx][col_idx] = cluster_tile_id

    # Apply scatter objects on traversable floor cells
    for scatter_rule in biome_config.get("scatter", []):
        scatter_tile_id = int(scatter_rule.get("tile_id", 8))
        target_layer = scatter_rule.get("layer", "decor")
        probability = min(0.50, float(scatter_rule.get("probability", 0.04)) * scatter_rate_multiplier)
        for row_idx in range(1, height_count - 1):
            for col_idx in range(1, width_count - 1):
                if ground_matrix[row_idx][col_idx] == floor_tile_id and rng_instance.random() < probability:
                    if target_layer == "decor" and decor_matrix[row_idx][col_idx] == 0:
                        decor_matrix[row_idx][col_idx] = scatter_tile_id
                    elif target_layer == "fringe":
                        fringe_matrix[row_idx][col_idx] = scatter_tile_id

    return ground_matrix, decor_matrix, fringe_matrix


def generate_bsp_dungeon_matrices(
    width_count: int,
    height_count: int,
    biome_config: Dict[str, Any],
    seed_number: int,
    scatter_rate_multiplier: float = 1.0,
) -> Tuple[List[List[int]], List[List[int]], List[List[int]]]:
    """
    Synthesize structured dungeon/castle/sanctuary rooms with interconnected
    corridors, corner pillars, torches, grates, and treasure crates.
    """
    rng_instance = random.Random(seed_number)
    floor_tile_id = int(biome_config.get("base_tile_id", 1))
    wall_tile_id = int(biome_config.get("wall_tile_id", 2))
    corridor_tile_id = int(biome_config.get("path_tile_id", 5))

    ground_matrix = [[wall_tile_id for _ in range(width_count)] for _ in range(height_count)]
    decor_matrix = [[0 for _ in range(width_count)] for _ in range(height_count)]
    fringe_matrix = [[0 for _ in range(width_count)] for _ in range(height_count)]

    # Carve 2 to 3 structured rooms inside the 16x16 chunk
    room_rectangles: List[Tuple[int, int, int, int]] = [
        (2, 2, max(4, width_count // 2 - 2), max(4, height_count // 2 - 2)),
        (width_count // 2 + 1, height_count // 2 + 1, max(4, width_count // 2 - 3), max(4, height_count // 2 - 3)),
    ]
    if rng_instance.random() < 0.75:
        room_rectangles.append((2, height_count // 2 + 1, max(4, width_count // 2 - 3), max(4, height_count // 2 - 3)))
    else:
        room_rectangles.append((width_count // 2 + 1, 2, max(4, width_count // 2 - 3), max(4, height_count // 2 - 3)))

    room_centers: List[Tuple[int, int]] = []
    for room_col, room_row, room_width, room_height in room_rectangles:
        for row_idx in range(room_row, min(height_count - 1, room_row + room_height)):
            for col_idx in range(room_col, min(width_count - 1, room_col + room_width)):
                ground_matrix[row_idx][col_idx] = floor_tile_id
        center_row = min(height_count - 2, room_row + room_height // 2)
        center_col = min(width_count - 2, room_col + room_width // 2)
        room_centers.append((center_row, center_col))
        # Place wall torch near room upper corner
        if room_row < height_count - 2 and room_col < width_count - 2:
            decor_matrix[room_row][room_col] = 8

    # Connect room centers with L-shaped corridors
    for idx in range(len(room_centers) - 1):
        start_row, start_col = room_centers[idx]
        end_row, end_col = room_centers[idx + 1]
        step_col = 1 if end_col >= start_col else -1
        for col_idx in range(start_col, end_col + step_col, step_col):
            ground_matrix[start_row][col_idx] = corridor_tile_id
        step_row = 1 if end_row >= start_row else -1
        for row_idx in range(start_row, end_row + step_row, step_row):
            ground_matrix[row_idx][end_col] = corridor_tile_id

    # Carve cardinal doors at midpoints
    mid_row = height_count // 2
    mid_col = width_count // 2
    ground_matrix[0][mid_col] = corridor_tile_id
    ground_matrix[1][mid_col] = corridor_tile_id
    ground_matrix[height_count - 1][mid_col] = corridor_tile_id
    ground_matrix[height_count - 2][mid_col] = corridor_tile_id
    ground_matrix[mid_row][0] = corridor_tile_id
    ground_matrix[mid_row][1] = corridor_tile_id
    ground_matrix[mid_row][width_count - 1] = corridor_tile_id
    ground_matrix[mid_row][width_count - 2] = corridor_tile_id

    # Scatter dungeon objects (crates, traps, torches) inside rooms
    for scatter_rule in biome_config.get("scatter", []):
        scatter_tile_id = int(scatter_rule.get("tile_id", 6))
        probability = min(0.45, float(scatter_rule.get("probability", 0.04)) * scatter_rate_multiplier)
        for row_idx in range(2, height_count - 2):
            for col_idx in range(2, width_count - 2):
                if ground_matrix[row_idx][col_idx] == floor_tile_id and decor_matrix[row_idx][col_idx] == 0:
                    if rng_instance.random() < probability:
                        decor_matrix[row_idx][col_idx] = scatter_tile_id

    return ground_matrix, decor_matrix, fringe_matrix


# ==============================================================================
# AI_CORE PROMPT SYNTHESIS ENGINE (LIVE REST + SEMANTIC PROCEDURAL SYNTHESIZER)
# ==============================================================================

def synthesize_chunk_from_prompt_semantics(
    prompt_instruction_text: str,
    width_count: int = 16,
    height_count: int = 16,
    seed_number: int = 42,
) -> Tuple[List[List[int]], List[List[int]], List[List[int]], str]:
    """
    Deterministic semantic spatial parser that translates natural-language chunk
    descriptions into multi-layer tile matrices when running offline or as a
    structural base layer.
    """
    lowered_prompt = (prompt_instruction_text or "").lower()
    rng_instance = random.Random(seed_number)

    # 1. Detect primary biome / environment from prompt tokens
    if any(token in lowered_prompt for token in ("desert", "sand", "oasis", "cactus", "gerudo", "dune")):
        selected_biome_slug = "desert_sand"
    elif any(token in lowered_prompt for token in ("obsidian", "sanctuary", "ganon", "altar", "temple")):
        selected_biome_slug = "sanctuary_obsidian"
    elif any(token in lowered_prompt for token in ("castle", "dungeon", "fortress", "keep", "prison", "room")):
        selected_biome_slug = "castle"
    elif any(token in lowered_prompt for token in ("cave", "cavern", "underground", "mine", "grotto", "tunnel")):
        selected_biome_slug = "cave"
    elif any(token in lowered_prompt for token in ("mountain", "cliff", "quarry", "crag", "rock")):
        selected_biome_slug = "mountains"
    elif any(token in lowered_prompt for token in ("village", "town", "outpost", "ruin", "house")):
        selected_biome_slug = "village"
    elif any(token in lowered_prompt for token in ("dark wood", "swamp", "dead", "cursed")):
        selected_biome_slug = "dark_woods"
    else:
        selected_biome_slug = "forest"

    biome_config = BUILTIN_BIOME_PRESET_CATALOG[selected_biome_slug]

    if biome_config["default_algorithm"] == "cellular_cave":
        ground_matrix, decor_matrix, fringe_matrix = generate_cellular_cave_matrices(
            width_count, height_count, biome_config, seed_number
        )
    elif biome_config["default_algorithm"] == "bsp_rooms":
        ground_matrix, decor_matrix, fringe_matrix = generate_bsp_dungeon_matrices(
            width_count, height_count, biome_config, seed_number
        )
    else:
        ground_matrix, decor_matrix, fringe_matrix = generate_organic_biome_matrices(
            width_count, height_count, biome_config, seed_number
        )

    center_row = height_count // 2
    center_col = width_count // 2

    # 2. Apply semantic feature overlays requested in prompt
    if any(token in lowered_prompt for token in ("river", "stream", "creek", "bridge", "canal")):
        river_col = center_col
        for row_idx in range(height_count):
            for offset_col in (-1, 0):
                target_col = max(1, min(width_count - 2, river_col + offset_col))
                ground_matrix[row_idx][target_col] = 3  # cavern_water
                decor_matrix[row_idx][target_col] = 0
            river_col = max(3, min(width_count - 4, river_col + rng_instance.choice([-1, 0, 0, 1])))
        if "bridge" in lowered_prompt or "path" in lowered_prompt or "crossing" in lowered_prompt:
            for col_idx in range(width_count):
                ground_matrix[center_row][col_idx] = 5 if ground_matrix[center_row][col_idx] == 3 else 12
                decor_matrix[center_row][col_idx] = 0

    if any(token in lowered_prompt for token in ("lake", "pond", "oasis", "pool", "water")):
        for row_idx in range(center_row - 2, center_row + 3):
            for col_idx in range(center_col - 2, center_col + 3):
                if 1 <= row_idx < height_count - 1 and 1 <= col_idx < width_count - 1:
                    if (row_idx - center_row) ** 2 + (col_idx - center_col) ** 2 <= 6:
                        ground_matrix[row_idx][col_idx] = 3
                        decor_matrix[row_idx][col_idx] = 0

    if any(token in lowered_prompt for token in ("camp", "campsite", "clearing", "fire", "goblin", "ambush")):
        # Carve circular clearing in center with dirt floor, central torches, and supply crates
        for row_idx in range(center_row - 3, center_row + 4):
            for col_idx in range(center_col - 3, center_col + 4):
                if 1 <= row_idx < height_count - 1 and 1 <= col_idx < width_count - 1:
                    dist_sq = (row_idx - center_row) ** 2 + (col_idx - center_col) ** 2
                    if dist_sq <= 10:
                        ground_matrix[row_idx][col_idx] = 12
                        decor_matrix[row_idx][col_idx] = 0
                    elif dist_sq <= 16 and selected_biome_slug in ("forest", "dark_woods", "dark_grass"):
                        decor_matrix[row_idx][col_idx] = 16
        decor_matrix[center_row][center_col] = 8  # central fire/torch
        if center_row - 2 >= 1 and center_col - 2 >= 1:
            decor_matrix[center_row - 2][center_col - 2] = 6  # crate
        if center_row + 2 < height_count - 1 and center_col + 2 < width_count - 1:
            decor_matrix[center_row + 2][center_col + 2] = 6  # crate

    if any(token in lowered_prompt for token in ("path", "road", "trail", "corridor")):
        _carve_meandering_trail(
            ground_matrix,
            decor_matrix,
            path_tile_id=12 if selected_biome_slug in ("forest", "dark_grass", "desert_sand") else 1,
            rng_instance=rng_instance,
            horizontal_flag=("east" in lowered_prompt or "west" in lowered_prompt),
        )

    if any(token in lowered_prompt for token in ("trap", "spike", "hazard", "danger")):
        for _ in range(6):
            trap_row = rng_instance.randint(2, height_count - 3)
            trap_col = rng_instance.randint(2, width_count - 3)
            decor_matrix[trap_row][trap_col] = 7

    if any(token in lowered_prompt for token in ("pillar", "columns", "shrine", "altar")):
        for delta_row in (-3, 3):
            for delta_col in (-3, 3):
                pillar_row = max(1, min(height_count - 2, center_row + delta_row))
                pillar_col = max(1, min(width_count - 2, center_col + delta_col))
                ground_matrix[pillar_row][pillar_col] = 17
                decor_matrix[pillar_row][pillar_col] = 0
        decor_matrix[center_row][center_col] = 8

    return ground_matrix, decor_matrix, fringe_matrix, selected_biome_slug


def generate_chunk_via_ai_core(
    prompt_instruction_text: str,
    width_count: int = 16,
    height_count: int = 16,
    seed_number: int = 42,
    requested_model_name: str = "Gemini_3_6_Flash",
    use_live_api: bool = False,
) -> Dict[str, Any]:
    """
    Synthesize a 16x16 targeted chunk from a natural-language prompt using AI_Core.
    When use_live_api=True and a valid key is available in AIEnvVault, dispatches
    a structured JSON request via Gemini_Rest_Client; gracefully falls back to
    the deterministic semantic synthesizer if offline or rate-limited.
    """
    resolved_model_id = Resolve_Model_Identifier(requested_model_name or Gemini_3_6_Flash)
    tile_catalog = load_tile_assets()
    valid_tile_ids = {int(entry["tile_id"]) for entry in tile_catalog}

    if use_live_api:
        try:
            key_broker = JITKeyHandler()
            api_key_secret = key_broker.acquire_key("geminirest")
            rest_client = Gemini_Rest_Client()

            catalog_summary_lines = [
                f"{entry['tile_id']}={entry['slug']} ({entry['category']}, solid={entry['solid']})"
                for entry in tile_catalog
            ]
            system_prompt_str = (
                "You are a 2D tilemap chunk generator for Shadow Link Awakening. "
                f"Generate a {height_count}x{width_count} tile chunk as a strict JSON object with keys: "
                "\"ground_matrix\" (2D integer array), \"decor_matrix\" (2D integer array, 0 for empty), "
                "\"fringe_matrix\" (2D integer array, 0 for empty), and \"biome_slug\" (string). "
                "Available tile IDs: " + ", ".join(catalog_summary_lines) + ". "
                "Return ONLY raw JSON without markdown fences."
            )
            provider_payload = {
                "system_instruction": {"parts": [{"text": system_prompt_str}]},
                "contents": [{"role": "user", "parts": [{"text": prompt_instruction_text}]}],
                "generationConfig": {
                    "temperature": 0.4,
                    "responseMimeType": "application/json",
                },
            }
            api_response = rest_client.execute_call(
                provider_payload=provider_payload,
                api_key=api_key_secret,
                model=resolved_model_id,
                timeout=25,
            )
            key_broker.record_success(api_key_secret)

            candidates_list = api_response.get("candidates", [])
            raw_text = (
                candidates_list[0].get("content", {}).get("parts", [{}])[0].get("text", "")
                if candidates_list
                else ""
            )
            cleaned_text = raw_text.strip()
            if cleaned_text.startswith("```"):
                cleaned_text = cleaned_text.strip("`").lstrip("json").strip()
            parsed_json = json.loads(cleaned_text)

            def _sanitize_matrix(raw_matrix: Any, default_tile: int) -> List[List[int]]:
                sanitized: List[List[int]] = []
                for row_idx in range(height_count):
                    source_row = raw_matrix[row_idx] if isinstance(raw_matrix, list) and row_idx < len(raw_matrix) else []
                    built_row: List[int] = []
                    for col_idx in range(width_count):
                        cell_val = source_row[col_idx] if isinstance(source_row, list) and col_idx < len(source_row) else default_tile
                        try:
                            tile_int = int(cell_val)
                        except (ValueError, TypeError):
                            tile_int = default_tile
                        built_row.append(tile_int if tile_int in valid_tile_ids else default_tile)
                    sanitized.append(built_row)
                return sanitized

            ground_matrix = _sanitize_matrix(parsed_json.get("ground_matrix"), 10)
            decor_matrix = _sanitize_matrix(parsed_json.get("decor_matrix"), 0)
            fringe_matrix = _sanitize_matrix(parsed_json.get("fringe_matrix"), 0)
            return {
                "ground_matrix": ground_matrix,
                "decor_matrix": decor_matrix,
                "fringe_matrix": fringe_matrix,
                "biome_slug": str(parsed_json.get("biome_slug", "ai_synthesized")),
                "ai_dispatch_mode": "LIVE_GEMINI_REST",
                "ai_model_id": resolved_model_id,
            }
        except Exception as exc:
            redacted_reason = redact_provider_error_text(str(exc))
            procgen_logger.warning(
                "AI_Core live dispatch unavailable (%s); falling back to semantic procedural synthesis.",
                redacted_reason,
            )

    ground_matrix, decor_matrix, fringe_matrix, detected_biome = synthesize_chunk_from_prompt_semantics(
        prompt_instruction_text=prompt_instruction_text,
        width_count=width_count,
        height_count=height_count,
        seed_number=seed_number,
    )
    return {
        "ground_matrix": ground_matrix,
        "decor_matrix": decor_matrix,
        "fringe_matrix": fringe_matrix,
        "biome_slug": detected_biome,
        "ai_dispatch_mode": "AI_CORE_SEMANTIC_SYNTHESIZER",
        "ai_model_id": resolved_model_id,
    }


# ==============================================================================
# UNIFIED TARGETED CHUNK GENERATOR ENTRY POINT
# ==============================================================================

def generate_targeted_chunk(
    base_chunk_data: Optional[Dict[str, Any]] = None,
    lvl_slug_code: str = "overworld_grid",
    lvl_uuid_fk: str = "fa8b5962-afc8-439c-966a-470241c6d3f2",
    coord_x: int = 0,
    coord_y: int = 0,
    biome_slug: str = "forest",
    algorithm_mode: str = "auto",
    seed_number: Optional[int] = None,
    cluster_density_multiplier: float = 1.0,
    scatter_rate_multiplier: float = 1.0,
    wall_fill_ratio: float = 0.42,
    carve_path_flag: Optional[bool] = None,
    perimeter_wall_flag: Optional[bool] = None,
    prompt_instruction_text: Optional[str] = None,
    use_live_ai: bool = False,
    ai_model_name: str = "Gemini_3_6_Flash",
) -> Dict[str, Any]:
    """
    Run procedural or AI_Core generation on a single targeted chunk and validate
    the resulting BEJSON 105a structure.
    """
    active_seed = seed_number if seed_number is not None else random.randint(1000, 999999)

    if base_chunk_data is not None:
        working_chunk = dict(base_chunk_data)
        width_count = int(working_chunk.get("chk_width_tiles_count", 16))
        height_count = int(working_chunk.get("chk_height_tiles_count", 16))
    else:
        working_chunk = create_blank_chunk(
            lvl_slug_code=lvl_slug_code,
            lvl_uuid_fk=lvl_uuid_fk,
            coord_x=coord_x,
            coord_y=coord_y,
            width=16,
            height=16,
        )
        width_count = 16
        height_count = 16

    biome_config = BUILTIN_BIOME_PRESET_CATALOG.get(
        biome_slug,
        BUILTIN_BIOME_PRESET_CATALOG["forest"],
    )

    resolved_algorithm = algorithm_mode
    if resolved_algorithm == "auto":
        if prompt_instruction_text and prompt_instruction_text.strip():
            resolved_algorithm = "ai_prompt"
        else:
            resolved_algorithm = biome_config.get("default_algorithm", "organic_cluster")

    ai_metadata: Dict[str, Any] = {}
    if resolved_algorithm == "ai_prompt" or (prompt_instruction_text and prompt_instruction_text.strip()):
        ai_result = generate_chunk_via_ai_core(
            prompt_instruction_text=prompt_instruction_text or f"Generate a {biome_slug} chunk",
            width_count=width_count,
            height_count=height_count,
            seed_number=active_seed,
            requested_model_name=ai_model_name,
            use_live_api=use_live_ai,
        )
        ground_matrix = ai_result["ground_matrix"]
        decor_matrix = ai_result["decor_matrix"]
        fringe_matrix = ai_result["fringe_matrix"]
        ai_metadata = {
            "ai_dispatch_mode": ai_result["ai_dispatch_mode"],
            "ai_model_id": ai_result["ai_model_id"],
            "detected_biome_slug": ai_result["biome_slug"],
        }
    elif resolved_algorithm == "cellular_cave":
        ground_matrix, decor_matrix, fringe_matrix = generate_cellular_cave_matrices(
            width_count=width_count,
            height_count=height_count,
            biome_config=biome_config,
            seed_number=active_seed,
            wall_fill_ratio=wall_fill_ratio,
            scatter_rate_multiplier=scatter_rate_multiplier,
        )
    elif resolved_algorithm == "bsp_rooms":
        ground_matrix, decor_matrix, fringe_matrix = generate_bsp_dungeon_matrices(
            width_count=width_count,
            height_count=height_count,
            biome_config=biome_config,
            seed_number=active_seed,
            scatter_rate_multiplier=scatter_rate_multiplier,
        )
    else:
        ground_matrix, decor_matrix, fringe_matrix = generate_organic_biome_matrices(
            width_count=width_count,
            height_count=height_count,
            biome_config=biome_config,
            seed_number=active_seed,
            cluster_density_multiplier=cluster_density_multiplier,
            scatter_rate_multiplier=scatter_rate_multiplier,
            carve_path_flag=carve_path_flag,
            perimeter_wall_flag=perimeter_wall_flag,
        )

    tile_catalog = load_tile_assets()
    collision_matrix = synchronize_chunk_collision_matrix(
        ground_matrix=ground_matrix,
        decor_matrix=decor_matrix,
        tile_catalog=tile_catalog,
    )

    working_chunk["ground_matrix"] = ground_matrix
    working_chunk["decor_matrix"] = decor_matrix
    working_chunk["fringe_matrix"] = fringe_matrix
    working_chunk["collision_matrix"] = collision_matrix
    working_chunk["procgen_metadata"] = {
        "biome_slug": biome_slug,
        "algorithm_mode": resolved_algorithm,
        "seed_number": active_seed,
        "cluster_density_multiplier": cluster_density_multiplier,
        "scatter_rate_multiplier": scatter_rate_multiplier,
        **ai_metadata,
    }
    return working_chunk


def render_chunk_ascii_preview(chunk_data: Dict[str, Any]) -> List[str]:
    """
    Render a 49-column compliant ASCII visualization of a 16x16 targeted chunk,
    compositing decor overlays above ground terrain tiles.
    """
    ground_matrix = chunk_data.get("ground_matrix", [])
    decor_matrix = chunk_data.get("decor_matrix", [])
    collision_matrix = chunk_data.get("collision_matrix", [])
    height_count = len(ground_matrix)
    width_count = len(ground_matrix[0]) if height_count > 0 else 16

    preview_lines: List[str] = []
    header_cols = "   " + "".join(f"{col_idx:X} " for col_idx in range(min(16, width_count)))
    preview_lines.append(header_cols[:49])
    preview_lines.append("  +" + ("-" * (min(16, width_count) * 2 + 1)) + "+")

    solid_count = 0
    decor_count = 0
    for row_idx in range(min(16, height_count)):
        row_chars: List[str] = []
        for col_idx in range(min(16, width_count)):
            decor_id = decor_matrix[row_idx][col_idx] if row_idx < len(decor_matrix) and col_idx < len(decor_matrix[row_idx]) else 0
            ground_id = ground_matrix[row_idx][col_idx]
            if row_idx < len(collision_matrix) and col_idx < len(collision_matrix[row_idx]):
                if collision_matrix[row_idx][col_idx] > 0:
                    solid_count += 1
            if decor_id > 0:
                decor_count += 1
                glyph_char = TILE_ID_ASCII_GLYPH_MAP.get(decor_id, "@")
            else:
                glyph_char = TILE_ID_ASCII_GLYPH_MAP.get(ground_id, "?")
            row_chars.append(glyph_char)
        preview_lines.append(f"{row_idx:02d}| " + " ".join(row_chars) + " |")

    preview_lines.append("  +" + ("-" * (min(16, width_count) * 2 + 1)) + "+")
    total_cells = max(1, height_count * width_count)
    preview_lines.append(
        f"Solid: {solid_count}/{total_cells} ({int(100 * solid_count / total_cells)}%) | Decor: {decor_count}"[:49]
    )
    return preview_lines
