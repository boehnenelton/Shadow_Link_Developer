"""
Library:        lib_bejson_asset_base64_converter.py
Family:         Gaming_Editors / Asset_Tools
Description:    Converts raw image assets (PNG, SVG, GIF, JPEG) into Base64 Data URIs,
                exports raw image files and Base64 converted data files into distinct sections,
                and generates BEJSON 105a-compliant sprites manifests with embedded Data URIs
                for direct deployment into the Sword Slasher 2 game engine.
BEJSON:         BEJSON stands for BOEHNEN ELTON JSON. Authoritative definition;
                do not restate or reinterpret this acronym elsewhere.
                (Pronounced Bee-Jay-Son / Bay-nin Elton JSON)
MFDB:           MFDB stands for Multi File Database. Authoritative definition;
                do not restate or reinterpret this acronym elsewhere.
Version:        1.0.0
Date:           2026-11-22
Author:         Elton Boehnen · boehnenelton2024@gmail.com · boehnenelton2024.pages.dev · github.com/boehnenelton
License:        PolyForm-Noncommercial-1.0.0
RELATIONAL_ID:  f5e4d3c2-b1a0-49e8-87d6-c5b4a3f2e1d0
Release_Version: 300
"""

from __future__ import annotations

import base64
import json
import logging
import os
import shutil
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

logger = logging.getLogger("asset_base64_converter")

# MIME type mapping for supported game asset extensions
MIME_MAP = {
    ".png": "image/png",
    ".svg": "image/svg+xml",
    ".gif": "image/gif",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
}

SUPPORTED_EXTENSIONS = set(MIME_MAP.keys())


def get_mime_type(file_path_or_ext: Union[str, Path]) -> str:
    """Returns standard MIME type based on file extension."""
    if isinstance(file_path_or_ext, Path):
        ext = file_path_or_ext.suffix.lower()
    else:
        ext = os.path.splitext(str(file_path_or_ext))[1].lower()
    return MIME_MAP.get(ext, "application/octet-stream")


def encode_bytes_to_base64(raw_bytes: bytes) -> str:
    """Encodes raw binary data into standard base64 ASCII string."""
    return base64.b64encode(raw_bytes).decode("ascii")


def bytes_to_data_uri(raw_bytes: bytes, mime_type: str) -> str:
    """Encodes raw binary data into a standard Data URI."""
    b64_str = encode_bytes_to_base64(raw_bytes)
    return f"data:{mime_type};base64,{b64_str}"


def file_to_data_uri(file_path: Union[str, Path]) -> str:
    """Reads a file from disk and returns its complete Base64 Data URI."""
    path = Path(file_path).resolve()
    if not path.is_file():
        raise FileNotFoundError(f"Asset file not found: {path}")
    mime_type = get_mime_type(path)
    raw_bytes = path.read_bytes()
    return bytes_to_data_uri(raw_bytes, mime_type)


def file_to_raw_base64_string(file_path: Union[str, Path]) -> str:
    """Reads a file and returns only the Base64-encoded string without data URI prefix."""
    path = Path(file_path).resolve()
    if not path.is_file():
        raise FileNotFoundError(f"Asset file not found: {path}")
    return encode_bytes_to_base64(path.read_bytes())


