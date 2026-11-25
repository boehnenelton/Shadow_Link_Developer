#!/usr/bin/env python3
# ==============================================================================
# Map Editor Studio Flask Application | BEJSON 105 Level & Chunk Studio
# Version 1.0.0 | Date Created: 2026-11-25
# Author: Elton Boehnen · boehnenelton2024@gmail.com · github.com/boehnenelton
# License: PolyForm Noncommercial License 1.0.0 (PolyForm-Noncommercial-1.0.0)
# RELATIONAL_ID: APP_MAP_EDITOR_FLASK_V100
# ==============================================================================

import os
import sys
import json
import logging
import argparse
from flask import Flask, request, jsonify, render_template, send_from_directory, abort

SCRIPT_PATH = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_PATH not in sys.path:
    sys.path.insert(0, SCRIPT_PATH)

from lib.map_editor_core import (
    load_config,
    save_config,
    resolve_game_path,
    load_game_levels,
    list_chunk_files,
    load_chunk_data,
    create_blank_chunk,
    save_chunk_data,
    load_tile_assets
)
from lib.map_editor_procgen import (
    load_biome_catalog,
    generate_targeted_chunk
)
from lib.Core.lib_bejson_Core_bejson_validator import (
    validate_bejson,
    bejson_validator_get_report
)

# Configure logging
LOG_FILE = os.path.join(SCRIPT_PATH, "server.log")
logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] [%(levelname)s] [MapEditorApp] %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler(sys.stderr)
    ]
)
logger = logging.getLogger("MapEditorApp")

app = Flask(
    __name__,
    template_folder=os.path.join(SCRIPT_PATH, "templates"),
    static_folder=os.path.join(SCRIPT_PATH, "static")
)


@app.route("/")
def index():
    """Render the primary single-page BEHTML Map Editor interface."""
    return render_template("index.html")


@app.route("/api/status", methods=["GET"])
def api_status():
    """Health check and configuration summary."""
    cfg = load_config()
    game_path = resolve_game_path(cfg)
    levels = load_game_levels(game_path)
    chunks = list_chunk_files(game_path)
    tiles = load_tile_assets(game_path)
    return jsonify({
        "status": "online",
        "service": "Map Editor Studio",
        "version": "1.0.0",
        "game_root_configured": bool(game_path and os.path.isdir(game_path)),
        "game_root_path": game_path,
        "levels_count": len(levels),
        "chunks_count": len(chunks),
        "tiles_count": len(tiles)
    })


@app.route("/api/config", methods=["GET", "POST"])
def api_config():
    """Retrieve or update server configuration."""
    if request.method == "GET":
        return jsonify(load_config())

    payload = request.get_json(force=True, silent=True) or {}
    cfg = load_config()
    for k in ("game_root_path", "asset_source_path", "server_port", "default_tile_size_px", "default_chunk_cols", "default_chunk_rows"):
        if k in payload:
            cfg[k] = payload[k]
    save_config(cfg)
    logger.info("Configuration updated: %s", cfg)
    return jsonify({"success": True, "config": cfg})


@app.route("/api/levels", methods=["GET"])
def api_levels():
    """List all game levels and zones."""
    cfg = load_config()
    game_path = resolve_game_path(cfg)
    levels = load_game_levels(game_path)
    return jsonify({"success": True, "levels": levels})


@app.route("/api/chunks", methods=["GET"])
def api_chunks():
    """List all available chunk files."""
    cfg = load_config()
    game_path = resolve_game_path(cfg)
    chunks = list_chunk_files(game_path)
    return jsonify({"success": True, "chunks": chunks})


