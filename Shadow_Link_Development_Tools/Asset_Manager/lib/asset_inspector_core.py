#!/usr/bin/env python3
# ==============================================================================
# Asset Inspector Core Engine | BEJSON 105 Dynamic Asset Auditing & Sync
# Version 1.1.0 | Date Created: 2026-11-22 | Updated: 2026-11-24
# Author: Elton Boehnen · boehnenelton2024@gmail.com · github.com/boehnenelton
# License: PolyForm Noncommercial License 1.0.0 (PolyForm-Noncommercial-1.0.0)
# RELATIONAL_ID: LIB_ASSET_INSPECTOR_CORE_105_V110
# ==============================================================================

import os
import sys
import json
import shutil
import hashlib
import logging
import datetime
import uuid
import re
from typing import Dict, List, Any, Optional, Tuple

MODULE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(MODULE_DIR, ".."))
DEFAULT_CONFIG_PATH = os.path.join(PROJECT_ROOT, "config", "config.json")

# Sibling families in lib/
LIB_DIR = os.path.join(PROJECT_ROOT, "lib")
for _fam in ("Core", "Standards", "Taxonomies", "Graphics", "Gaming_Editors"):
    _p = os.path.normpath(os.path.join(LIB_DIR, _fam))
    if os.path.isdir(_p) and _p not in sys.path:
        sys.path.insert(0, _p)

try:
    from lib_bejson_Gaming_Editors_core import (
        gaming_editors_core_file_to_data_uri,
        gaming_editors_core_export_asset_dual,
        gaming_editors_core_upsert_sprite_record,
    )
    from lib_bejson_Gaming_Editors_validator import (
        gaming_editors_validator_normalize_105a_doc,
        validate_gaming_editors_barrier,
    )
    HAS_GAMING_EDITORS = True
except Exception:
    HAS_GAMING_EDITORS = False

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


def resolve_game_root_path(game_root_path: Optional[str]) -> str:
    """
    Resolve game root path with dynamic sibling discovery:
    If the configured directory does not exist, searches parent for Shadow_Link-PKG*
    and selects the highest versioned package folder.
    """
    if game_root_path and os.path.isdir(game_root_path):
        return os.path.abspath(game_root_path)

    if game_root_path:
        parent = os.path.dirname(os.path.abspath(game_root_path))
        if os.path.isdir(parent):
            siblings = [
                os.path.join(parent, d) for d in os.listdir(parent)
                if d.startswith("Shadow_Link-PKG") and os.path.isdir(os.path.join(parent, d))
            ]
            if siblings:
                def extract_pkg(p: str) -> int:
                    m = re.search(r"PKG(\d+)", os.path.basename(p))
                    return int(m.group(1)) if m else 0
                siblings.sort(key=extract_pkg, reverse=True)
                logger.info("Resolved drifted game root '%s' to '%s'", game_root_path, siblings[0])
                return siblings[0]
    return game_root_path or ""


def _find_sidecar_file(base64_dir: Optional[str], file_name: str, base_name: str, category: str, suffix: str) -> Optional[str]:
    """Finds a sidecar file (.b64.txt, .meta.json, etc.) across flat and category subdirectories."""
    if not base64_dir or not os.path.isdir(base64_dir):
        return None
    candidates = [
        os.path.join(base64_dir, category, f"{file_name}{suffix}"),
        os.path.join(base64_dir, f"{file_name}{suffix}"),
        os.path.join(base64_dir, category, f"{base_name}{suffix}"),
        os.path.join(base64_dir, f"{base_name}{suffix}"),
    ]
    for c in candidates:
        if os.path.isfile(c):
            return c
    for root_dir, _, files in os.walk(base64_dir):
        for candidate_name in (f"{file_name}{suffix}", f"{base_name}{suffix}"):
            if candidate_name in files:
                return os.path.join(root_dir, candidate_name)
    return None



