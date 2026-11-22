#!/usr/bin/env python3
# ==============================================================================
# Asset Inspector Core Engine | BEJSON 105 Dynamic Asset Auditing & Sync
# Version 1.0.0 | Date Created: 2026-11-22
# Author: Elton Boehnen · boehnenelton2024@gmail.com · github.com/boehnenelton
# License: PolyForm Noncommercial License 1.0.0 (PolyForm-Noncommercial-1.0.0)
# RELATIONAL_ID: LIB_ASSET_INSPECTOR_CORE_105_V100
# ==============================================================================

import os
import sys
import json
import shutil
import hashlib
import logging
import datetime
import uuid
from typing import Dict, List, Any, Optional, Tuple

MODULE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(MODULE_DIR, ".."))
DEFAULT_CONFIG_PATH = os.path.join(PROJECT_ROOT, "config", "config.json")

logger = logging.getLogger("AssetInspectorCore")
if not logger.handlers:
    handler = logging.StreamHandler(sys.stderr)
    formatter = logging.Formatter("[%(asctime)s] [%(levelname)s] [AssetInspectorCore] %(message)s")
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)


def compute_file_sha256(file_path: str) -> str:
    """Calculate the hex SHA-256 hash of a file."""
    if not os.path.isfile(file_path):
        return ""
    hasher = hashlib.sha256()
    with open(file_path, "rb") as file_handle:
        while chunk := file_handle.read(65536):
            hasher.update(chunk)
    return hasher.hexdigest()


def load_config(config_path: Optional[str] = None) -> Dict[str, Any]:
    """Load the JSON configuration file."""
    target_path = config_path or DEFAULT_CONFIG_PATH
    if not os.path.isfile(target_path):
        logger.warning("Config not found at %s. Returning defaults.", target_path)
        return {
            "game_root_path": "",
            "asset_source_path": "",
            "server_host": "127.0.0.1",
            "server_port": 5055,
            "auto_backup_manifests": True,
            "asset_categories": ["sprites", "vfx", "tiles", "audio"]
        }
    with open(target_path, "r", encoding="utf-8") as file_handle:
        return json.load(file_handle)


def save_config(config_data: Dict[str, Any], config_path: Optional[str] = None) -> bool:
    """Save updated configuration to disk."""
    target_path = config_path or DEFAULT_CONFIG_PATH
    os.makedirs(os.path.dirname(target_path), exist_ok=True)
    with open(target_path, "w", encoding="utf-8") as file_handle:
        json.dump(config_data, file_handle, indent=2)
    logger.info("Saved configuration to %s", target_path)
    return True


