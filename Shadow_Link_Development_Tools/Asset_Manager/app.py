#!/usr/bin/env python3
# ==============================================================================
# Asset Manager Flask Application | BEJSON 105 Asset Studio & Sync Suite
# Version 1.0.0 | Date Created: 2026-11-22
# Author: Elton Boehnen · boehnenelton2024@gmail.com · github.com/boehnenelton
# License: PolyForm Noncommercial License 1.0.0 (PolyForm-Noncommercial-1.0.0)
# RELATIONAL_ID: APP_ASSET_MANAGER_FLASK_V100
# ==============================================================================

import os
import sys
import json
import logging
import argparse
import subprocess
from flask import Flask, request, jsonify, render_template, send_from_directory, abort

SCRIPT_PATH = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_PATH not in sys.path:
    sys.path.insert(0, SCRIPT_PATH)

from lib.asset_inspector_core import (
    load_config,
    save_config,
    scan_game_assets,
    scan_source_assets,
    compare_assets,
    import_asset_to_game
)

# Configure logging
LOG_FILE = os.path.join(SCRIPT_PATH, "server.log")
logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] [%(levelname)s] [AssetManagerApp] %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler(sys.stderr)
    ]
)
logger = logging.getLogger("AssetManagerApp")

app = Flask(
    __name__,
    template_folder=os.path.join(SCRIPT_PATH, "templates"),
    static_folder=os.path.join(SCRIPT_PATH, "static")
)


@app.route("/")
def index():
    """Render the primary single-page Asset Manager interface."""
    return render_template("index.html")


@app.route("/api/status", methods=["GET"])
def api_status():
    """Health check and high-level configuration status."""
    cfg = load_config()
    game_path = cfg.get("game_root_path", "")
    src_path = cfg.get("asset_source_path", "")
    return jsonify({
        "status": "online",
        "service": "Asset Manager Studio",
        "version": "1.0.0",
        "game_root_configured": bool(game_path and os.path.isdir(game_path)),
        "source_root_configured": bool(src_path and os.path.isdir(src_path)),
        "game_root_path": game_path,
        "asset_source_path": src_path
    })


@app.route("/api/config", methods=["GET", "POST"])
def api_config():
    """Retrieve or update the asset manager configuration."""
    if request.method == "GET":
        cfg = load_config()
        return jsonify(cfg)

    # POST update
    payload = request.get_json(force=True, silent=True) or {}
    current_cfg = load_config()

    if "game_root_path" in payload:
        current_cfg["game_root_path"] = str(payload["game_root_path"]).strip()
    if "asset_source_path" in payload:
        current_cfg["asset_source_path"] = str(payload["asset_source_path"]).strip()
    if "server_port" in payload:
        try:
            current_cfg["server_port"] = int(payload["server_port"])
        except (ValueError, TypeError):
            pass
    if "auto_backup_manifests" in payload:
        current_cfg["auto_backup_manifests"] = bool(payload["auto_backup_manifests"])

    save_config(current_cfg)
    logger.info("Configuration updated by client: %s", current_cfg)
    return jsonify({"success": True, "config": current_cfg})


@app.route("/api/game/assets", methods=["GET"])
def api_game_assets():
    """Enumerate all installed physical assets and manifest records in the game engine."""
    cfg = load_config()
    game_path = cfg.get("game_root_path", "")
    if not game_path or not os.path.isdir(game_path):
        return jsonify({
            "valid": False,
            "error": "Game root path is not configured or does not exist on disk."
        }), 400

    scan_res = scan_game_assets(game_path)
    return jsonify(scan_res)


@app.route("/api/source/assets", methods=["GET"])
def api_source_assets():
    """Enumerate all generated assets in the exports or source dropzone."""
    cfg = load_config()
    src_path = cfg.get("asset_source_path", "")
    if not src_path or not os.path.isdir(src_path):
        return jsonify({
            "valid": False,
            "error": "Asset source/export path is not configured or does not exist on disk."
        }), 400

    scan_res = scan_source_assets(src_path)
    return jsonify(scan_res)


@app.route("/api/diff", methods=["GET"])
def api_diff():
    """Compare source assets against installed game assets and report differences."""
    cfg = load_config()
    game_path = cfg.get("game_root_path", "")
    src_path = cfg.get("asset_source_path", "")

    if not game_path or not os.path.isdir(game_path):
        return jsonify({"valid": False, "error": "Invalid game root path."}), 400
    if not src_path or not os.path.isdir(src_path):
        return jsonify({"valid": False, "error": "Invalid asset source path."}), 400

    game_scan = scan_game_assets(game_path)
    src_scan = scan_source_assets(src_path)

    comparison = compare_assets(src_scan.get("assets", []), game_scan.get("assets", []))
    
    counts = {
        "total_source": len(src_scan.get("assets", [])),
        "total_game": len(game_scan.get("assets", [])),
        "new": sum(1 for c in comparison if c["status"] == "NEW"),
        "newer_in_source": sum(1 for c in comparison if c["status"] == "NEWER_IN_SOURCE"),
        "identical": sum(1 for c in comparison if c["status"] == "IDENTICAL"),
        "different": sum(1 for c in comparison if c["status"] == "DIFFERENT")
    }

    return jsonify({
        "valid": True,
        "counts": counts,
        "comparison": comparison
    })