def export_asset_dual(
    src_file_or_bytes: Union[str, Path, bytes],
    filename: str,
    raw_dir: Union[str, Path],
    b64_dir: Union[str, Path],
    slug: Optional[str] = None,
    metadata: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Exports an asset into two distinct sections:
    1. Raw image file in raw_dir / filename
    2. Base64 converted data file in b64_dir / filename.b64.txt (and companion JSON metadata)

    Returns a comprehensive asset dictionary containing paths, data URI, and metadata.
    """
    raw_path = Path(raw_dir).resolve()
    b64_path = Path(b64_dir).resolve()
    raw_path.mkdir(parents=True, exist_ok=True)
    b64_path.mkdir(parents=True, exist_ok=True)

    target_raw_file = raw_path / filename
    mime_type = get_mime_type(filename)
    stem, ext = os.path.splitext(filename)

    # 1. Determine raw bytes
    if isinstance(src_file_or_bytes, (str, Path)):
        src_path = Path(src_file_or_bytes).resolve()
        if src_path != target_raw_file:
            shutil.copy2(src_path, target_raw_file)
        raw_bytes = target_raw_file.read_bytes()
    else:
        raw_bytes = src_file_or_bytes
        target_raw_file.write_bytes(raw_bytes)

    # 2. Convert to Base64 Data URI
    b64_encoded = encode_bytes_to_base64(raw_bytes)
    data_uri = f"data:{mime_type};base64,{b64_encoded}"

    # 3. Write Base64 converted data file (.b64.txt)
    target_b64_file = b64_path / f"{filename}.b64.txt"
    target_b64_file.write_text(data_uri, encoding="utf-8")

    # Companion raw b64 payload (without data: prefix)
    target_raw_b64_file = b64_path / f"{filename}.b64"
    target_raw_b64_file.write_text(b64_encoded, encoding="utf-8")

    # 4. Write metadata JSON
    asset_slug = slug or stem
    meta_payload = {
        "slug": asset_slug,
        "filename": filename,
        "mime_type": mime_type,
        "raw_byte_size": len(raw_bytes),
        "base64_char_length": len(b64_encoded),
        "data_uri_char_length": len(data_uri),
        "raw_relative_path": str(target_raw_file.relative_to(raw_path)),
        "b64_data_file": str(target_b64_file.name),
        "created_utc": datetime.now(timezone.utc).isoformat(),
    }
    if metadata:
        meta_payload.update(metadata)

    target_meta_file = b64_path / f"{filename}.meta.json"
    with open(target_meta_file, "w", encoding="utf-8") as f:
        json.dump(meta_payload, f, indent=2)

    return {
        "slug": asset_slug,
        "filename": filename,
        "mime_type": mime_type,
        "raw_file": target_raw_file,
        "b64_file": target_b64_file,
        "meta_file": target_meta_file,
        "data_uri": data_uri,
        "raw_bytes_len": len(raw_bytes),
        "b64_len": len(b64_encoded),
        "meta": meta_payload,
    }


def separate_asset_directories(
    source_dir: Union[str, Path],
    raw_target_dir: Union[str, Path],
    b64_target_dir: Union[str, Path],
    subfolder: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """
    Scans source_dir for image files and exports them into separate raw and base64 directories.
    If subfolder is specified, places output into raw_target_dir/subfolder and b64_target_dir/subfolder.
    """
    src = Path(source_dir).resolve()
    raw_dst = Path(raw_target_dir).resolve() / (subfolder or "")
    b64_dst = Path(b64_target_dir).resolve() / (subfolder or "")

    results: List[Dict[str, Any]] = []
    if not src.is_dir():
        return results

    for root, _, files in os.walk(src):
        for fname in sorted(files):
            ext = os.path.splitext(fname)[1].lower()
            if ext in SUPPORTED_EXTENSIONS:
                file_path = Path(root) / fname
                rel_path = file_path.relative_to(src)
                target_raw_subdir = raw_dst / rel_path.parent
                target_b64_subdir = b64_dst / rel_path.parent

                info = export_asset_dual(
                    file_path,
                    fname,
                    target_raw_subdir,
                    target_b64_subdir,
                    slug=file_path.stem,
                )
                results.append(info)

    return results


def build_sprites_manifest_105a(
    asset_records: List[Dict[str, Any]],
    output_path: Union[str, Path],
    parent_hierarchy: str = "../manifest/105a.mfdb.bejson",
) -> Dict[str, Any]:
    """
    Builds a canonical BEJSON 105a sprites manifest table with Base64 Data URIs embedded
    in spr_image_source_data_uri, fully compatible with Shadow_Link_Awakening (Sword Slasher 2).
    """
    fields = [
        {"name": "spr_uuid", "type": "string", "required": True, "primary_key": True},
        {"name": "spr_record_type", "type": "string", "required": True, "enum": ["SpriteAssetManifest"]},
        {
            "name": "spr_animation_sheet_type",
            "type": "string",
            "required": True,
            "enum": ["DIRECTIONAL_4WAY", "STATIC_SINGLE", "SLASH_VFX_STRIP", "PROJECTILE_LOOP", "VFX_IMPACT_MATRIX"],
        },
        {"name": "spr_slug_code", "type": "string", "required": True},
        {"name": "spr_frame_width_px", "type": "integer", "required": True},
        {"name": "spr_frame_height_px", "type": "integer", "required": True},
        {"name": "spr_total_frames_count", "type": "integer", "required": True},
        {"name": "spr_walk_frame_duration_ms_metric", "type": "integer", "required": True},
        {"name": "spr_attack_frame_duration_ms_metric", "type": "integer", "required": True},
        {"name": "spr_palette_tint_hex", "type": "string", "required": True},
        {"name": "spr_image_source_data_uri", "type": "string", "required": False},
        {"name": "spr_created_utc_timestamp", "type": "string", "required": True},
    ]

    values = []
    now_ts = datetime.now(timezone.utc).isoformat()

    for item in asset_records:
        rec_uuid = item.get("spr_uuid", str(uuid.uuid4()))
        sheet_type = item.get("spr_animation_sheet_type", "DIRECTIONAL_4WAY")
        slug = item["slug"]
        fw = item.get("frame_width", 32)
        fh = item.get("frame_height", 32)
        total_frames = item.get("total_frames", 16)
        walk_ms = item.get("walk_duration_ms", 120)
        attack_ms = item.get("attack_duration_ms", 80)
        tint = item.get("palette_tint", "#DE2626")
        data_uri = item["data_uri"]

        values.append([
            rec_uuid,
            "SpriteAssetManifest",
            sheet_type,
            slug,
            fw,
            fh,
            total_frames,
            walk_ms,
            attack_ms,
            tint,
            data_uri,
            now_ts,
        ])

    manifest_doc = {
        "Format": "BEJSON",
        "Format_Version": "105a",
        "Format_Creator": "Elton Boehnen",
        "Schema_Version": "2.0.0-105",
        "Parent_Hierarchy": parent_hierarchy,
        "Write_Owner_Module": "lib_bejson_Gaming_bejson_assets.js",
        "Primary_Key_Field": "spr_uuid",
        "Type_Discriminator_Field": "spr_record_type",
        "Domain_Type_Field": "spr_animation_sheet_type",
        "Records_Type": ["SpriteAssetManifest"],
        "Fields": fields,
        "Values": values,
    }

    out_file = Path(output_path).resolve()
    out_file.parent.mkdir(parents=True, exist_ok=True)
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(manifest_doc, f, indent=2)

    return manifest_doc