def scan_game_assets(game_root_path: str) -> Dict[str, Any]:
    """
    Scan the game engine project for installed physical assets and manifest entries.
    Scans public/assets/* and reads sprites_manifest.105a.bejson and audio_manifest.105a.bejson.
    """
    result: Dict[str, Any] = {
        "valid": False,
        "game_root_path": game_root_path,
        "assets": [],
        "manifest_sprites": {},
        "manifest_audio": {},
        "error": None
    }

    if not game_root_path or not os.path.isdir(game_root_path):
        result["error"] = f"Directory not found: {game_root_path}"
        return result

    result["valid"] = True
    manifest_sprites = {}
    
    # 1. Read sprites manifest (raw first, then fallback to public)
    raw_sprite_manifest_path = os.path.join(game_root_path, "game_data", "raw", "sprites", "sprites_manifest.105a.bejson")
    if not os.path.isfile(raw_sprite_manifest_path):
        raw_sprite_manifest_path = os.path.join(game_root_path, "public", "data", "sprites", "sprites_manifest.105a.bejson")

    if os.path.isfile(raw_sprite_manifest_path):
        try:
            with open(raw_sprite_manifest_path, "r", encoding="utf-8") as file_handle:
                manifest_doc = json.load(file_handle)
                field_map = {field_obj["name"]: idx for idx, field_obj in enumerate(manifest_doc.get("Fields", []))}
                slug_idx = field_map.get("spr_slug_code")
                data_uri_idx = field_map.get("spr_image_source_data_uri")
                uuid_idx = field_map.get("spr_uuid")
                type_idx = field_map.get("spr_animation_sheet_type")
                frames_idx = field_map.get("spr_total_frames_count")

                for val_row in manifest_doc.get("Values", []):
                    slug = val_row[slug_idx] if slug_idx is not None and slug_idx < len(val_row) else ""
                    if slug:
                        data_uri = val_row[data_uri_idx] if data_uri_idx is not None and data_uri_idx < len(val_row) else ""
                        has_b64 = bool(data_uri and data_uri.startswith("data:"))
                        manifest_sprites[slug] = {
                            "spr_uuid": val_row[uuid_idx] if uuid_idx is not None and uuid_idx < len(val_row) else "",
                            "spr_slug_code": slug,
                            "spr_animation_sheet_type": val_row[type_idx] if type_idx is not None and type_idx < len(val_row) else "",
                            "spr_total_frames_count": val_row[frames_idx] if frames_idx is not None and frames_idx < len(val_row) else 1,
                            "has_base64_data_uri": has_b64,
                            "data_uri_length": len(data_uri) if data_uri else 0,
                            "data_uri_preview": data_uri[:100] + "..." if data_uri and len(data_uri) > 100 else data_uri
                        }
        except Exception as err:
            logger.error("Failed to parse sprite manifest at %s: %s", raw_sprite_manifest_path, err)

    result["manifest_sprites"] = manifest_sprites

    # 2. Scan physical directories in public/assets/
    public_assets_dir = os.path.join(game_root_path, "public", "assets")
    scanned_items = []

    if os.path.isdir(public_assets_dir):
        for root_dir, _, file_names in os.walk(public_assets_dir):
            for file_name in file_names:
                if file_name.startswith(".") or file_name.endswith(".nomedia"):
                    continue
                full_path = os.path.join(root_dir, file_name)
                rel_path = os.path.relpath(full_path, game_root_path)
                file_ext = os.path.splitext(file_name)[1].lower()
                stat_info = os.stat(full_path)
                
                # Determine category
                category = "other"
                if "/sprites" in rel_path or "sprites" in root_dir:
                    category = "sprites"
                elif "/vfx" in rel_path or "vfx" in root_dir:
                    category = "vfx"
                elif "/tiles" in rel_path or "tiles" in root_dir:
                    category = "tiles"
                elif "/audio" in rel_path or "audio" in root_dir:
                    category = "audio"

                # Check manifest matching
                base_name = os.path.splitext(file_name)[0]
                matched_manifest = manifest_sprites.get(file_name) or manifest_sprites.get(base_name)
                
                scanned_items.append({
                    "file_name": file_name,
                    "base_name": base_name,
                    "extension": file_ext,
                    "category": category,
                    "relative_path": rel_path,
                    "full_path": full_path,
                    "size_bytes": stat_info.st_size,
                    "modified_timestamp": stat_info.st_mtime,
                    "modified_iso": datetime.datetime.fromtimestamp(stat_info.st_mtime).isoformat(),
                    "sha256": compute_file_sha256(full_path),
                    "is_in_manifest": matched_manifest is not None,
                    "has_base64_data_uri": matched_manifest.get("has_base64_data_uri", False) if matched_manifest else False,
                    "manifest_info": matched_manifest
                })

    result["assets"] = scanned_items
    return result


