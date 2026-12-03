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
Version:        1.1.0
Release_Version: 301
Date:           2026-11-24
Author:         Elton Boehnen · boehnenelton2024@gmail.com · boehnenelton2024.pages.dev · github.com/boehnenelton
License:        PolyForm-Noncommercial-1.0.0
RELATIONAL_ID:  a1b2c3d4-e5f6-47a8-b9c0-d1e2f3a4b5c6
"""

from __future__ import annotations

import base64
from datetime import datetime, timezone
import hashlib
import json
import logging
import os
from pathlib import Path
import shutil
import sys
from typing import Any, Dict, List, Optional, Tuple, Union
import uuid

_HERE = os.path.dirname(os.path.abspath(__file__))
for _fam in ("Core", "Standards", "Taxonomies", "Graphics", "Gaming_Editors"):
    _p = os.path.normpath(os.path.join(_HERE, _fam))
    if os.path.isdir(_p) and _p not in sys.path:
        sys.path.insert(0, _p)
    _p_parent = os.path.normpath(os.path.join(_HERE, "..", _fam))
    if os.path.isdir(_p_parent) and _p_parent not in sys.path:
        sys.path.insert(0, _p_parent)

from lib_bejson_Gaming_Editors_core import (  # noqa: E402
    gaming_editors_core_build_base64_manifest_105a,
    gaming_editors_core_build_sprites_manifest_105a,
    gaming_editors_core_bytes_to_data_uri,
    gaming_editors_core_encode_base64,
    gaming_editors_core_export_asset_dual,
    gaming_editors_core_file_to_data_uri,
    gaming_editors_core_get_mime_type,
    gaming_editors_core_upsert_sprite_record,
    gaming_editors_core_write_validated_doc,
)
from lib_bejson_Gaming_Editors_schemas import (  # noqa: E402
    GAMING_BASE64_ASSET_MANIFEST_FIELDS,
    GAMING_SPRITES_MANIFEST_FIELDS,
)
from lib_bejson_Gaming_Editors_validator import (  # noqa: E402
    gaming_editors_validator_normalize_105a_doc,
    validate_gaming_editors_barrier,
)

logger = logging.getLogger("lib_bejson_asset_base64_converter")
VERSION = "1.1.0"

# Aliases for backward compatibility
get_mime_type = gaming_editors_core_get_mime_type
encode_bytes_to_base64 = gaming_editors_core_encode_base64
bytes_to_data_uri = gaming_editors_core_bytes_to_data_uri


def file_to_data_uri(file_path: Union[str, Path]) -> str:
    data_uri, _, _, _ = gaming_editors_core_file_to_data_uri(file_path)
    return data_uri


def file_to_raw_base64_string(file_path: Union[str, Path]) -> str:
    raw_bytes = Path(file_path).resolve().read_bytes()
    return gaming_editors_core_encode_base64(raw_bytes)


def export_asset_dual(
    source_file_or_bytes: Union[str, Path, bytes],
    file_name: str,
    raw_images_dir: Union[str, Path],
    base64_data_dir: Union[str, Path],
    slug: Optional[str] = None,
    metadata: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    return gaming_editors_core_export_asset_dual(
        source_file_or_bytes=source_file_or_bytes,
        file_name=file_name,
        raw_images_dir=raw_images_dir,
        base64_data_dir=base64_data_dir,
        asset_slug=slug,
        metadata=metadata,
    )


def separate_asset_directories(
    source_dir: Union[str, Path],
    raw_images_root: Union[str, Path],
    base64_data_root: Union[str, Path],
    subfolder: str = "sprites",
) -> List[Dict[str, Any]]:
    src = Path(source_dir).resolve()
    target_raw = Path(raw_images_root) / subfolder
    target_b64 = Path(base64_data_root) / subfolder
    target_raw.mkdir(parents=True, exist_ok=True)
    target_b64.mkdir(parents=True, exist_ok=True)

    results: List[Dict[str, Any]] = []
    valid_exts = {".png", ".svg", ".gif", ".jpg", ".jpeg", ".webp"}

    for p in sorted(src.iterdir()):
        if p.is_file() and p.suffix.lower() in valid_exts:
            info = export_asset_dual(
                source_file_or_bytes=p,
                file_name=p.name,
                raw_images_dir=target_raw,
                base64_data_dir=target_b64,
                slug=p.stem,
                metadata={"category": subfolder},
            )
            results.append(info)

    return results


def build_sprites_manifest_105a(
    asset_records: List[Dict[str, Any]],
    output_path: Union[str, Path],
    parent_hierarchy: str = "../manifest/105a.mfdb.bejson",
) -> Dict[str, Any]:
    doc = gaming_editors_core_build_sprites_manifest_105a(
        asset_records=asset_records,
        output_path=output_path,
        parent_hierarchy=parent_hierarchy,
    )
    doc["Schema_Version"] = "2.0.0-105"
    fields = doc.get("Fields", [])
    if not fields or fields[0].get("name") != "spr_uuid":
        doc["Fields"] = [
            {"name": "spr_uuid", "type": "string", "required": True, "primary_key": True},
            *fields,
        ]
    Path(output_path).write_text(json.dumps(doc, indent=2), encoding="utf-8")
    return doc