def _resolve_rel_cfg_path(raw_path: str, base_dir: str) -> str:
    if not raw_path:
        return raw_path
    if os.path.isabs(raw_path):
        return raw_path
    return os.path.normpath(os.path.join(base_dir, raw_path))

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
        data = json.load(file_handle)
    _tool_base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if isinstance(data, dict):
        for _pk in ("game_root_path", "asset_source_path"):
            if isinstance(data.get(_pk), str) and data[_pk]:
                data[_pk] = _resolve_rel_cfg_path(data[_pk], _tool_base)
    # Check if game_root_path drifted and resolve it
    if "game_root_path" in data:
        data["game_root_path"] = resolve_game_root_path(data["game_root_path"])
    return data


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
    game_root = resolve_game_root_path(game_root_path)
    result: Dict[str, Any] = {
        "valid": False,
        "game_root_path": game_root,
        "assets": [],
        "manifest_sprites": {},
        "manifest_audio": {},
        "error": None
    }

    if not game_root or not os.path.isdir(game_root):
        result["error"] = f"Directory not found: {game_root}"
        return result

    result["valid"] = True
    manifest_sprites = {}

    # 1. Read sprites manifest (raw first, then fallback to public)
    raw_sprite_manifest_path = os.path.join(game_root, "game_data", "raw", "sprites", "sprites_manifest.105a.bejson")
    if not os.path.isfile(raw_sprite_manifest_path):
        raw_sprite_manifest_path = os.path.join(game_root, "public", "data", "sprites", "sprites_manifest.105a.bejson")

    if os.path.isfile(raw_sprite_manifest_path):
        try:
            with open(raw_sprite_manifest_path, "r", encoding="utf-8") as file_handle:
                manifest_doc = json.load(file_handle)
                fields = manifest_doc.get("Fields", [])
                has_implicit_uuid = len(fields) > 0 and fields[0].get("name") not in ("record_uuid", "spr_uuid")
                
                if has_implicit_uuid:
                    field_map = {f["name"]: idx + 1 for idx, f in enumerate(fields)}
                    uuid_idx = 0
                else:
                    field_map = {f["name"]: idx for idx, f in enumerate(fields)}
                    uuid_idx = field_map.get("spr_uuid")

                slug_idx = field_map.get("spr_slug_code")
                data_uri_idx = field_map.get("spr_image_source_data_uri")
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
    public_assets_dir = os.path.join(game_root, "public", "assets")
    scanned_items = []

    if os.path.isdir(public_assets_dir):
        for root_dir, _, file_names in os.walk(public_assets_dir):
            for file_name in file_names:
                if file_name.startswith(".") or file_name.endswith(".nomedia"):
                    continue
                full_path = os.path.join(root_dir, file_name)
                rel_path = os.path.relpath(full_path, game_root)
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

                base_name = os.path.splitext(file_name)[0]
                has_b64 = base_name in manifest_sprites and manifest_sprites[base_name]["has_base64_data_uri"]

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
                    "has_base64_data_uri": has_b64,
                    "manifest_record": manifest_sprites.get(base_name)
                })

    result["assets"] = scanned_items
    return result