def scan_source_assets(asset_source_path: str) -> Dict[str, Any]:
    """
    Scan the export dropzone / source assets folder for raw images, base64 files, and manifests.
    """
    result: Dict[str, Any] = {
        "valid": False,
        "asset_source_path": asset_source_path,
        "assets": [],
        "manifest_path": None,
        "error": None
    }

    if not asset_source_path or not os.path.isdir(asset_source_path):
        result["error"] = f"Directory not found: {asset_source_path}"
        return result

    result["valid"] = True
    raw_images_dir = os.path.join(asset_source_path, "raw_images")
    base64_dir = os.path.join(asset_source_path, "base64_data")

    # Fallback to scanning source path root if raw_images does not exist
    search_dirs = [raw_images_dir] if os.path.isdir(raw_images_dir) else [asset_source_path]

    manifest_file = os.path.join(asset_source_path, "sprites_base64_manifest.105a.bejson")
    if os.path.isfile(manifest_file):
        result["manifest_path"] = manifest_file

    discovered_assets = []
    seen_bases = set()

    for search_dir in search_dirs:
        if not os.path.isdir(search_dir):
            continue
        for root_dir, _, file_names in os.walk(search_dir):
            for file_name in file_names:
                ext = os.path.splitext(file_name)[1].lower()
                if ext not in [".png", ".svg", ".gif", ".jpg", ".jpeg", ".webp"]:
                    continue
                
                full_path = os.path.join(root_dir, file_name)
                base_name = os.path.splitext(file_name)[0]
                if base_name in seen_bases:
                    continue
                seen_bases.add(base_name)

                stat_info = os.stat(full_path)
                
                # Check for corresponding base64 data
                b64_file = os.path.join(base64_dir, f"{base_name}.b64.txt") if os.path.isdir(base64_dir) else None
                meta_file = os.path.join(base64_dir, f"{base_name}.meta.json") if os.path.isdir(base64_dir) else None
                
                has_b64 = bool(b64_file and os.path.isfile(b64_file))
                metadata: Dict[str, Any] = {}
                if meta_file and os.path.isfile(meta_file):
                    try:
                        with open(meta_file, "r", encoding="utf-8") as f_meta:
                            metadata = json.load(f_meta)
                    except Exception:
                        pass

                b64_preview = ""
                b64_size = 0
                if has_b64:
                    b64_size = os.path.getsize(b64_file)
                    try:
                        with open(b64_file, "r", encoding="utf-8") as f_b64:
                            b64_preview = f_b64.read(120)
                    except Exception:
                        pass

                # Determine category
                category = "sprites"
                if metadata.get("category"):
                    category = str(metadata["category"]).lower()
                elif any(k in file_name.lower() or k in root_dir.lower() for k in ["vfx", "effect", "slash", "spark", "explosion", "magic", "fire", "ice", "thunder"]):
                    category = "vfx"
                elif any(k in file_name.lower() or k in root_dir.lower() for k in ["tile", "ground", "wall", "floor"]):
                    category = "tiles"
                elif any(k in file_name.lower() or k in root_dir.lower() for k in ["audio", "sound", "sfx", "bgm", "music"]):
                    category = "audio"

                discovered_assets.append({
                    "file_name": file_name,
                    "base_name": base_name,
                    "extension": ext,
                    "category": category,
                    "full_path": full_path,
                    "size_bytes": stat_info.st_size,
                    "modified_timestamp": stat_info.st_mtime,
                    "modified_iso": datetime.datetime.fromtimestamp(stat_info.st_mtime).isoformat(),
                    "sha256": compute_file_sha256(full_path),
                    "has_base64_file": has_b64,
                    "base64_file_path": b64_file if has_b64 else None,
                    "base64_preview": b64_preview,
                    "base64_size_bytes": b64_size,
                    "metadata": metadata
                })

    result["assets"] = discovered_assets
    return result