@app.route("/api/import", methods=["POST"])
def api_import():
    """Import a single asset or multiple selected assets into the game engine."""
    payload = request.get_json(force=True, silent=True) or {}
    asset_name = payload.get("asset_name")
    asset_names = payload.get("asset_names")
    category = payload.get("category", "sprites")
    inject_b64 = payload.get("inject_base64", True)

    cfg = load_config()
    game_path = cfg.get("game_root_path", "")
    src_path = cfg.get("asset_source_path", "")

    if not game_path or not os.path.isdir(game_path):
        return jsonify({"success": False, "error": "Invalid game root path."}), 400
    if not src_path or not os.path.isdir(src_path):
        return jsonify({"success": False, "error": "Invalid asset source path."}), 400

    targets = []
    if asset_name:
        targets.append(asset_name)
    elif asset_names and isinstance(asset_names, list):
        targets.extend(asset_names)

    if not targets:
        return jsonify({"success": False, "error": "No asset name(s) specified for import."}), 400

    results = []
    success_count = 0
    for target in targets:
        res = import_asset_to_game(
            asset_name=target,
            source_path=src_path,
            game_root_path=game_path,
            category=category,
            inject_base64=inject_b64
        )
        if res.get("success"):
            success_count += 1
        results.append(res)

    return jsonify({
        "success": success_count > 0,
        "imported_count": success_count,
        "total_requested": len(targets),
        "results": results
    })


@app.route("/api/recompile", methods=["POST"])
def api_recompile():
    """Optionally run the game engine's single-file HTML & bundle compiler."""
    cfg = load_config()
    game_path = cfg.get("game_root_path", "")
    compiler_script = os.path.join(game_path, "Engines", "Experimental", "Compiler", "Compile.py")

    if not os.path.isfile(compiler_script):
        return jsonify({"success": False, "error": "Compiler script not found in game engine."}), 404

    try:
        # Run Compile.py with input 1 (compile) then 0 (exit)
        proc = subprocess.run(
            [sys.executable, compiler_script],
            input="1\n0\n",
            capture_output=True,
            text=True,
            timeout=30,
            cwd=os.path.dirname(compiler_script)
        )
        return jsonify({
            "success": proc.returncode == 0,
            "stdout": proc.stdout[-1500:] if proc.stdout else "",
            "stderr": proc.stderr[-500:] if proc.stderr else ""
        })
    except Exception as err:
        logger.error("Compiler execution failed: %s", err)
        return jsonify({"success": False, "error": str(err)}), 500


@app.route("/api/view/game/<path:asset_rel_path>")
def view_game_asset(asset_rel_path):
    """Serve an asset image directly from the game's public directory."""
    cfg = load_config()
    game_path = cfg.get("game_root_path", "")
    full_target = os.path.join(game_path, asset_rel_path)
    if not os.path.isfile(full_target):
        abort(404)
    directory = os.path.dirname(full_target)
    filename = os.path.basename(full_target)
    return send_from_directory(directory, filename)


@app.route("/api/view/source/<path:asset_rel_path>")
def view_source_asset(asset_rel_path):
    """Serve an asset image directly from the source export directory."""
    cfg = load_config()
    src_path = cfg.get("asset_source_path", "")
    
    # Try raw_images first
    cand1 = os.path.join(src_path, "raw_images", asset_rel_path)
    cand2 = os.path.join(src_path, asset_rel_path)
    target = cand1 if os.path.isfile(cand1) else cand2

    if not os.path.isfile(target):
        abort(404)
    directory = os.path.dirname(target)
    filename = os.path.basename(target)
    return send_from_directory(directory, filename)


def parse_arguments():
    """Parse CLI arguments."""
    parser = argparse.ArgumentParser(description="Asset Manager Flask Server")
    parser.add_argument("--host", default=None, help="Server host (default 127.0.0.1)")
    parser.add_argument("--port", type=int, default=None, help="Server port (default 5055)")
    parser.add_argument("--no-browser", action="store_true", help="Do not open browser on startup")
    parser.add_argument("--debug", action="store_true", help="Run with debug mode")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_arguments()
    cfg = load_config()
    
    host = args.host or cfg.get("server_host", "127.0.0.1")
    port = args.port or cfg.get("server_port", 5055)

    # Invariant: loopback default
    if host == "0.0.0.0":
        logger.warning("Binding to 0.0.0.0 is restricted by policy. Forcing 127.0.0.1.")
        host = "127.0.0.1"

    logger.info("Starting Asset Manager Studio on http://%s:%s", host, port)
    app.run(host=host, port=port, debug=args.debug)
