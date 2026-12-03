#!/usr/bin/env python3
# ==============================================================================
# Map Editor Core Engine | BEJSON 105 Level & Chunk Serialization Suite
# Version 1.0.0 | Date Created: 2026-11-25
# Author: Elton Boehnen · boehnenelton2024@gmail.com · github.com/boehnenelton
# License: PolyForm Noncommercial License 1.0.0 (PolyForm-Noncommercial-1.0.0)
# RELATIONAL_ID: LIB_MAP_EDITOR_CORE_105_V100
# ==============================================================================

from __future__ import annotations

import os
import sys
import json
import base64
import logging
import datetime
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

MODULE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(MODULE_DIR, ".."))
DEFAULT_CONFIG_PATH = os.path.join(PROJECT_ROOT, "config", "config.json")

# Sibling families in lib/
LIB_DIR = os.path.join(PROJECT_ROOT, "lib")
for _fam in ("Core", "Standards", "Taxonomies", "Graphics", "Gaming_Editors"):
    _p = os.path.normpath(os.path.join(LIB_DIR, _fam))
    if os.path.isdir(_p) and _p not in sys.path:
        sys.path.insert(0, _p)

# Core and Gaming_Editors libraries integration
from lib_bejson_Core_bejson_core import (
    bejson_core_atomic_write,
    bejson_core_get_field_map,
    FIELD_MAP_CACHE_KEY
)
from lib_bejson_Core_bejson_validator import (
    validate_bejson,
    ValidationResult
)
from lib_bejson_Gaming_Editors_validator import (
    validate_gaming_editors_barrier
)

logger = logging.getLogger("MapEditorCore")
if not logger.handlers:
    handler = logging.StreamHandler(sys.stderr)
    formatter = logging.Formatter("[%(asctime)s] [%(levelname)s] [MapEditorCore] %(message)s")
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)


def resolve_doc_field_map(doc: Dict[str, Any]) -> Dict[str, int]:
    """
    Derive an O(1) field map with length-aware offset resolution.
    Handles both explicit Primary_Key in Fields (len == row_len) and
    unlisted column-0 record_uuid (len + 1 == row_len).
    """
    fields = [f["name"] if isinstance(f, dict) else f for f in doc.get("Fields", [])]
    values = doc.get("Values", [])
    if values and isinstance(values[0], list) and len(values[0]) == len(fields) + 1:
        offset = 1
    else:
        offset = 0

    field_map: Dict[str, int] = {}
    if offset == 1:
        field_map["record_uuid"] = 0
    for idx, name in enumerate(fields):
        field_map[name] = idx + offset
    return field_map



def _resolve_rel_cfg_path(raw_path: str, base_dir: str) -> str:
    if not raw_path:
        return raw_path
    if os.path.isabs(raw_path):
        return raw_path
    return os.path.normpath(os.path.join(base_dir, raw_path))