def compare_assets(source_assets: List[Dict[str, Any]], game_assets: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Compare assets in Source versus Game engine to determine differences.
    Statuses:
      - NEW: Present in source, missing from game.
      - NEWER_IN_SOURCE: Present in both, but source has newer timestamp or different hash.
      - IDENTICAL: Present in both with matching hash.
      - OLDER_IN_SOURCE: Present in both, but game file is newer.
    """
    game_lookup_by_file = {item["file_name"]: item for item in game_assets}
    game_lookup_by_base = {item["base_name"]: item for item in game_assets}

    comparison_results = []

    for src_item in source_assets:
        file_name = src_item["file_name"]
        base_name = src_item["base_name"]
        
        # Match against game
        game_match = game_lookup_by_file.get(file_name) or game_lookup_by_base.get(base_name)

        if not game_match:
            status = "NEW"
            status_label = "Not in Game"
            diff_detail = "Asset exists in export folder but has not been installed into game engine."
        else:
            src_hash = src_item["sha256"]
            game_hash = game_match["sha256"]
            
            if src_hash == game_hash:
                status = "IDENTICAL"
                status_label = "Installed (Identical)"
                diff_detail = "File content matches exact SHA-256 hash in game."
            elif src_item["modified_timestamp"] > game_match["modified_timestamp"]:
                status = "NEWER_IN_SOURCE"
                status_label = "Update Available"
                diff_detail = f"Source is newer (Source: {src_item['modified_iso'][:19]} vs Game: {game_match['modified_iso'][:19]})."
            else:
                status = "DIFFERENT"
                status_label = "Different Content"
                diff_detail = f"Hashes differ (Source: {src_hash[:8]} vs Game: {game_hash[:8]})."

        category = "sprites"
        if game_match and game_match.get("category"):
            category = game_match["category"]
        elif src_item.get("category"):
            category = src_item["category"]

        comparison_results.append({
            "file_name": file_name,
            "base_name": base_name,
            "extension": src_item["extension"],
            "category": category,
            "source_info": src_item,
            "game_info": game_match,
            "status": status,
            "status_label": status_label,
            "diff_detail": diff_detail,
            "has_base64": src_item.get("has_base64_file", False),
            "game_has_base64": game_match.get("has_base64_data_uri", False) if game_match else False
        })

    return comparison_results


def inject_sprite_manifest_record(manifest_path: str, record_dict: Dict[str, Any], backup: bool = True) -> bool:
    """
    Safely insert or update a sprite record in sprites_manifest.105a.bejson.
    Enforces O(1) field-map cache and validates schema.
    """
    if not os.path.isfile(manifest_path):
        logger.error("Manifest not found: %s", manifest_path)
        return False

    if backup:
        backup_path = f"{manifest_path}.{datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%d%H%M%S')}.bak"
        shutil.copy2(manifest_path, backup_path)
        logger.info("Created manifest backup at %s", backup_path)

    with open(manifest_path, "r", encoding="utf-8") as f:
        doc = json.load(f)

    fields = doc.get("Fields", [])
    field_map = {f["name"]: idx for idx, f in enumerate(fields)}
    values = doc.get("Values", [])

    slug = record_dict.get("spr_slug_code")
    slug_idx = field_map.get("spr_slug_code")
    if slug_idx is None:
        logger.error("spr_slug_code field missing from manifest schema")
        return False

    # Check if record already exists
    existing_row_idx = None
    for idx, row in enumerate(values):
        if idx < len(values) and slug_idx < len(row) and row[slug_idx] == slug:
            existing_row_idx = idx
            break

    # Build row matching fields length
    target_row = [None] * len(fields)
    for field_name, col_idx in field_map.items():
        if field_name == "spr_uuid":
            if existing_row_idx is not None and col_idx < len(values[existing_row_idx]):
                target_row[col_idx] = values[existing_row_idx][col_idx]
            else:
                target_row[col_idx] = str(uuid.uuid4())
        elif field_name == "spr_record_type":
            target_row[col_idx] = "SpriteAssetManifest"
        elif field_name == "spr_created_utc_timestamp":
            target_row[col_idx] = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        elif field_name in record_dict:
            target_row[col_idx] = record_dict[field_name]
        else:
            # Defaults
            if field_name == "spr_animation_sheet_type":
                target_row[col_idx] = "DIRECTIONAL_4WAY"
            elif field_name in ["spr_frame_width_px", "spr_frame_height_px"]:
                target_row[col_idx] = 16
            elif field_name in ["spr_total_frames_count"]:
                target_row[col_idx] = 1
            elif field_name in ["spr_walk_frame_duration_ms_metric", "spr_attack_frame_duration_ms_metric"]:
                target_row[col_idx] = 100
            elif field_name == "spr_palette_tint_hex":
                target_row[col_idx] = "#000000"
            elif field_name == "spr_image_source_data_uri":
                target_row[col_idx] = record_dict.get("spr_image_source_data_uri", "")
            else:
                target_row[col_idx] = ""

    if existing_row_idx is not None:
        values[existing_row_idx] = target_row
        logger.info("Updated existing sprite manifest entry for %s", slug)
    else:
        values.append(target_row)
        logger.info("Appended new sprite manifest entry for %s", slug)

    doc["Values"] = values
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(doc, f, indent=2)

    return True


def import_asset_to_game(asset_name: str, source_path: str, game_root_path: str, category: str = "sprites", inject_base64: bool = True) -> Dict[str, Any]:
    """
    Import a single asset from source into the game engine.
    Copies raw file to public/assets/<category>/ and injects Base64 URI into manifest.
    """
    result = {
        "success": False,
        "asset_name": asset_name,
        "copied_file": None,
        "manifest_updated": False,
        "error": None
    }

    if not os.path.isdir(game_root_path):
        result["error"] = f"Invalid game root: {game_root_path}"
        return result

    # Find raw image file in source
    raw_images_dir = os.path.join(source_path, "raw_images")
    base64_dir = os.path.join(source_path, "base64_data")

    search_dirs = [raw_images_dir, source_path]
    source_file_path = None
    for s_dir in search_dirs:
        candidate = os.path.join(s_dir, asset_name)
        if os.path.isfile(candidate):
            source_file_path = candidate
            break

    if not source_file_path:
        result["error"] = f"Source file {asset_name} not found in {source_path}"
        return result

    # Destination directory in game
    dest_dir = os.path.join(game_root_path, "public", "assets", category)
    os.makedirs(dest_dir, exist_ok=True)
    dest_file_path = os.path.join(dest_dir, asset_name)

    try:
        shutil.copy2(source_file_path, dest_file_path)
        result["copied_file"] = dest_file_path
        logger.info("Copied %s -> %s", source_file_path, dest_file_path)
    except Exception as err:
        result["error"] = f"Failed copying file: {err}"
        return result

    # Inject Base64 data if requested and available
    if inject_base64:
        base_name = os.path.splitext(asset_name)[0]
        b64_file = os.path.join(base64_dir, f"{base_name}.b64.txt")
        meta_file = os.path.join(base64_dir, f"{base_name}.meta.json")

        data_uri = ""
        metadata: Dict[str, Any] = {}

        if os.path.isfile(b64_file):
            with open(b64_file, "r", encoding="utf-8") as f:
                data_uri = f.read().strip()
        
        if os.path.isfile(meta_file):
            with open(meta_file, "r", encoding="utf-8") as f:
                metadata = json.load(f)

        if data_uri:
            # Record dictionary for manifest
            slug_code = f"spr_{base_name}" if not base_name.startswith("spr_") else base_name
            record = {
                "spr_slug_code": slug_code,
                "spr_animation_sheet_type": metadata.get("sheet_type", "DIRECTIONAL_4WAY"),
                "spr_frame_width_px": metadata.get("frame_width", 16),
                "spr_frame_height_px": metadata.get("frame_height", 16),
                "spr_total_frames_count": metadata.get("total_frames", 1),
                "spr_walk_frame_duration_ms_metric": 100,
                "spr_attack_frame_duration_ms_metric": 100,
                "spr_palette_tint_hex": "#000000",
                "spr_image_source_data_uri": data_uri
            }

            # Update raw manifest and public manifest
            raw_manifest = os.path.join(game_root_path, "game_data", "raw", "sprites", "sprites_manifest.105a.bejson")
            pub_manifest = os.path.join(game_root_path, "public", "data", "sprites", "sprites_manifest.105a.bejson")

            raw_ok = inject_sprite_manifest_record(raw_manifest, record) if os.path.isfile(raw_manifest) else False
            pub_ok = inject_sprite_manifest_record(pub_manifest, record) if os.path.isfile(pub_manifest) else False

            result["manifest_updated"] = raw_ok or pub_ok

    result["success"] = True
    return result