@app.route("/api/chunk", methods=["GET"])
def api_get_chunk():
    """Load and return matrix data for a specific chunk file."""
    filepath = request.args.get("filepath")
    filename = request.args.get("filename")

    if not filepath and filename:
        cfg = load_config()
        game_path = resolve_game_path(cfg)
        game_chunk = os.path.join(game_path, "public", "data", "chunks", filename)
        local_chunk = os.path.join(SCRIPT_PATH, "exports", filename)
        if os.path.isfile(game_chunk):
            filepath = game_chunk
        elif os.path.isfile(local_chunk):
            filepath = local_chunk

    if not filepath or not os.path.isfile(filepath):
        # If no file found or requested, load default cave chunk or create blank
        cfg = load_config()
        game_path = resolve_game_path(cfg)
        default_chunk = os.path.join(game_path, "public", "data", "chunks", "cave_chunk_0_0.105.bejson")
        if os.path.isfile(default_chunk):
            filepath = default_chunk
        else:
            blank = create_blank_chunk()
            return jsonify({"success": True, "chunk": blank, "is_new": True})

    try:
        data = load_chunk_data(filepath)
        return jsonify({"success": True, "chunk": data})
    except Exception as exc:
        logger.error("Failed to load chunk %s: %s", filepath, exc)
        return jsonify({"success": False, "error": str(exc)}), 400


@app.route("/api/chunk/new", methods=["POST"])
def api_new_chunk():
    """Create a new blank chunk structure."""
    payload = request.get_json(force=True, silent=True) or {}
    lvl_slug = payload.get("lvl_slug_code", "shadow_cave")
    lvl_uuid = payload.get("lvl_uuid_fk", "fa8b5962-afc8-439c-966a-470241c6d3f0")
    coord_x = int(payload.get("chk_grid_coord_x_index", 0))
    coord_y = int(payload.get("chk_grid_coord_y_index", 0))
    width = int(payload.get("chk_width_tiles_count", 16))
    height = int(payload.get("chk_height_tiles_count", 16))

    chunk = create_blank_chunk(
        lvl_slug_code=lvl_slug,
        lvl_uuid_fk=lvl_uuid,
        coord_x=coord_x,
        coord_y=coord_y,
        width=width,
        height=height
    )
    return jsonify({"success": True, "chunk": chunk})


@app.route("/api/chunk/save", methods=["POST"])
def api_save_chunk():
    """Save chunk matrix data to BEJSON 105 file validated through Core."""
    payload = request.get_json(force=True, silent=True) or {}
    chunk_data = payload.get("chunk")
    if not chunk_data:
        return jsonify({"success": False, "error": "Missing 'chunk' payload"}), 400

    sync_to_game = bool(payload.get("sync_to_game", False))
    cfg = load_config()
    game_path = resolve_game_path(cfg)

    filename = chunk_data.get("filename") or f"{chunk_data.get('chk_lvl_slug_code', 'level')}_chunk_{chunk_data.get('chk_grid_coord_x_index', 0)}_{chunk_data.get('chk_grid_coord_y_index', 0)}.105a.bejson"
    local_path = os.path.join(SCRIPT_PATH, "exports", filename)

    try:
        saved_path, val_res = save_chunk_data(chunk_data, local_path)
    except Exception as exc:
        return jsonify({"success": False, "error": f"Validation/Save error: {exc}"}), 400

    # Optional sync to game
    game_saved_path = None
    if sync_to_game and os.path.isdir(os.path.join(game_path, "public", "data", "chunks")):
        game_target = os.path.join(game_path, "public", "data", "chunks", filename)
        save_chunk_data(chunk_data, game_target)
        game_saved_path = game_target
        logger.info("Synchronized chunk to game repository at: %s", game_target)

    return jsonify({
        "success": True,
        "saved_path": saved_path,
        "filename": filename,
        "game_synced_path": game_saved_path,
        "validation_valid": val_res.valid,
        "validation_warnings": val_res.warnings
    })


@app.route("/api/chunk/validate", methods=["POST"])
def api_validate_chunk():
    """Directly validate incoming chunk document using Core validator."""
    payload = request.get_json(force=True, silent=True) or {}
    chunk_data = payload.get("chunk")
    if not chunk_data:
        return jsonify({"success": False, "error": "Missing 'chunk' payload"}), 400

    res = validate_bejson(chunk_data)
    return jsonify({
        "success": True,
        "valid": res.valid,
        "errors": res.errors,
        "warnings": res.warnings,
        "report": bejson_validator_get_report(chunk_data)
    })