def load_config(config_path: Optional[str] = None) -> Dict[str, Any]:
    """Load JSON configuration with dynamic fallbacks."""
    target_path = config_path or DEFAULT_CONFIG_PATH
    if not os.path.isfile(target_path):
        return {
            "Format": "BEJSON",
            "Format_Version": "105a",
            "Format_Creator": "Elton Boehnen",
            "game_root_path": _resolve_rel_cfg_path("../../Shadow_Link_Awakeing", os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
            "asset_source_path": _resolve_rel_cfg_path("../Asset_Creator/exports", os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
            "server_host": "127.0.0.1",
            "server_port": 5056,
            "default_tile_size_px": 16,
            "default_chunk_cols": 16,
            "default_chunk_rows": 16
        }
    with open(target_path, "r", encoding="utf-8") as f:
        _cfg = json.load(f)
        _tool_base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        if isinstance(_cfg, dict):
            for _pk in ("game_root_path", "asset_source_path"):
                if isinstance(_cfg.get(_pk), str) and _cfg[_pk]:
                    _cfg[_pk] = _resolve_rel_cfg_path(_cfg[_pk], _tool_base)
        return _cfg


def save_config(cfg: Dict[str, Any], config_path: Optional[str] = None) -> None:
    """Save configuration to JSON file using core atomic write."""
    target_path = config_path or DEFAULT_CONFIG_PATH
    os.makedirs(os.path.dirname(target_path), exist_ok=True)
    bejson_core_atomic_write(target_path, cfg)


def resolve_game_path(cfg: Optional[Dict[str, Any]] = None) -> str:
    """Resolve active game root path."""
    if cfg is None:
        cfg = load_config()
    game_path = cfg.get("game_root_path", "")
    if game_path and os.path.isdir(game_path):
        return os.path.abspath(game_path)

    # Dynamic sibling resolution
    dev_parent = os.path.abspath(os.path.join(PROJECT_ROOT, "..", ".."))
    candidate = os.path.join(dev_parent, "Shadow_Link_Awakeing")
    if os.path.isdir(candidate):
        return candidate
    return game_path


def load_game_levels(game_root: Optional[str] = None) -> List[Dict[str, Any]]:
    """Load level list from game public/data/levels/levels.105.bejson using field map."""
    root = game_root or resolve_game_path()
    levels_path = os.path.join(root, "public", "data", "levels", "levels.105.bejson")
    if not os.path.isfile(levels_path):
        return [
            {
                "lvl_uuid": "fa8b5962-afc8-439c-966a-470241c6d3f0",
                "lvl_slug_code": "shadow_cave",
                "lvl_display_title": "[GAME WORLD 1] Shadow Cave (Home Base)",
                "lvl_environment_zone_type": "CAVERN_DUNGEON",
                "lvl_width_tiles_count": 32,
                "lvl_height_tiles_count": 32,
                "lvl_tile_unit_size_px": 16
            },
            {
                "lvl_uuid": "fa8b5962-afc8-439c-966a-470241c6d3f2",
                "lvl_slug_code": "overworld_grid",
                "lvl_display_title": "[GAME WORLD 1] Overworld 8x8 Sector Grid",
                "lvl_environment_zone_type": "OVERWORLD_FIELD",
                "lvl_width_tiles_count": 256,
                "lvl_height_tiles_count": 256,
                "lvl_tile_unit_size_px": 16
            },
            {
                "lvl_uuid": "fa8b5962-afc8-439c-966a-470241c6d3f1",
                "lvl_slug_code": "debug_chamber",
                "lvl_display_title": "[DEBUG DOMAIN] Item & Feature Test Chamber",
                "lvl_environment_zone_type": "SAFE_HUB",
                "lvl_width_tiles_count": 64,
                "lvl_height_tiles_count": 64,
                "lvl_tile_unit_size_px": 16
            }
        ]

    try:
        with open(levels_path, "r", encoding="utf-8") as f:
            doc = json.load(f)
        field_map = resolve_doc_field_map(doc)
        levels = []
        for row in doc.get("Values", []):
            levels.append({
                "lvl_uuid": row[field_map["lvl_uuid"]] if "lvl_uuid" in field_map else row[0],
                "lvl_slug_code": row[field_map["lvl_slug_code"]] if "lvl_slug_code" in field_map else "level",
                "lvl_display_title": row[field_map["lvl_display_title"]] if "lvl_display_title" in field_map else "Level",
                "lvl_environment_zone_type": row[field_map["lvl_environment_zone_type"]] if "lvl_environment_zone_type" in field_map else "WORLD",
                "lvl_width_tiles_count": row[field_map["lvl_width_tiles_count"]] if "lvl_width_tiles_count" in field_map else 32,
                "lvl_height_tiles_count": row[field_map["lvl_height_tiles_count"]] if "lvl_height_tiles_count" in field_map else 32,
                "lvl_tile_unit_size_px": row[field_map["lvl_tile_unit_size_px"]] if "lvl_tile_unit_size_px" in field_map else 16
            })
        return levels
    except Exception as exc:
        logger.error("Failed to parse levels file: %s", exc)
        return []


def list_chunk_files(game_root: Optional[str] = None) -> List[Dict[str, Any]]:
    """Scan and list all chunk BEJSON files."""
    root = game_root or resolve_game_path()
    chunks_dir = os.path.join(root, "public", "data", "chunks")
    chunks = []
    if os.path.isdir(chunks_dir):
        for fname in sorted(os.listdir(chunks_dir)):
            if fname.endswith(".bejson"):
                full_path = os.path.join(chunks_dir, fname)
                chunks.append({
                    "filename": fname,
                    "filepath": full_path,
                    "is_game_file": True
                })

    local_exports = os.path.join(PROJECT_ROOT, "exports")
    if os.path.isdir(local_exports):
        for fname in sorted(os.listdir(local_exports)):
            if fname.endswith(".bejson"):
                full_path = os.path.join(local_exports, fname)
                chunks.append({
                    "filename": fname,
                    "filepath": full_path,
                    "is_game_file": False
                })
    return chunks


def load_chunk_data(filepath: str) -> Dict[str, Any]:
    """Load and unpack a BEJSON 105 chunk file using Core field map caching."""
    if not os.path.isfile(filepath):
        raise FileNotFoundError(f"Chunk file not found: {filepath}")

    with open(filepath, "r", encoding="utf-8") as f:
        doc = json.load(f)

    field_map = resolve_doc_field_map(doc)
    values = doc.get("Values", [])
    if not values:
        raise ValueError("No records found in chunk file")

    row = values[0]
    def _get_val(k: str, default: Any = None) -> Any:
        if k in field_map and field_map[k] < len(row):
            return row[field_map[k]]
        return default

    def _parse_matrix(raw: Any, width: int = 16, height: int = 16, default_val: int = 0) -> List[List[int]]:
        if isinstance(raw, str):
            try:
                parsed = json.loads(raw)
                if isinstance(parsed, list) and len(parsed) > 0 and isinstance(parsed[0], list):
                    return parsed
            except Exception:
                pass
        return [[default_val for _ in range(width)] for _ in range(height)]

    width = int(_get_val("chk_width_tiles_count", 16))
    height = int(_get_val("chk_height_tiles_count", 16))

    ground = _parse_matrix(_get_val("chk_ground_layer_matrix_json"), width, height, 1)
    decor = _parse_matrix(_get_val("chk_decor_layer_matrix_json"), width, height, 0)
    fringe = _parse_matrix(_get_val("chk_fringe_layer_matrix_json"), width, height, 0)
    collision = _parse_matrix(_get_val("chk_collision_bitmask_matrix_json"), width, height, 0)

    val_res = validate_bejson(doc)

    return {
        "chk_uuid": _get_val("chk_uuid", str(uuid.uuid4())),
        "chk_record_type": _get_val("chk_record_type", "TileChunkMatrix"),
        "chk_storage_encoding_type": _get_val("chk_storage_encoding_type", "DENSE_MATRIX_16X16"),
        "chk_lvl_uuid_fk": _get_val("chk_lvl_uuid_fk", ""),
        "chk_lvl_slug_code": _get_val("chk_lvl_slug_code", "shadow_cave"),
        "chk_grid_coord_x_index": int(_get_val("chk_grid_coord_x_index", 0)),
        "chk_grid_coord_y_index": int(_get_val("chk_grid_coord_y_index", 0)),
        "chk_width_tiles_count": width,
        "chk_height_tiles_count": height,
        "ground_matrix": ground,
        "decor_matrix": decor,
        "fringe_matrix": fringe,
        "collision_matrix": collision,
        "filepath": filepath,
        "filename": os.path.basename(filepath),
        "validation_warnings": val_res.warnings,
        "is_valid": val_res.valid
    }


def create_blank_chunk(
    lvl_slug_code: str = "shadow_cave",
    lvl_uuid_fk: str = "fa8b5962-afc8-439c-966a-470241c6d3f0",
    coord_x: int = 0,
    coord_y: int = 0,
    width: int = 16,
    height: int = 16
) -> Dict[str, Any]:
    """Generate a blank 16x16 chunk initialized with floor and border walls."""
    ground = [[1 for _ in range(width)] for _ in range(height)]
    decor = [[0 for _ in range(width)] for _ in range(height)]
    fringe = [[0 for _ in range(width)] for _ in range(height)]
    collision = [[0 for _ in range(width)] for _ in range(height)]

    # Perimeter walls as default collision
    for r in range(height):
        for c in range(width):
            if r == 0 or r == height - 1 or c == 0 or c == width - 1:
                collision[r][c] = 1
                ground[r][c] = 2

    chk_uuid = str(uuid.uuid4())
    fname = f"{lvl_slug_code}_chunk_{coord_x}_{coord_y}.105a.bejson"
    return {
        "chk_uuid": chk_uuid,
        "chk_record_type": "TileChunkMatrix",
        "chk_storage_encoding_type": "DENSE_MATRIX_16X16",
        "chk_lvl_uuid_fk": lvl_uuid_fk,
        "chk_lvl_slug_code": lvl_slug_code,
        "chk_grid_coord_x_index": coord_x,
        "chk_grid_coord_y_index": coord_y,
        "chk_width_tiles_count": width,
        "chk_height_tiles_count": height,
        "ground_matrix": ground,
        "decor_matrix": decor,
        "fringe_matrix": fringe,
        "collision_matrix": collision,
        "filename": fname,
        "filepath": os.path.join(PROJECT_ROOT, "exports", fname)
    }


def save_chunk_data(chunk_data: Dict[str, Any], target_path: Optional[str] = None) -> Tuple[str, ValidationResult]:
    """
    Save chunk data into a valid BEJSON 105a document validated via Core validator
    and written via atomic core writer.
    """
    chk_uuid = chunk_data.get("chk_uuid") or str(uuid.uuid4())
    lvl_uuid_fk = chunk_data.get("chk_lvl_uuid_fk", "fa8b5962-afc8-439c-966a-470241c6d3f0")
    lvl_slug = chunk_data.get("chk_lvl_slug_code", "shadow_cave")
    coord_x = int(chunk_data.get("chk_grid_coord_x_index", 0))
    coord_y = int(chunk_data.get("chk_grid_coord_y_index", 0))
    width = int(chunk_data.get("chk_width_tiles_count", 16))
    height = int(chunk_data.get("chk_height_tiles_count", 16))

    ground_json = json.dumps(chunk_data.get("ground_matrix", []))
    decor_json = json.dumps(chunk_data.get("decor_matrix", []))
    fringe_json = json.dumps(chunk_data.get("fringe_matrix", []))
    collision_json = json.dumps(chunk_data.get("collision_matrix", []))

    utc_now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    fields = [
        {"name": "chk_record_type", "type": "string", "field_uuid": "e1a2b3c4-1111-4000-8000-000000000001"},
        {"name": "chk_storage_encoding_type", "type": "string", "field_uuid": "e1a2b3c4-1111-4000-8000-000000000002"},
        {"name": "chk_lvl_uuid_fk", "type": "string", "field_uuid": "e1a2b3c4-1111-4000-8000-000000000003"},
        {"name": "chk_lvl_slug_code", "type": "string", "field_uuid": "e1a2b3c4-1111-4000-8000-000000000004"},
        {"name": "chk_grid_coord_x_index", "type": "integer", "field_uuid": "e1a2b3c4-1111-4000-8000-000000000005"},
        {"name": "chk_grid_coord_y_index", "type": "integer", "field_uuid": "e1a2b3c4-1111-4000-8000-000000000006"},
        {"name": "chk_width_tiles_count", "type": "integer", "field_uuid": "e1a2b3c4-1111-4000-8000-000000000007"},
        {"name": "chk_height_tiles_count", "type": "integer", "field_uuid": "e1a2b3c4-1111-4000-8000-000000000008"},
        {"name": "chk_ground_layer_matrix_json", "type": "string", "field_uuid": "e1a2b3c4-1111-4000-8000-000000000009"},
        {"name": "chk_decor_layer_matrix_json", "type": "string", "field_uuid": "e1a2b3c4-1111-4000-8000-000000000010"},
        {"name": "chk_fringe_layer_matrix_json", "type": "string", "field_uuid": "e1a2b3c4-1111-4000-8000-000000000011"},
        {"name": "chk_collision_bitmask_matrix_json", "type": "string", "field_uuid": "e1a2b3c4-1111-4000-8000-000000000012"},
        {"name": "chk_created_utc_timestamp", "type": "string", "field_uuid": "e1a2b3c4-1111-4000-8000-000000000013"}
    ]

    values = [
        [
            chk_uuid,
            "TileChunkMatrix",
            "DENSE_MATRIX_16X16",
            lvl_uuid_fk,
            lvl_slug,
            coord_x,
            coord_y,
            width,
            height,
            ground_json,
            decor_json,
            fringe_json,
            collision_json,
            utc_now
        ]
    ]

    bejson_doc = {
        "Format": "BEJSON",
        "Format_Version": "105a",
        "Format_Creator": "Elton Boehnen",
        "Records_Type": ["TileChunkMatrix"],
        "Fields": fields,
        "Values": values
    }

    # Strict Validation via Core validator
    val_res = validate_bejson(bejson_doc)
    if not val_res.valid:
        error_msg = f"BEJSON validation failed for chunk: {', '.join(val_res.errors)}"
        logger.error(error_msg)
        raise ValueError(error_msg)

    if not target_path:
        fname = chunk_data.get("filename") or f"{lvl_slug}_chunk_{coord_x}_{coord_y}.105a.bejson"
        target_path = os.path.join(PROJECT_ROOT, "exports", fname)

    os.makedirs(os.path.dirname(os.path.abspath(target_path)), exist_ok=True)
    bejson_core_atomic_write(target_path, bejson_doc)
    logger.info("Saved and validated chunk %s at %s", chk_uuid, target_path)
    return target_path, val_res


def load_tile_assets(game_root: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Load tile assets from tiles_manifest.105a.bejson, supplemented with
    rich procedural textures and Base64 sidecars.
    """
    root = game_root or resolve_game_path()
    manifest_path = os.path.join(root, "public", "data", "tiles", "tiles_manifest.105a.bejson")

    tiles: List[Dict[str, Any]] = [
        {"tile_id": 0, "slug": "dark_tile", "name": "Dark Floor", "category": "GROUND_TERRAIN", "solid": False, "color": "#18181B", "pattern": "dots", "data_uri": None},
        {"tile_id": 1, "slug": "stone_floor", "name": "Stone Paver", "category": "GROUND_TERRAIN", "solid": False, "color": "#3F3F46", "pattern": "bricks", "data_uri": None},
        {"tile_id": 2, "slug": "stone_wall", "name": "Stone Wall", "category": "WALL_BOUNDARY", "solid": True, "color": "#71717A", "pattern": "crosshatch", "data_uri": None},
        {"tile_id": 3, "slug": "cavern_water", "name": "Cavern Water", "category": "LIQUID_HAZARD", "solid": True, "color": "#0284C7", "pattern": "waves", "data_uri": None},
        {"tile_id": 4, "slug": "mossy_rock", "name": "Mossy Rock Wall", "category": "WALL_BOUNDARY", "solid": True, "color": "#166534", "pattern": "rough", "data_uri": None},
        {"tile_id": 5, "slug": "dungeon_grate", "name": "Iron Floor Grate", "category": "GROUND_TERRAIN", "solid": False, "color": "#52525B", "pattern": "grid", "data_uri": None},
        {"tile_id": 6, "slug": "wooden_crate", "name": "Wooden Crate", "category": "DECOR_OVERLAY", "solid": True, "color": "#B45309", "pattern": "box", "data_uri": None},
        {"tile_id": 7, "slug": "spike_trap", "name": "Spike Trap", "category": "LIQUID_HAZARD", "solid": False, "color": "#DC2626", "pattern": "spikes", "data_uri": None},
        {"tile_id": 8, "slug": "torch_sconce", "name": "Wall Torch Sconce", "category": "DECOR_OVERLAY", "solid": False, "color": "#F59E0B", "pattern": "flame", "data_uri": None},
        {"tile_id": 9, "slug": "fringe_canopy", "name": "Ceiling Stalactite", "category": "FRINGE_CANOPY", "solid": False, "color": "#27272A", "pattern": "fringe", "data_uri": None},
        {"tile_id": 10, "slug": "grass_tile", "name": "Hyrule Grass", "category": "GROUND_TERRAIN", "solid": False, "color": "#15803D", "pattern": "dots", "data_uri": None},
        {"tile_id": 11, "slug": "tall_grass", "name": "Dense Grass Cluster", "category": "GROUND_TERRAIN", "solid": False, "color": "#166534", "pattern": "rough", "data_uri": None},
        {"tile_id": 12, "slug": "dirt_path", "name": "Dirt Trail", "category": "GROUND_TERRAIN", "solid": False, "color": "#78350F", "pattern": "dots", "data_uri": None},
        {"tile_id": 13, "slug": "sand_tile", "name": "Gerudo Sand", "category": "GROUND_TERRAIN", "solid": False, "color": "#CA8A04", "pattern": "waves", "data_uri": None},
        {"tile_id": 14, "slug": "obsidian_tile", "name": "Obsidian Floor", "category": "GROUND_TERRAIN", "solid": False, "color": "#3B0764", "pattern": "bricks", "data_uri": None},
        {"tile_id": 15, "slug": "forest_bush", "name": "Thorn Bush", "category": "DECOR_OVERLAY", "solid": True, "color": "#22C55E", "pattern": "rough", "data_uri": None},
        {"tile_id": 16, "slug": "apple_tree", "name": "Ancient Tree", "category": "DECOR_OVERLAY", "solid": True, "color": "#14532D", "pattern": "crosshatch", "data_uri": None},
        {"tile_id": 17, "slug": "obsidian_pillar", "name": "Sanctuary Pillar", "category": "WALL_BOUNDARY", "solid": True, "color": "#581C87", "pattern": "bricks", "data_uri": None},
        {"tile_id": 18, "slug": "desert_cactus", "name": "Desert Cactus", "category": "DECOR_OVERLAY", "solid": True, "color": "#4D7C0F", "pattern": "spikes", "data_uri": None},
        {"tile_id": 19, "slug": "wild_flower", "name": "Wildflower Scatter", "category": "DECOR_OVERLAY", "solid": False, "color": "#F43F5E", "pattern": "flame", "data_uri": None}
    ]

    if os.path.isfile(manifest_path):
        try:
            with open(manifest_path, "r", encoding="utf-8") as f:
                doc = json.load(f)
            field_map = resolve_doc_field_map(doc)
            for r in doc.get("Values", []):
                t_idx = r[field_map["tile_integer_index_code"]] if "tile_integer_index_code" in field_map else None
                slug = r[field_map["tile_slug_code"]] if "tile_slug_code" in field_map else None
                solid = r[field_map["tile_is_solid_blocking_flag"]] if "tile_is_solid_blocking_flag" in field_map else False
                cat = r[field_map["tile_layer_category_type"]] if "tile_layer_category_type" in field_map else "GROUND_TERRAIN"
                uri = r[field_map["tile_image_source_data_uri"]] if "tile_image_source_data_uri" in field_map else None
                if t_idx is not None:
                    matched = next((t for t in tiles if t["tile_id"] == t_idx), None)
                    if matched:
                        if slug: matched["slug"] = slug
                        matched["solid"] = bool(solid)
                        if cat: matched["category"] = cat
                        if uri: matched["data_uri"] = uri
                    else:
                        tiles.append({
                            "tile_id": t_idx,
                            "slug": slug or f"tile_{t_idx}",
                            "name": (slug or f"tile_{t_idx}").replace("_", " ").title(),
                            "category": cat,
                            "solid": bool(solid),
                            "color": "#6366F1",
                            "pattern": "solid",
                            "data_uri": uri
                        })
        except Exception as exc:
            logger.warning("Error reading tiles manifest %s: %s", manifest_path, exc)

    return tiles
