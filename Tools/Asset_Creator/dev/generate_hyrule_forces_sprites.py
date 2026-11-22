#!/usr/bin/env python3
"""
Tool:          generate_hyrule_forces_sprites.py
Description:   Generates Blue / White / Gold Hyrule Forces enemy sprite sheets
               (hyrule_knight_sheet_32x32, hyrule_archer_sheet_32x32, hyrule_mage_sheet_32x32)
               as 128x32 4-frame SVGs, 1x PNGs, and Base64 converted data files in separated sections.
Project:       Gaming_Editor_Asset_Development
Version:       1.1.0
Author:        Elton Boehnen · boehnenelton2024@gmail.com · boehnenelton2024.pages.dev · github.com/boehnenelton
License:       PolyForm-Noncommercial-1.0.0
RELATIONAL_ID: 4c5d6e7f-8a9b-4c0d-9e1f-2a3b4c5d6e7f
Release_Version: 300
"""

import os
import sys
from pathlib import Path
from termux_playwright import sync_playwright_termux, launch_sync

# Dynamic paths anchored to SCRIPT_PATH
DEV_DIR = Path(__file__).resolve().parent
REPO_ROOT = DEV_DIR.parent
LIB_DIR = REPO_ROOT / "lib"

sys.path.insert(0, str(LIB_DIR))
sys.path.insert(0, str(LIB_DIR / "Core"))
sys.path.insert(0, str(LIB_DIR / "Graphics"))
sys.path.insert(0, str(LIB_DIR / "Gaming_Editors"))

from lib_bejson_asset_base64_converter import export_asset_dual

EXPORTS_DIR = REPO_ROOT / "exports"
HYRULE_OUT = EXPORTS_DIR / "hyrule_forces"
RAW_OUT = EXPORTS_DIR / "raw_images" / "hyrule_forces"
B64_OUT = EXPORTS_DIR / "base64_data" / "hyrule_forces"


def build_hyrule_knight_svg() -> str:
    frames = []
    for i in range(4):
        bob = 1 if i in (1, 3) else 0
        l_y = 27 if i == 1 else (25 if i == 3 else 26)
        r_y = 25 if i == 1 else (27 if i == 3 else 26)
        sw_y = 10 - (1 if i == 1 else 0)
        frames.append(f'''  <g id="knight_{i}" transform="translate({i * 32}, 0)">
    <!-- Gold Plume & Steel Helm -->
    <polygon points="13,{2+bob} 19,{2+bob} 21,{6+bob} 11,{6+bob}" fill="#F59E0B"/>
    <rect x="9" y="{6+bob}" width="14" height="8" fill="#E2E8F0"/>
    <rect x="11" y="{9+bob}" width="10" height="3" fill="#0F172A"/>
    <rect x="12" y="{10+bob}" width="2" height="2" fill="#FDE047"/>
    <rect x="18" y="{10+bob}" width="2" height="2" fill="#FDE047"/>
    <!-- Royal Blue Surcoat & Gold Pauldrons -->
    <rect x="8" y="{14+bob}" width="16" height="11" fill="#1D4ED8"/>
    <rect x="7" y="{14+bob}" width="4" height="4" fill="#F59E0B"/>
    <rect x="21" y="{14+bob}" width="4" height="4" fill="#F59E0B"/>
    <rect x="14" y="{15+bob}" width="4" height="4" fill="#FDE047"/>
    <rect x="8" y="{21+bob}" width="16" height="2" fill="#FFFFFF"/>
    <!-- White/Gold Kite Shield (Left) & Broadsword (Right) -->
    <rect x="5" y="{16+bob}" width="6" height="9" fill="#FFFFFF"/>
    <rect x="6" y="{17+bob}" width="4" height="7" fill="#2563EB"/>
    <rect x="7" y="{19+bob}" width="2" height="3" fill="#FDE047"/>
    <rect x="25" y="{sw_y}" width="2" height="11" fill="#FFFFFF"/>
    <rect x="24" y="{sw_y+9}" width="4" height="2" fill="#F59E0B"/>
    <!-- Armored Boots -->
    <rect x="10" y="{l_y}" width="4" height="4" fill="#1E3A8A"/>
    <rect x="18" y="{r_y}" width="4" height="4" fill="#1E3A8A"/>
  </g>''')
    return _wrap_svg(frames)