def scan_source_assets(asset_source_path: str) -> Dict[str, Any]:
    """
    Scan the export dropzone / source assets folder for raw images, base64 files, and manifests.
    Recursively discovers base64 data files (.b64.txt, .meta.json).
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

    search_dirs = [raw_images_dir] if os.path.isdir(raw_images_dir) else [asset_source_path]

    for cand_manifest in (
        os.path.join(asset_source_path, "sprites_base64_manifest.105a.bejson"),
        os.path.join(base64_dir, "manifests", "sprites_base64_manifest.105a.bejson") if os.path.isdir(base64_dir) else "",
        os.path.join(asset_source_path, "data", "sprites", "sprites_manifest.105a.bejson"),
    ):
        if cand_manifest and os.path.isfile(cand_manifest):
            result["manifest_path"] = cand_manifest
            break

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

                # Determine category
                category = "sprites"
                if any(k in file_name.lower() or k in root_dir.lower() for k in ["vfx", "effect", "slash", "spark", "explosion", "magic", "fire", "ice", "thunder"]):
                    category = "vfx"
                elif any(k in file_name.lower() or k in root_dir.lower() for k in ["tile", "ground", "wall", "floor"]):
                    category = "tiles"
                elif any(k in file_name.lower() or k in root_dir.lower() for k in ["audio", "sound", "sfx", "bgm", "music"]):
                    category = "audio"

                # Check for corresponding base64 data
                b64_file = _find_sidecar_file(base64_dir, file_name, base_name, category, ".b64.txt")
                meta_file = _find_sidecar_file(base64_dir, file_name, base_name, category, ".meta.json")

                has_b64 = bool(b64_file and os.path.isfile(b64_file))
                metadata: Dict[str, Any] = {}
                if meta_file and os.path.isfile(meta_file):
                    try:
                        with open(meta_file, "r", encoding="utf-8") as f_meta:
                            metadata = json.load(f_meta)
                    except Exception:
                        pass

                if metadata.get("category"):
                    category = str(metadata["category"]).lower()

                b64_preview = ""
                b64_size = 0
                if has_b64 and b64_file:
                    b64_size = os.path.getsize(b64_file)
                    try:
                        with open(b64_file, "r", encoding="utf-8") as f_b64:
                            b64_preview = f_b64.read(120)
                    except Exception:
                        pass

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
    """Compare assets between source and game directories to identify diffs."""
    game_dict = {item["file_name"]: item for item in game_assets}
    diff_report = []

    for src in source_assets:
        file_name = src["file_name"]
        item_diff = {
            "file_name": file_name,
            "category": src.get("category", "sprites"),
            "source": src,
            "game": None,
            "status": "UNKNOWN",
            "reason": ""
        }

        if file_name not in game_dict:
            item_diff["status"] = "NEW"
            item_diff["reason"] = "Present in source export but missing from game project"
        else:
            game_item = game_dict[file_name]
            item_diff["game"] = game_item

            if src["sha256"] == game_item["sha256"]:
                if game_item.get("has_base64_data_uri"):
                    item_diff["status"] = "IDENTICAL"
                    item_diff["reason"] = "Files match exactly and base64 data URI is deployed"
                else:
                    item_diff["status"] = "MISSING_BASE64_IN_GAME"
                    item_diff["reason"] = "Raw image identical but game manifest lacks Base64 Data URI"
            else:
                if src["modified_timestamp"] > game_item["modified_timestamp"]:
                    item_diff["status"] = "NEWER_IN_SOURCE"
                    item_diff["reason"] = "Source asset has newer timestamp and altered SHA-256"
                else:
                    item_diff["status"] = "MODIFIED_CONFLICT"
                    item_diff["reason"] = "SHA-256 mismatch; game version timestamp is equal or newer"

        diff_report.append(item_diff)

    return diff_report


def inject_sprite_manifest_record(manifest_path: str, record_dict: Dict[str, Any], backup: bool = True) -> bool:
    """
    Safely insert or update a sprite record in sprites_manifest.105a.bejson.
    Supports both Format 105a implicit col-0 record_uuid and legacy explicit schemas.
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
    has_implicit_uuid = len(fields) > 0 and fields[0].get("name") not in ("record_uuid", "spr_uuid")

    slug = record_dict.get("spr_slug_code")
    if not slug:
        logger.error("spr_slug_code field missing from record_dict")
        return False

    values = doc.get("Values", [])
    now_iso = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    if has_implicit_uuid:
        field_map = {f["name"]: idx + 1 for idx, f in enumerate(fields)}
        slug_idx = field_map.get("spr_slug_code")
        if slug_idx is None:
            return False
        existing_row_idx = next((i for i, r in enumerate(values) if slug_idx < len(r) and r[slug_idx] == slug), None)
        target_row = [None] * (len(fields) + 1)
        target_row[0] = values[existing_row_idx][0] if existing_row_idx is not None else str(uuid.uuid4())
        for fname, col_idx in field_map.items():
            if fname == "spr_created_utc_timestamp":
                target_row[col_idx] = record_dict.get(fname, now_iso)
            elif fname in record_dict:
                target_row[col_idx] = record_dict[fname]
            elif fname == "spr_record_type":
                target_row[col_idx] = "SpriteAssetManifest"
            elif fname == "spr_animation_sheet_type":
                target_row[col_idx] = "DIRECTIONAL_4WAY"
            elif fname in ("spr_frame_width_px", "spr_frame_height_px"):
                target_row[col_idx] = 16
            elif fname == "spr_total_frames_count":
                target_row[col_idx] = 1
            elif fname in ("spr_walk_frame_duration_ms_metric", "spr_attack_frame_duration_ms_metric"):
                target_row[col_idx] = 100
            elif fname == "spr_palette_tint_hex":
                target_row[col_idx] = "#000000"
            else:
                target_row[col_idx] = ""
        if existing_row_idx is not None:
            values[existing_row_idx] = target_row
            logger.info("Updated existing sprite manifest entry for %s", slug)
        else:
            values.append(target_row)
            logger.info("Appended new sprite manifest entry for %s", slug)
    else:
        field_map = {f["name"]: idx for idx, f in enumerate(fields)}
        slug_idx = field_map.get("spr_slug_code")
        if slug_idx is None:
            logger.error("spr_slug_code field missing from manifest schema")
            return False

        existing_row_idx = next((idx for idx, row in enumerate(values) if slug_idx < len(row) and row[slug_idx] == slug), None)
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
                target_row[col_idx] = now_iso
            elif field_name in record_dict:
                target_row[col_idx] = record_dict[field_name]
            else:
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
    Auto-discovers sidecar Base64 files and generates Data URI if missing.
    """
    game_root = resolve_game_root_path(game_root_path)
    result = {
        "success": False,
        "asset_name": asset_name,
        "copied_file": None,
        "manifest_updated": False,
        "error": None
    }

    if not os.path.isdir(game_root):
        result["error"] = f"Invalid game root: {game_root}"
        return result

    raw_images_dir = os.path.join(source_path, "raw_images")
    base64_dir = os.path.join(source_path, "base64_data")

    search_dirs = [raw_images_dir, source_path]
    source_file_path = None
    for s_dir in search_dirs:
        candidate = os.path.join(s_dir, asset_name)
        if os.path.isfile(candidate):
            source_file_path = candidate
            break
        # Also check category subdirectory
        cand_cat = os.path.join(s_dir, category, asset_name)
        if os.path.isfile(cand_cat):
            source_file_path = cand_cat
            break

    if not source_file_path:
        for root_d, _, files in os.walk(source_path):
            if asset_name in files:
                source_file_path = os.path.join(root_d, asset_name)
                break

    if not source_file_path:
        result["error"] = f"Source file {asset_name} not found in {source_path}"
        return result

    dest_dir = os.path.join(game_root, "public", "assets", category)
    os.makedirs(dest_dir, exist_ok=True)
    dest_file_path = os.path.join(dest_dir, asset_name)

    try:
        shutil.copy2(source_file_path, dest_file_path)
        result["copied_file"] = dest_file_path
        logger.info("Copied %s -> %s", source_file_path, dest_file_path)
    except Exception as err:
        result["error"] = f"Failed copying file: {err}"
        return result

    if inject_base64:
        base_name = os.path.splitext(asset_name)[0]
        b64_file = _find_sidecar_file(base64_dir, asset_name, base_name, category, ".b64.txt")
        meta_file = _find_sidecar_file(base64_dir, asset_name, base_name, category, ".meta.json")

        data_uri = ""
        metadata: Dict[str, Any] = {}

        if b64_file and os.path.isfile(b64_file):
            with open(b64_file, "r", encoding="utf-8") as f:
                data_uri = f.read().strip()

        if meta_file and os.path.isfile(meta_file):
            with open(meta_file, "r", encoding="utf-8") as f:
                metadata = json.load(f)

        if not data_uri and os.path.isfile(source_file_path):
            try:
                if HAS_GAMING_EDITORS:
                    data_uri, _, _, _ = gaming_editors_core_file_to_data_uri(source_file_path)
                else:
                    with open(source_file_path, "rb") as f_src:
                        raw_b = f_src.read()
                    ext = os.path.splitext(source_file_path)[1].lower()
                    mime = "image/png" if ext == ".png" else "image/svg+xml" if ext == ".svg" else "application/octet-stream"
                    data_uri = f"data:{mime};base64,{base64.b64encode(raw_b).decode('ascii')}"
            except Exception as exc:
                logger.warning("Could not auto-generate data_uri: %s", exc)

        if data_uri:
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

            raw_manifest = os.path.join(game_root, "game_data", "raw", "sprites", "sprites_manifest.105a.bejson")
            pub_manifest = os.path.join(game_root, "public", "data", "sprites", "sprites_manifest.105a.bejson")

            raw_ok = inject_sprite_manifest_record(raw_manifest, record) if os.path.isfile(raw_manifest) else False
            pub_ok = inject_sprite_manifest_record(pub_manifest, record) if os.path.isfile(pub_manifest) else False

            result["manifest_updated"] = raw_ok or pub_ok

    result["success"] = True
    return result