@app.route("/api/tiles", methods=["GET"])
def api_tiles():
    """Return available tile graphic assets and palettes."""
    cfg = load_config()
    game_path = resolve_game_path(cfg)
    tiles = load_tile_assets(game_path)
    return jsonify({"success": True, "tiles": tiles})


@app.route("/api/biomes", methods=["GET"])
def api_biomes():
    """Return available biome presets and procedural cluster/scatter configurations."""
    cfg = load_config()
    game_path = resolve_game_path(cfg)
    biomes = load_biome_catalog(game_path)
    return jsonify({"success": True, "biomes": biomes})


@app.route("/api/chunk/generate", methods=["POST"])
def api_generate_chunk():
    """Synthesize procedural or AI_Core tile layers onto the targeted chunk."""
    payload = request.get_json(force=True, silent=True) or {}
    base_chunk = payload.get("chunk")
    lvl_slug = payload.get("lvl_slug_code") or (base_chunk.get("chk_lvl_slug_code") if isinstance(base_chunk, dict) else "overworld_grid")
    lvl_uuid = payload.get("lvl_uuid_fk") or (base_chunk.get("chk_lvl_uuid_fk") if isinstance(base_chunk, dict) else "fa8b5962-afc8-439c-966a-470241c6d3f2")
    coord_x = int(payload.get("coord_x", base_chunk.get("chk_grid_coord_x_index", 0) if isinstance(base_chunk, dict) else 0))
    coord_y = int(payload.get("coord_y", base_chunk.get("chk_grid_coord_y_index", 0) if isinstance(base_chunk, dict) else 0))

    biome_slug = str(payload.get("biome_slug", "forest"))
    algorithm_mode = str(payload.get("algorithm_mode", "auto"))
    raw_seed = payload.get("seed_number")
    seed_number = int(raw_seed) if raw_seed not in (None, "") else None
    cluster_density = float(payload.get("cluster_density", 1.0))
    scatter_rate = float(payload.get("scatter_rate", 1.0))
    wall_fill_ratio = float(payload.get("wall_fill_ratio", 0.42))
    carve_path = payload.get("carve_path")
    perimeter_walls = payload.get("perimeter_walls")
    prompt_text = payload.get("prompt_instruction")
    use_live_ai = bool(payload.get("use_live_ai", False))
    ai_model_name = str(payload.get("ai_model_name", "Gemini_3_6_Flash"))

    try:
        generated_chunk = generate_targeted_chunk(
            base_chunk_data=base_chunk if isinstance(base_chunk, dict) else None,
            lvl_slug_code=lvl_slug,
            lvl_uuid_fk=lvl_uuid,
            coord_x=coord_x,
            coord_y=coord_y,
            biome_slug=biome_slug,
            algorithm_mode=algorithm_mode,
            seed_number=seed_number,
            cluster_density_multiplier=cluster_density,
            scatter_rate_multiplier=scatter_rate,
            wall_fill_ratio=wall_fill_ratio,
            carve_path_flag=bool(carve_path) if carve_path is not None else None,
            perimeter_wall_flag=bool(perimeter_walls) if perimeter_walls is not None else None,
            prompt_instruction_text=prompt_text,
            use_live_ai=use_live_ai,
            ai_model_name=ai_model_name,
        )
        return jsonify({
            "success": True,
            "chunk": generated_chunk,
            "procgen_metadata": generated_chunk.get("procgen_metadata", {}),
        })
    except Exception as exc:
        logger.error("Procedural chunk generation failed: %s", exc)
        return jsonify({"success": False, "error": str(exc)}), 400


def main():
    parser = argparse.ArgumentParser(description="Map Editor Studio Backend Server")
    parser.add_argument("--host", default="127.0.0.1", help="Host interface (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=5056, help="Port (default: 5056)")
    parser.add_argument("--debug", action="store_true", help="Run with debug enabled")
    args = parser.parse_args()

    cfg = load_config()
    host = args.host or cfg.get("server_host", "127.0.0.1")
    port = args.port or cfg.get("server_port", 5056)

    logger.info("Starting Map Editor Studio on http://%s:%d", host, port)
    app.run(host=host, port=port, debug=args.debug)


if __name__ == "__main__":
    main()