def build_hyrule_archer_svg() -> str:
    frames = []
    for i in range(4):
        bob = 1 if i in (1, 3) else 0
        l_y = 27 if i == 1 else (25 if i == 3 else 26)
        r_y = 25 if i == 1 else (27 if i == 3 else 26)
        bow_x = 24 if i != 2 else 25
        frames.append(f'''  <g id="archer_{i}" transform="translate({i * 32}, 0)">
    <!-- Blue Ranger Hood & Gold Trim -->
    <polygon points="16,{3+bob} 22,{7+bob} 23,{13+bob} 9,{13+bob} 10,{7+bob}" fill="#2563EB"/>
    <rect x="10" y="{10+bob}" width="12" height="2" fill="#F59E0B"/>
    <rect x="11" y="{12+bob}" width="10" height="4" fill="#0F172A"/>
    <rect x="12" y="{13+bob}" width="2" height="2" fill="#FFFFFF"/>
    <rect x="18" y="{13+bob}" width="2" height="2" fill="#FFFFFF"/>
    <!-- White Tunic & Blue Cloak -->
    <rect x="10" y="{16+bob}" width="12" height="10" fill="#FFFFFF"/>
    <rect x="9" y="{16+bob}" width="3" height="9" fill="#1D4ED8"/>
    <rect x="10" y="{21+bob}" width="12" height="2" fill="#F59E0B"/>
    <!-- Gold Recurve Bow -->
    <rect x="{bow_x}" y="{11+bob}" width="2" height="12" fill="#F59E0B"/>
    <rect x="{bow_x-2}" y="{10+bob}" width="2" height="2" fill="#FDE047"/>
    <rect x="{bow_x-2}" y="{22+bob}" width="2" height="2" fill="#FDE047"/>
    <line x1="{bow_x-1}" y1="{11+bob}" x2="{bow_x-1}" y2="{23+bob}" stroke="#FFFFFF" stroke-width="1"/>
    <!-- Boots -->
    <rect x="10" y="{l_y}" width="4" height="4" fill="#1E3A8A"/>
    <rect x="18" y="{r_y}" width="4" height="4" fill="#1E3A8A"/>
  </g>''')
    return _wrap_svg(frames)


def build_hyrule_mage_svg() -> str:
    frames = []
    for i in range(4):
        bob = 1 if i in (1, 3) else 0
        orb_r = 2.5 if i in (1, 2) else 1.8
        orb_col = "#FFFFFF" if i == 2 else "#FDE047"
        frames.append(f'''  <g id="mage_{i}" transform="translate({i * 32}, 0)">
    <!-- Gold Circlet & White/Blue Mitre -->
    <polygon points="16,{3+bob} 22,{9+bob} 10,{9+bob}" fill="#FFFFFF"/>
    <rect x="9" y="{9+bob}" width="14" height="3" fill="#F59E0B"/>
    <rect x="11" y="{12+bob}" width="10" height="4" fill="#1E3A8A"/>
    <rect x="12" y="{13+bob}" width="2" height="2" fill="#FDE047"/>
    <rect x="18" y="{13+bob}" width="2" height="2" fill="#FDE047"/>
    <!-- White & Blue Ceremonial Robe -->
    <polygon points="10,{16+bob} 22,{16+bob} 24,{29+bob} 8,{29+bob}" fill="#FFFFFF"/>
    <rect x="13" y="{16+bob}" width="6" height="13" fill="#1D4ED8"/>
    <rect x="14" y="{18+bob}" width="4" height="3" fill="#F59E0B"/>
    <!-- Sacred Light Staff -->
    <rect x="25" y="{8+bob}" width="2" height="20" fill="#F59E0B"/>
    <circle cx="26" cy="{7+bob}" r="{orb_r}" fill="{orb_col}"/>
  </g>''')
    return _wrap_svg(frames)


def _wrap_svg(frames: list[str]) -> str:
    body = "\n".join(frames)
    return (
        '<svg width="128" height="32" viewBox="0 0 128 32" xmlns="http://www.w3.org/2000/svg" '
        'style="image-rendering:pixelated;shape-rendering:crispEdges;">\n'
        '  <rect width="128" height="32" fill="none"/>\n'
        f'{body}\n'
        '</svg>\n'
    )


def main() -> None:
    HYRULE_OUT.mkdir(parents=True, exist_ok=True)
    RAW_OUT.mkdir(parents=True, exist_ok=True)
    B64_OUT.mkdir(parents=True, exist_ok=True)

    assets = {
        "hyrule_knight_sheet_32x32": build_hyrule_knight_svg(),
        "hyrule_archer_sheet_32x32": build_hyrule_archer_svg(),
        "hyrule_mage_sheet_32x32": build_hyrule_mage_svg(),
    }

    with sync_playwright_termux() as p:
        browser = launch_sync(p, headless=True)
        for stem, svg_text in assets.items():
            svg_file = HYRULE_OUT / f"{stem}.svg"
            svg_file.write_text(svg_text, encoding="utf-8")

            # Dual export for SVG
            export_asset_dual(
                svg_file,
                f"{stem}.svg",
                RAW_OUT,
                B64_OUT,
                slug=stem,
                metadata={"faction": "HYRULE_FORCES", "frame_width": 32, "frame_height": 32, "frames": 4},
            )

            page = browser.new_page(viewport={"width": 256, "height": 128})
            html = f'<!DOCTYPE html><html><body style="margin:0;padding:0;background:transparent;">{svg_text}</body></html>'
            page.set_content(html)
            png_file = HYRULE_OUT / f"{stem}.png"
            page.screenshot(path=str(png_file), omit_background=True, clip={"x": 0, "y": 0, "width": 128, "height": 32})
            page.close()

            # Dual export for PNG
            export_asset_dual(
                png_file,
                f"{stem}.png",
                RAW_OUT,
                B64_OUT,
                slug=stem,
                metadata={"faction": "HYRULE_FORCES", "frame_width": 32, "frame_height": 32, "frames": 4},
            )

            print(f"Generated {stem}.svg + .png + .b64.txt (128x32)")
        browser.close()


if __name__ == "__main__":
    main()
