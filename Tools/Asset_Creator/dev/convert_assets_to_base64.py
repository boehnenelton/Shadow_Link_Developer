#!/usr/bin/env python3
"""
Tool:          convert_assets_to_base64.py
Family:         Gaming_Editors / Asset_Tools
Description:   CLI tool to convert raw game image assets into Base64 Data URIs,
               separate asset exports into raw images and Base64 data file sections,
               and build BEJSON 105a-compliant manifests for direct game deployment.
Version:       1.0.0
Date:          2026-11-22
Author:        Elton Boehnen · boehnenelton2024@gmail.com · boehnenelton2024.pages.dev · github.com/boehnenelton
License:       PolyForm-Noncommercial-1.0.0
RELATIONAL_ID: a1b2c3d4-e5f6-47a8-b9c0-1d2e3f4a5b6c
Release_Version: 300
"""

import argparse
import os
import sys
from pathlib import Path

# Add local lib directory dynamically to sys.path
SCRIPT_PATH = Path(__file__).resolve()
DEV_DIR = SCRIPT_PATH.parent
REPO_ROOT = DEV_DIR.parent
LIB_DIR = REPO_ROOT / "lib"

sys.path.insert(0, str(LIB_DIR))
sys.path.insert(0, str(LIB_DIR / "Core"))
sys.path.insert(0, str(LIB_DIR / "Graphics"))
sys.path.insert(0, str(LIB_DIR / "Gaming_Editors"))

from lib_bejson_asset_base64_converter import (
    file_to_data_uri,
    export_asset_dual,
    separate_asset_directories,
    build_sprites_manifest_105a,
    SUPPORTED_EXTENSIONS,
)

DIVIDER_49 = "=" * 49
LINE_49 = "-" * 49


def _p(msg: str = "") -> None:
    """Print with 49-column clamp."""
    if len(msg) > 49 and "\n" not in msg:
        sys.stdout.write(msg[:46] + "...\n")
    else:
        sys.stdout.write(msg + "\n")
    sys.stdout.flush()


def run_single_file(file_path: Path, raw_out: Path, b64_out: Path) -> None:
    if not file_path.exists():
        _p(f"Error: File not found: {file_path}")
        sys.exit(1)

    _p(DIVIDER_49)
    _p("  BASE64 ASSET CONVERSION (SINGLE FILE)")
    _p(LINE_49)
    _p(f"File: {file_path.name}")

    res = export_asset_dual(file_path, file_path.name, raw_out, b64_out)
    _p(f"Raw image:  {res['raw_file'].name}")
    _p(f"B64 data:   {res['b64_file'].name}")
    _p(f"Raw Bytes:  {res['raw_bytes_len']} bytes")
    _p(f"B64 Length: {res['b64_len']} chars")
    _p(DIVIDER_49)
    _p("Conversion complete.")


def run_all_exports(exports_dir: Path) -> None:
    raw_section = exports_dir / "raw_images"
    b64_section = exports_dir / "base64_data"

    _p(DIVIDER_49)
    _p("  SEPARATING ASSETS: RAW IMAGES & BASE64")
    _p(LINE_49)
    _p(f"Root: {exports_dir.name}")
    _p(f"Raw Section:  {raw_section.relative_to(REPO_ROOT)}")
    _p(f"B64 Section:  {b64_section.relative_to(REPO_ROOT)}")
    _p(LINE_49)

    total_converted = 0
    manifest_records = []

    # 1. Process bad_guy_tri_color
    bad_guy_dir = exports_dir / "bad_guy_tri_color"
    if bad_guy_dir.exists():
        _p("Processing bad_guy_tri_color...")
        items = separate_asset_directories(bad_guy_dir, raw_section, b64_section, "sprites")
        total_converted += len(items)
        _p(f"  Converted {len(items)} items")

    # 2. Process hyrule_forces
    hyrule_dir = exports_dir / "hyrule_forces"
    if hyrule_dir.exists():
        _p("Processing hyrule_forces...")
        items = separate_asset_directories(hyrule_dir, raw_section, b64_section, "hyrule_forces")
        total_converted += len(items)
        _p(f"  Converted {len(items)} items")

    # 3. Process showcase
    showcase_dir = exports_dir / "showcase"
    if showcase_dir.exists():
        _p("Processing showcase...")
        items = separate_asset_directories(showcase_dir, raw_section, b64_section, "showcase")
        total_converted += len(items)
        _p(f"  Converted {len(items)} items")

    # 4. Process ss2_compatible
    ss2_dir = exports_dir / "ss2_compatible" / "assets"
    if ss2_dir.exists():
        _p("Processing ss2_compatible/assets...")
        items = separate_asset_directories(
            ss2_dir,
            exports_dir / "ss2_compatible" / "raw_images",
            exports_dir / "ss2_compatible" / "base64_data",
        )
        total_converted += len(items)
        for it in items:
            if it["filename"].endswith(".png") and "sprites" in str(it["raw_file"]):
                manifest_records.append({
                    "slug": it["slug"],
                    "data_uri": it["data_uri"],
                    "frame_width": 32,
                    "frame_height": 32,
                    "total_frames": 16 if "sheet" in it["slug"] else 4,
                })
        _p(f"  Converted {len(items)} ss2 items")

    # 5. Build Unified Base64 Sprites Manifest
    if manifest_records:
        manifest_out = b64_section / "manifests" / "sprites_base64_manifest.105a.bejson"
        build_sprites_manifest_105a(manifest_records, manifest_out)
        _p(LINE_49)
        _p("Generated Base64 Sprites Manifest:")
        _p(f"  {manifest_out.name} ({len(manifest_records)} records)")

    _p(DIVIDER_49)
    _p(f"TOTAL CONVERTED ASSETS: {total_converted}")
    _p(DIVIDER_49)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Convert game assets into Base64 Data URIs and separate exports into raw and Base64 sections."
    )
    parser.add_argument("--all", action="store_true", help="Batch convert and separate all asset directories in exports/")
    parser.add_argument("--file", type=str, help="Convert a single image file to Base64")
    parser.add_argument("--src", type=str, help="Custom source directory containing images")
    parser.add_argument("--raw-out", type=str, default="raw_images", help="Target directory for raw images")
    parser.add_argument("--b64-out", type=str, default="base64_data", help="Target directory for Base64 data files")

    args = parser.parse_args()
    exports_dir = REPO_ROOT / "exports"

    if args.file:
        raw_out = Path(args.raw_out).resolve()
        b64_out = Path(args.b64_out).resolve()
        run_single_file(Path(args.file).resolve(), raw_out, b64_out)
    elif args.src:
        src_dir = Path(args.src).resolve()
        raw_out = Path(args.raw_out).resolve()
        b64_out = Path(args.b64_out).resolve()
        items = separate_asset_directories(src_dir, raw_out, b64_out)
        _p(f"Converted {len(items)} assets from {src_dir.name}")
    else:
        # Default or --all: process all exports in project
        run_all_exports(exports_dir)


if __name__ == "__main__":
    main()
