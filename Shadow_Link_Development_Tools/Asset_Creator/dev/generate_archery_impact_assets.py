#!/usr/bin/env python3
"""
Tool:          generate_archery_impact_assets.py
Description:   Generates Dark Link archery combat animations, directional bow sprite sheets,
               arrow flight graphics, dynamic impact splash VFX matrices vs object types,
               and 24-frame multi-frame animated GIFs.
Project:       Gaming_Editor_Asset_Development
Version:       1.0.0
Author:        Elton Boehnen · boehnenelton2024@gmail.com · boehnenelton2024.pages.dev · github.com/boehnenelton
License:       PolyForm-Noncommercial-1.0.0
RELATIONAL_ID: c8d2e4a1-7b3f-4e6a-9a1b-0e5f2a4c6d8b
"""

import asyncio
import math
import os
import sys
from pathlib import Path
from termux_playwright import async_playwright_termux, launch
from PIL import Image

# Dynamic paths anchored to SCRIPT_PATH
DEV_DIR = Path(__file__).resolve().parent
REPO_ROOT = DEV_DIR.parent
LIB_DIR = REPO_ROOT / "lib"

sys.path.insert(0, str(LIB_DIR))
sys.path.insert(0, str(LIB_DIR / "Core"))
sys.path.insert(0, str(LIB_DIR / "Graphics"))
sys.path.insert(0, str(LIB_DIR / "Gaming_Editors"))

from lib_bejson_asset_base64_converter import export_asset_dual

REPO_EXPORTS = REPO_ROOT / "exports"
REPO_BAD_GUY = REPO_EXPORTS / "bad_guy_tri_color"
REPO_HYRULE = REPO_EXPORTS / "hyrule_forces"
REPO_SHOWCASE = REPO_EXPORTS / "showcase"
RAW_SPRITES = REPO_EXPORTS / "raw_images" / "sprites"
B64_SPRITES = REPO_EXPORTS / "base64_data" / "sprites"
RAW_SHOWCASE = REPO_EXPORTS / "raw_images" / "showcase"
B64_SHOWCASE = REPO_EXPORTS / "base64_data" / "showcase"

for d in (REPO_BAD_GUY, REPO_HYRULE, REPO_SHOWCASE, RAW_SPRITES, B64_SPRITES, RAW_SHOWCASE, B64_SHOWCASE):
    d.mkdir(parents=True, exist_ok=True)

# ===========================================================================
# 1. DARK LINK ARCHERY SPRITE SHEET (128x128, 4 Directions x 4 Frames)
# ===========================================================================

def svg_shadow_link_bow_sheet() -> str:
    """128x128 4-directional 16-frame bow combat sheet (32x32 per frame)."""
    return """<svg width="128" height="128" viewBox="0 0 128 128" xmlns="http://www.w3.org/2000/svg" style="image-rendering:pixelated;shape-rendering:crispEdges;">
  <rect width="128" height="128" fill="none"/>

  <!-- ==================== ROW 0: BOW DOWN ==================== -->
  <!-- Col 0: Equip & Draw Bow -->
  <g transform="translate(0, 0)">
    <polygon points="12,4 20,4 22,8 10,8" fill="#000000"/>
    <rect x="8" y="8" width="16" height="5" fill="#000000"/>
    <rect x="10" y="13" width="12" height="5" fill="#14141a"/>
    <rect x="12" y="14" width="2" height="2" fill="#DE2626"/>
    <rect x="18" y="14" width="2" height="2" fill="#DE2626"/>
    <rect x="9" y="18" width="14" height="8" fill="#000000"/>
    <rect x="9" y="21" width="14" height="2" fill="#DE2626"/>
    <!-- Recurve bow held in left hand -->
    <path d="M5,12 Q3,20 5,28" stroke="#DE2626" stroke-width="2" fill="none"/>
    <path d="M5,12 L5,28" stroke="#FFFFFF" stroke-width="0.8" fill="none"/>
    <rect x="10" y="26" width="4" height="4" fill="#000000"/>
    <rect x="18" y="26" width="4" height="4" fill="#000000"/>
  </g>

  <!-- Col 1: Nock Arrow Down -->
  <g transform="translate(32, 0)">
    <polygon points="12,4 20,4 22,8 10,8" fill="#000000"/>
    <rect x="8" y="8" width="16" height="5" fill="#000000"/>
    <rect x="10" y="13" width="12" height="5" fill="#14141a"/>
    <rect x="12" y="14" width="2" height="2" fill="#DE2626"/>
    <rect x="18" y="14" width="2" height="2" fill="#DE2626"/>
    <rect x="9" y="18" width="14" height="8" fill="#000000"/>
    <!-- Bow horizontal forward -->
    <path d="M8,22 Q16,20 24,22" stroke="#DE2626" stroke-width="2" fill="none"/>
    <line x1="8" y1="22" x2="24" y2="22" stroke="#FFFFFF" stroke-width="0.8"/>
    <!-- Arrow nocked pointing down -->
    <line x1="16" y1="18" x2="16" y2="27" stroke="#000000" stroke-width="1.5"/>
    <polygon points="16,29 14,26 18,26" fill="#FFFFFF"/>
    <rect x="10" y="26" width="4" height="4" fill="#000000"/>
    <rect x="18" y="26" width="4" height="4" fill="#000000"/>
  </g>

  <!-- Col 2: Full Draw Tension Down -->
  <g transform="translate(64, 0)">
    <polygon points="12,5 20,5 22,9 10,9" fill="#000000"/>
    <rect x="8" y="9" width="16" height="5" fill="#000000"/>
    <rect x="10" y="14" width="12" height="5" fill="#14141a"/>
    <rect x="12" y="15" width="2" height="2" fill="#DE2626"/>
    <rect x="18" y="15" width="2" height="2" fill="#DE2626"/>
    <rect x="9" y="19" width="14" height="8" fill="#000000"/>
    <!-- Bow curved under deep tension -->
    <path d="M7,24 Q16,21 25,24" stroke="#DE2626" stroke-width="2.5" fill="none"/>
    <!-- String pulled taut back to chest -->
    <polyline points="7,24 16,16 25,24" stroke="#FFFFFF" stroke-width="1" fill="none"/>
    <!-- Arrow fully drawn with glowing crimson head -->
    <line x1="16" y1="16" x2="16" y2="29" stroke="#000000" stroke-width="1.5"/>
    <polygon points="16,31 13,27 19,27" fill="#FFFFFF"/>
    <circle cx="16" cy="30" r="1.5" fill="#DE2626"/>
    <rect x="9" y="26" width="5" height="4" fill="#000000"/>
    <rect x="18" y="26" width="5" height="4" fill="#000000"/>
  </g>

  <!-- Col 3: Release / Arrow Loosed Down -->
  <g transform="translate(96, 0)">
    <polygon points="12,4 20,4 22,8 10,8" fill="#000000"/>
    <rect x="8" y="8" width="16" height="5" fill="#000000"/>
    <rect x="10" y="13" width="12" height="5" fill="#14141a"/>
    <rect x="12" y="14" width="2" height="2" fill="#DE2626"/>
    <rect x="18" y="14" width="2" height="2" fill="#DE2626"/>
    <rect x="9" y="18" width="14" height="8" fill="#000000"/>
    <!-- String snapped straight forward -->
    <path d="M8,24 Q16,23 24,24" stroke="#DE2626" stroke-width="2" fill="none"/>
    <line x1="8" y1="24" x2="24" y2="24" stroke="#FFFFFF" stroke-width="1"/>
    <!-- Muzzle flash pulse ring -->
    <circle cx="16" cy="28" r="3" stroke="#DE2626" stroke-width="1" fill="none"/>
    <circle cx="16" cy="28" r="1" fill="#FFFFFF"/>
    <rect x="10" y="26" width="4" height="4" fill="#000000"/>
    <rect x="18" y="26" width="4" height="4" fill="#000000"/>
  </g>

  <!-- ==================== ROW 1: BOW UP ==================== -->
  <!-- Col 0: Equip Up -->
  <g transform="translate(0, 32)">
    <polygon points="12,4 20,4 22,8 10,8" fill="#000000"/>
    <polygon points="14,8 18,8 20,16 12,16" fill="#000000"/>
    <rect x="8" y="16" width="16" height="9" fill="#000000"/>
    <!-- Bow slung at back -->
    <path d="M6,10 Q16,14 26,10" stroke="#DE2626" stroke-width="2" fill="none"/>
    <rect x="10" y="25" width="4" height="5" fill="#000000"/>
    <rect x="18" y="25" width="4" height="5" fill="#000000"/>
  </g>

  <!-- Col 1: Nock Up -->
  <g transform="translate(32, 32)">
    <polygon points="12,4 20,4 22,8 10,8" fill="#000000"/>
    <polygon points="14,8 18,8 20,16 12,16" fill="#000000"/>
    <rect x="8" y="16" width="16" height="9" fill="#000000"/>
    <path d="M8,10 Q16,12 24,10" stroke="#DE2626" stroke-width="2" fill="none"/>
    <line x1="16" y1="14" x2="16" y2="6" stroke="#000000" stroke-width="1.5"/>
    <polygon points="16,4 14,7 18,7" fill="#FFFFFF"/>
    <rect x="10" y="25" width="4" height="5" fill="#000000"/>
    <rect x="18" y="25" width="4" height="5" fill="#000000"/>
  </g>

  <!-- Col 2: Full Draw Tension Up -->
  <g transform="translate(64, 32)">
    <polygon points="12,5 20,5 22,9 10,9" fill="#000000"/>
    <polygon points="14,9 18,9 20,17 12,17" fill="#000000"/>
    <rect x="8" y="17" width="16" height="8" fill="#000000"/>
    <path d="M7,8 Q16,11 25,8" stroke="#DE2626" stroke-width="2.5" fill="none"/>
    <polyline points="7,8 16,16 25,8" stroke="#FFFFFF" stroke-width="1" fill="none"/>
    <line x1="16" y1="16" x2="16" y2="3" stroke="#000000" stroke-width="1.5"/>
    <polygon points="16,1 13,5 19,5" fill="#FFFFFF"/>
    <circle cx="16" cy="2" r="1.5" fill="#DE2626"/>
    <rect x="10" y="25" width="4" height="5" fill="#000000"/>
    <rect x="18" y="25" width="4" height="5" fill="#000000"/>
  </g>

  <!-- Col 3: Release Up -->
  <g transform="translate(96, 32)">
    <polygon points="12,4 20,4 22,8 10,8" fill="#000000"/>
    <polygon points="14,8 18,8 20,16 12,16" fill="#000000"/>
    <rect x="8" y="16" width="16" height="9" fill="#000000"/>
    <path d="M8,8 Q16,9 24,8" stroke="#DE2626" stroke-width="2" fill="none"/>
    <line x1="8" y1="8" x2="24" y2="8" stroke="#FFFFFF" stroke-width="1"/>
    <circle cx="16" cy="4" r="3" stroke="#DE2626" stroke-width="1" fill="none"/>
    <rect x="10" y="25" width="4" height="5" fill="#000000"/>
    <rect x="18" y="25" width="4" height="5" fill="#000000"/>
  </g>

  <!-- ==================== ROW 2: BOW LEFT ==================== -->
  <!-- Col 0: Equip Left -->
  <g transform="translate(0, 64)">
    <polygon points="14,4 18,4 21,9 12,9" fill="#000000"/>
    <rect x="11" y="9" width="12" height="6" fill="#000000"/>
    <rect x="10" y="15" width="8" height="4" fill="#14141a"/>
    <rect x="11" y="16" width="2" height="2" fill="#DE2626"/>
    <rect x="10" y="19" width="12" height="7" fill="#000000"/>
    <path d="M6,12 Q4,18 6,24" stroke="#DE2626" stroke-width="2" fill="none"/>
    <rect x="11" y="26" width="4" height="4" fill="#000000"/>
    <rect x="17" y="26" width="5" height="4" fill="#000000"/>
  </g>

  <!-- Col 1: Nock Left -->
  <g transform="translate(32, 64)">
    <polygon points="13,4 17,4 20,9 11,9" fill="#000000"/>
    <rect x="10" y="9" width="12" height="6" fill="#000000"/>
    <rect x="9" y="15" width="8" height="4" fill="#14141a"/>
    <rect x="10" y="16" width="2" height="2" fill="#DE2626"/>
    <rect x="9" y="19" width="12" height="7" fill="#000000"/>
    <path d="M8,10 Q4,18 8,26" stroke="#DE2626" stroke-width="2" fill="none"/>
    <line x1="8" y1="10" x2="8" y2="26" stroke="#FFFFFF" stroke-width="0.8"/>
    <!-- Arrow nocked horizontal left -->
    <line x1="16" y1="18" x2="5" y2="18" stroke="#000000" stroke-width="1.5"/>
    <polygon points="3,18 6,16 6,20" fill="#FFFFFF"/>
    <rect x="10" y="26" width="4" height="4" fill="#000000"/>
    <rect x="16" y="26" width="5" height="4" fill="#000000"/>
  </g>

  <!-- Col 2: Full Draw Tension Left (Deep Draw) -->
  <g transform="translate(64, 64)">
    <polygon points="12,5 16,5 19,10 10,10" fill="#000000"/>
    <rect x="9" y="10" width="12" height="6" fill="#000000"/>
    <rect x="8" y="16" width="8" height="4" fill="#14141a"/>
    <rect x="9" y="17" width="2" height="2" fill="#DE2626"/>
    <rect x="8" y="20" width="12" height="6" fill="#000000"/>
    <!-- Bow deeply flexed left -->
    <path d="M6,10 Q2,18 6,26" stroke="#DE2626" stroke-width="2.5" fill="none"/>
    <polyline points="6,10 18,18 6,26" stroke="#FFFFFF" stroke-width="1" fill="none"/>
    <line x1="18" y1="18" x2="3" y2="18" stroke="#000000" stroke-width="1.5"/>
    <polygon points="1,18 4,15 4,21" fill="#FFFFFF"/>
    <circle cx="2" cy="18" r="1.5" fill="#DE2626"/>
    <rect x="8" y="26" width="5" height="4" fill="#000000"/>
    <rect x="16" y="25" width="4" height="5" fill="#000000"/>
  </g>

  <!-- Col 3: Release Left -->
  <g transform="translate(96, 64)">
    <polygon points="13,4 17,4 20,9 11,9" fill="#000000"/>
    <rect x="10" y="9" width="12" height="6" fill="#000000"/>
    <rect x="9" y="15" width="8" height="4" fill="#14141a"/>
    <rect x="10" y="16" width="2" height="2" fill="#DE2626"/>
    <rect x="9" y="19" width="12" height="7" fill="#000000"/>
    <path d="M6,10 Q4,18 6,26" stroke="#DE2626" stroke-width="2" fill="none"/>
    <line x1="6" y1="10" x2="6" y2="26" stroke="#FFFFFF" stroke-width="1"/>
    <!-- Muzzle burst -->
    <circle cx="2" cy="18" r="3" stroke="#DE2626" stroke-width="1" fill="none"/>
    <line x1="0" y1="18" x2="-4" y2="18" stroke="#FFFFFF" stroke-width="1.5"/>
    <rect x="10" y="26" width="4" height="4" fill="#000000"/>
    <rect x="16" y="26" width="4" height="4" fill="#000000"/>
  </g>

  <!-- ==================== ROW 3: BOW RIGHT ==================== -->
  <!-- Col 0: Equip Right -->
  <g transform="translate(0, 96)">
    <polygon points="15,4 19,4 21,9 12,9" fill="#000000"/>
    <rect x="10" y="9" width="12" height="6" fill="#000000"/>
    <rect x="15" y="15" width="8" height="4" fill="#14141a"/>
    <rect x="20" y="16" width="2" height="2" fill="#DE2626"/>
    <rect x="11" y="19" width="12" height="7" fill="#000000"/>
    <path d="M26,12 Q28,18 26,24" stroke="#DE2626" stroke-width="2" fill="none"/>
    <rect x="11" y="26" width="5" height="4" fill="#000000"/>
    <rect x="18" y="26" width="4" height="4" fill="#000000"/>
  </g>

  <!-- Col 1: Nock Right -->
  <g transform="translate(32, 96)">
    <polygon points="15,4 19,4 21,9 12,9" fill="#000000"/>
    <rect x="10" y="9" width="12" height="6" fill="#000000"/>
    <rect x="15" y="15" width="8" height="4" fill="#14141a"/>
    <rect x="20" y="16" width="2" height="2" fill="#DE2626"/>
    <rect x="11" y="19" width="12" height="7" fill="#000000"/>
    <path d="M24,10 Q28,18 24,26" stroke="#DE2626" stroke-width="2" fill="none"/>
    <line x1="24" y1="10" x2="24" y2="26" stroke="#FFFFFF" stroke-width="0.8"/>
    <line x1="16" y1="18" x2="27" y2="18" stroke="#000000" stroke-width="1.5"/>
    <polygon points="29,18 26,16 26,20" fill="#FFFFFF"/>
    <rect x="11" y="26" width="5" height="4" fill="#000000"/>
    <rect x="18" y="26" width="4" height="4" fill="#000000"/>
  </g>

  <!-- Col 2: Full Draw Tension Right -->
  <g transform="translate(64, 96)">
    <polygon points="16,5 20,5 22,10 13,10" fill="#000000"/>
    <rect x="11" y="10" width="12" height="6" fill="#000000"/>
    <rect x="16" y="16" width="8" height="4" fill="#14141a"/>
    <rect x="21" y="17" width="2" height="2" fill="#DE2626"/>
    <rect x="12" y="20" width="12" height="6" fill="#000000"/>
    <!-- Bow deeply flexed right -->
    <path d="M26,10 Q30,18 26,26" stroke="#DE2626" stroke-width="2.5" fill="none"/>
    <polyline points="26,10 14,18 26,26" stroke="#FFFFFF" stroke-width="1" fill="none"/>
    <line x1="14" y1="18" x2="29" y2="18" stroke="#000000" stroke-width="1.5"/>
    <polygon points="31,18 28,15 28,21" fill="#FFFFFF"/>
    <circle cx="30" cy="18" r="1.5" fill="#DE2626"/>
    <rect x="12" y="25" width="4" height="5" fill="#000000"/>
    <rect x="19" y="26" width="5" height="4" fill="#000000"/>
  </g>

  <!-- Col 3: Release Right -->
  <g transform="translate(96, 96)">
    <polygon points="15,4 19,4 21,9 12,9" fill="#000000"/>
    <rect x="10" y="9" width="12" height="6" fill="#000000"/>
    <rect x="15" y="15" width="8" height="4" fill="#14141a"/>
    <rect x="20" y="16" width="2" height="2" fill="#DE2626"/>
    <rect x="11" y="19" width="12" height="7" fill="#000000"/>
    <path d="M26,10 Q28,18 26,26" stroke="#DE2626" stroke-width="2" fill="none"/>
    <line x1="26" y1="10" x2="26" y2="26" stroke="#FFFFFF" stroke-width="1"/>
    <!-- Muzzle burst -->
    <circle cx="30" cy="18" r="3" stroke="#DE2626" stroke-width="1" fill="none"/>
    <line x1="32" y1="18" x2="36" y2="18" stroke="#FFFFFF" stroke-width="1.5"/>
    <rect x="12" y="26" width="4" height="4" fill="#000000"/>
    <rect x="18" y="26" width="4" height="4" fill="#000000"/>
  </g>
</svg>"""

# ===========================================================================
# 2. ARROW FLIGHT GRAPHICS (128x32, 4 Directional Flight Frames)
# ===========================================================================

def svg_shadow_arrow_flight() -> str:
    """128x32 4 directional arrow flight frames (Down, Up, Left, Right, 32x32 each)."""
    return """<svg width="128" height="32" viewBox="0 0 128 32" xmlns="http://www.w3.org/2000/svg" style="image-rendering:pixelated;shape-rendering:crispEdges;">
  <rect width="128" height="32" fill="none"/>

  <!-- Col 0: Arrow Flight Down -->
  <g transform="translate(0, 0)">
    <!-- Particle wake trail -->
    <line x1="16" y1="2" x2="16" y2="10" stroke="#DE2626" stroke-width="1" stroke-dasharray="2,2"/>
    <circle cx="15" cy="5" r="1" fill="#DE2626"/>
    <circle cx="17" cy="8" r="1" fill="#FFFFFF"/>
    <!-- Arrow body -->
    <line x1="16" y1="10" x2="16" y2="24" stroke="#000000" stroke-width="2"/>
    <!-- Fletching -->
    <polygon points="16,10 13,6 16,8" fill="#DE2626"/>
    <polygon points="16,10 19,6 16,8" fill="#DE2626"/>
    <!-- Arrowhead -->
    <polygon points="16,28 12,23 20,23" fill="#FFFFFF"/>
    <polygon points="16,28 14,24 18,24" fill="#DE2626"/>
  </g>

  <!-- Col 1: Arrow Flight Up -->
  <g transform="translate(32, 0)">
    <line x1="16" y1="30" x2="16" y2="22" stroke="#DE2626" stroke-width="1" stroke-dasharray="2,2"/>
    <circle cx="15" cy="27" r="1" fill="#DE2626"/>
    <circle cx="17" cy="24" r="1" fill="#FFFFFF"/>
    <line x1="16" y1="22" x2="16" y2="8" stroke="#000000" stroke-width="2"/>
    <polygon points="16,22 13,26 16,24" fill="#DE2626"/>
    <polygon points="16,22 19,26 16,24" fill="#DE2626"/>
    <polygon points="16,4 12,9 20,9" fill="#FFFFFF"/>
    <polygon points="16,4 14,8 18,8" fill="#DE2626"/>
  </g>

  <!-- Col 2: Arrow Flight Left -->
  <g transform="translate(64, 0)">
    <line x1="30" y1="16" x2="22" y2="16" stroke="#DE2626" stroke-width="1" stroke-dasharray="2,2"/>
    <circle cx="27" cy="15" r="1" fill="#DE2626"/>
    <circle cx="24" cy="17" r="1" fill="#FFFFFF"/>
    <line x1="22" y1="16" x2="8" y2="16" stroke="#000000" stroke-width="2"/>
    <polygon points="22,16 26,13 24,16" fill="#DE2626"/>
    <polygon points="22,16 26,19 24,16" fill="#DE2626"/>
    <polygon points="4,16 9,12 9,20" fill="#FFFFFF"/>
    <polygon points="4,16 8,14 8,18" fill="#DE2626"/>
  </g>

  <!-- Col 3: Arrow Flight Right -->
  <g transform="translate(96, 0)">
    <line x1="2" y1="16" x2="10" y2="16" stroke="#DE2626" stroke-width="1" stroke-dasharray="2,2"/>
    <circle cx="5" cy="15" r="1" fill="#DE2626"/>
    <circle cx="8" cy="17" r="1" fill="#FFFFFF"/>
    <line x1="10" y1="16" x2="24" y2="16" stroke="#000000" stroke-width="2"/>
    <polygon points="10,16 6,13 8,16" fill="#DE2626"/>
    <polygon points="10,16 6,19 8,16" fill="#DE2626"/>
    <polygon points="28,16 23,12 23,20" fill="#FFFFFF"/>
    <polygon points="28,16 24,14 24,18" fill="#DE2626"/>
  </g>
</svg>"""

# ===========================================================================
# 3. DYNAMIC IMPACT SPLASH VFX MATRIX VS OBJECT TYPES (192x192, 4x4)
# ===========================================================================

def svg_vfx_arrow_impact_dynamics() -> str:
    """192x192 Dynamic Impact Splash VFX Matrix (4 Object Types x 4 Frames, 48x48 each).
    Row 0: flesh_organic (#DE2626 Blood Splatter)
    Row 1: stone_masonry (#FFFFFF Flint Spark & Masonry Dust)
    Row 2: wood_barrier (#A16207 Wood Splinter & Embedded Quiver)
    Row 3: metal_shield (#FDE047 Ricochet Spark Shower & Kinetic Shock)
    """
    return """<svg width="192" height="192" viewBox="0 0 192 192" xmlns="http://www.w3.org/2000/svg" style="image-rendering:pixelated;shape-rendering:crispEdges;">
  <rect width="192" height="192" fill="none"/>

  <!-- ==================== ROW 0: FLESH / ORGANIC ==================== -->
  <!-- Col 0: Puncture Entrance -->
  <g transform="translate(0, 0)">
    <circle cx="24" cy="24" r="3" fill="#DE2626"/>
    <line x1="24" y1="24" x2="12" y2="24" stroke="#000000" stroke-width="2"/>
    <polygon points="24,24 21,22 21,26" fill="#FFFFFF"/>
    <circle cx="26" cy="22" r="1" fill="#DE2626"/>
    <circle cx="26" cy="26" r="1" fill="#DE2626"/>
  </g>
  <!-- Col 1: Radial Blood Burst Splatter -->
  <g transform="translate(48, 0)">
    <circle cx="24" cy="24" r="5" fill="#DE2626"/>
    <circle cx="24" cy="24" r="2" fill="#000000"/>
    <!-- Droplet bursts -->
    <circle cx="34" cy="18" r="2" fill="#DE2626"/>
    <circle cx="36" cy="28" r="1.5" fill="#DE2626"/>
    <circle cx="28" cy="34" r="2" fill="#DE2626"/>
    <circle cx="22" cy="12" r="1.5" fill="#DE2626"/>
    <circle cx="16" cy="16" r="1" fill="#DE2626"/>
    <line x1="24" y1="24" x2="10" y2="24" stroke="#000000" stroke-width="2"/>
  </g>
  <!-- Col 2: Arterial Spray Dispersal -->
  <g transform="translate(96, 0)">
    <circle cx="24" cy="24" r="4" fill="#DE2626"/>
    <path d="M26,20 Q36,16 42,20" stroke="#DE2626" stroke-width="1.5" fill="none"/>
    <path d="M26,28 Q38,32 40,38" stroke="#DE2626" stroke-width="1.5" fill="none"/>
    <circle cx="44" cy="20" r="1" fill="#DE2626"/>
    <circle cx="42" cy="38" r="1" fill="#DE2626"/>
    <circle cx="30" cy="10" r="1" fill="#DE2626"/>
  </g>
  <!-- Col 3: Lingering Blood Stain & Motes -->
  <g transform="translate(144, 0)">
    <ellipse cx="25" cy="25" rx="6" ry="4" fill="#DE2626" opacity="0.8"/>
    <circle cx="24" cy="24" r="2" fill="#000000"/>
    <circle cx="38" cy="22" r="1" fill="#DE2626"/>
    <circle cx="36" cy="32" r="1" fill="#DE2626"/>
  </g>

  <!-- ==================== ROW 1: STONE / MASONRY ==================== -->
  <!-- Col 0: High-Impact Flint Spark -->
  <g transform="translate(0, 48)">
    <line x1="24" y1="24" x2="12" y2="24" stroke="#000000" stroke-width="2"/>
    <polygon points="24,24 20,21 20,27" fill="#FFFFFF"/>
    <!-- Intense spark cross -->
    <line x1="24" y1="18" x2="24" y2="30" stroke="#FFFFFF" stroke-width="2"/>
    <line x1="18" y1="24" x2="30" y2="24" stroke="#FFFFFF" stroke-width="2"/>
    <circle cx="24" cy="24" r="3" fill="#DE2626"/>
  </g>
  <!-- Col 1: Shattered Flint Explosion -->
  <g transform="translate(48, 48)">
    <!-- Shattered arrow shards -->
    <line x1="22" y1="22" x2="16" y2="18" stroke="#000000" stroke-width="1.5"/>
    <line x1="22" y1="26" x2="16" y2="30" stroke="#000000" stroke-width="1.5"/>
    <!-- White flint sparks flying -->
    <polygon points="28,20 32,21 29,23" fill="#FFFFFF"/>
    <polygon points="30,28 34,26 31,30" fill="#FFFFFF"/>
    <polygon points="26,14 28,16 24,17" fill="#FFFFFF"/>
    <!-- Grey stone dust puffs -->
    <circle cx="28" cy="24" r="5" fill="#64748B" opacity="0.6"/>
    <circle cx="22" cy="24" r="4" fill="#64748B" opacity="0.6"/>
  </g>
  <!-- Col 2: Expanding Stone Dust Cloud -->
  <g transform="translate(96, 48)">
    <circle cx="28" cy="22" r="8" fill="#64748B" opacity="0.5"/>
    <circle cx="32" cy="28" r="7" fill="#64748B" opacity="0.5"/>
    <circle cx="20" cy="26" r="6" fill="#64748B" opacity="0.5"/>
    <rect x="36" y="16" width="2" height="2" fill="#FFFFFF"/>
    <rect x="38" y="32" width="2" height="2" fill="#FFFFFF"/>
    <rect x="14" y="34" width="2" height="2" fill="#64748B"/>
  </g>
  <!-- Col 3: Settling Stone Dust Embers -->
  <g transform="translate(144, 48)">
    <circle cx="30" cy="24" r="10" stroke="#64748B" stroke-width="1" stroke-dasharray="2,3" fill="none"/>
    <circle cx="26" cy="18" r="1.5" fill="#64748B"/>
    <circle cx="34" cy="26" r="1" fill="#FFFFFF"/>
    <circle cx="22" cy="30" r="1" fill="#64748B"/>
  </g>

  <!-- ==================== ROW 2: WOOD / BARRIER ==================== -->
  <!-- Col 0: Deep Wood Puncture Thud -->
  <g transform="translate(0, 96)">
    <!-- Wood barrier surface at x=24 -->
    <line x1="24" y1="12" x2="24" y2="36" stroke="#78350F" stroke-width="3"/>
    <!-- Arrow penetrating -->
    <line x1="8" y1="24" x2="26" y2="24" stroke="#000000" stroke-width="2"/>
    <polygon points="28,24 24,22 24,26" fill="#FFFFFF"/>
    <!-- Tiny entry crack -->
    <line x1="24" y1="20" x2="28" y2="18" stroke="#A16207" stroke-width="1"/>
    <line x1="24" y1="28" x2="28" y2="30" stroke="#A16207" stroke-width="1"/>
  </g>
  <!-- Col 1: Wood Splinter Eruption -->
  <g transform="translate(48, 96)">
    <line x1="24" y1="12" x2="24" y2="36" stroke="#78350F" stroke-width="3"/>
    <line x1="8" y1="24" x2="28" y2="24" stroke="#000000" stroke-width="2"/>
    <!-- Erupting grain splinters -->
    <line x1="24" y1="22" x2="18" y2="16" stroke="#A16207" stroke-width="1.5"/>
    <line x1="24" y1="26" x2="18" y2="32" stroke="#A16207" stroke-width="1.5"/>
    <polygon points="20,14 22,13 21,16" fill="#A16207"/>
    <polygon points="20,34 22,35 21,32" fill="#A16207"/>
  </g>
  <!-- Col 2: Quivering Embedded Shaft (Vibration) -->
  <g transform="translate(96, 96)">
    <line x1="24" y1="12" x2="24" y2="36" stroke="#78350F" stroke-width="3"/>
    <!-- Arrow embedded at slight tilt -->
    <line x1="6" y1="22" x2="28" y2="24" stroke="#000000" stroke-width="2"/>
    <!-- Vibration blur streaks -->
    <line x1="8" y1="20" x2="20" y2="22" stroke="#DE2626" stroke-width="0.8" stroke-dasharray="2,2"/>
    <line x1="8" y1="26" x2="20" y2="24" stroke="#DE2626" stroke-width="0.8" stroke-dasharray="2,2"/>
    <!-- Falling splinters -->
    <rect x="20" y="32" width="2" height="1" fill="#A16207"/>
    <rect x="22" y="38" width="1" height="2" fill="#78350F"/>
  </g>
  <!-- Col 3: Shaft Settles Firm in Grain -->
  <g transform="translate(144, 96)">
    <line x1="24" y1="12" x2="24" y2="36" stroke="#78350F" stroke-width="3"/>
    <!-- Arrow firmly planted -->
    <line x1="8" y1="24" x2="28" y2="24" stroke="#000000" stroke-width="2"/>
    <polygon points="8,24 5,22 7,24" fill="#DE2626"/>
    <polygon points="8,24 5,26 7,24" fill="#DE2626"/>
    <rect x="22" y="40" width="2" height="1" fill="#78350F"/>
  </g>

  <!-- ==================== ROW 3: METAL / SHIELD ==================== -->
  <!-- Col 0: White-Hot Ricochet Flash -->
  <g transform="translate(0, 144)">
    <!-- Metal shield rim at x=24 -->
    <path d="M24,10 Q28,24 24,38" stroke="#1D4ED8" stroke-width="3" fill="none"/>
    <line x1="8" y1="24" x2="24" y2="24" stroke="#000000" stroke-width="2"/>
    <!-- Blinding impact flash -->
    <circle cx="24" cy="24" r="6" fill="#FFFFFF"/>
    <circle cx="24" cy="24" r="2" fill="#FDE047"/>
  </g>
  <!-- Col 1: Violent 120-Degree Spark Shower -->
  <g transform="translate(48, 144)">
    <path d="M24,10 Q28,24 24,38" stroke="#1D4ED8" stroke-width="3" fill="none"/>
    <!-- Ricocheting sparks -->
    <line x1="24" y1="24" x2="12" y2="12" stroke="#FDE047" stroke-width="2"/>
    <line x1="24" y1="24" x2="10" y2="18" stroke="#FFFFFF" stroke-width="1.5"/>
    <line x1="24" y1="24" x2="10" y2="30" stroke="#FFFFFF" stroke-width="1.5"/>
    <line x1="24" y1="24" x2="12" y2="36" stroke="#FDE047" stroke-width="2"/>
    <circle cx="10" cy="11" r="1.5" fill="#FDE047"/>
    <circle cx="10" cy="37" r="1.5" fill="#FDE047"/>
    <!-- Snapped arrowhead bouncing back -->
    <line x1="20" y1="22" x2="14" y2="20" stroke="#000000" stroke-width="1.5"/>
  </g>
  <!-- Col 2: Kinetic Shock Ring & Deflection Arc -->
  <g transform="translate(96, 144)">
    <path d="M24,10 Q28,24 24,38" stroke="#1D4ED8" stroke-width="3" fill="none"/>
    <!-- Concentric shock ring rippling on shield -->
    <circle cx="24" cy="24" r="12" stroke="#FDE047" stroke-width="1.5" fill="none"/>
    <circle cx="24" cy="24" r="16" stroke="#FFFFFF" stroke-width="1" stroke-dasharray="3,3" fill="none"/>
    <!-- Arrow bouncing away -->
    <line x1="16" y1="16" x2="8" y2="8" stroke="#000000" stroke-width="2"/>
    <polygon points="17,17 14,14 19,15" fill="#FFFFFF"/>
  </g>
  <!-- Col 3: Dissipating Ricochet Sparks -->
  <g transform="translate(144, 144)">
    <path d="M24,10 Q28,24 24,38" stroke="#1D4ED8" stroke-width="3" fill="none"/>
    <circle cx="14" cy="12" r="1" fill="#FDE047"/>
    <circle cx="8" cy="20" r="1" fill="#FFFFFF"/>
    <circle cx="12" cy="34" r="1" fill="#FDE047"/>
    <circle cx="24" cy="24" r="2" fill="#FDE047"/>
  </g>
</svg>"""

# ===========================================================================
# 4. RASTERIZATION & 24-FRAME ANIMATION COMPILER
# ===========================================================================

async def render_all():
    print("Beginning Archery and Dynamic Impact asset generation...")

    # 1. Write Standalone SVG Files
    svg_files = {
        "shadow_link_bow_sheet_32x32.svg": svg_shadow_link_bow_sheet(),
        "shadow_arrow_flight_32x32.svg": svg_shadow_arrow_flight(),
        "vfx_arrow_impact_dynamics_48x48.svg": svg_vfx_arrow_impact_dynamics(),
    }

    for fname, content in svg_files.items():
        svg_path = REPO_BAD_GUY / fname
        svg_path.write_text(content, encoding="utf-8")
        export_asset_dual(svg_path, fname, RAW_SPRITES, B64_SPRITES, slug=Path(fname).stem)
        print(f"Saved SVG + Base64: {fname}")

    # 2. Rasterize PNGs & GIFs via Playwright
    print("Launching Playwright for rasterization...")
    async with async_playwright_termux() as p:
        browser = await launch(p, headless=True)
        context = await browser.new_context(device_scale_factor=2)
        page = await context.new_page()

        async def render_svg_to_png(svg_str, width, height, out_paths, bg="transparent"):
            html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  * {{ margin:0; padding:0; box-sizing:border-box; }}
  body {{ background: {bg}; width: 100vw; height: 100vh; display:flex; align-items:center; justify-content:center; }}
  #stage {{ width:{width}px; height:{height}px; background:{bg}; display:flex; align-items:center; justify-content:center; }}
</style>
</head>
<body>
  <div id="stage">{svg_str}</div>
</body>
</html>"""
            await page.set_content(html)
            await page.wait_for_timeout(50)
            stage = await page.query_selector("#stage")
            primary_path = out_paths[0]
            await stage.screenshot(path=str(primary_path), omit_background=(bg == "transparent"))
            for other in out_paths[1:]:
                other.write_bytes(primary_path.read_bytes())
            print(f"Rendered PNG: {primary_path.name} ({width}x{height})")

        # Rasterize Sprite Sheets & VFX Strips
        png_targets = [
            ("shadow_link_bow_sheet_32x32.png", svg_shadow_link_bow_sheet(), 128, 128),
            ("shadow_arrow_flight_32x32.png", svg_shadow_arrow_flight(), 128, 32),
            ("vfx_arrow_impact_dynamics_48x48.png", svg_vfx_arrow_impact_dynamics(), 192, 192),
        ]

        for png_name, svg_content, w, h in png_targets:
            png_path = REPO_BAD_GUY / png_name
            await render_svg_to_png(svg_content, w, h, [png_path])
            export_asset_dual(png_path, png_name, RAW_SPRITES, B64_SPRITES, slug=Path(png_name).stem)

        # -------------------------------------------------------------------
        # 3. 24-Frame Archery Shot & Dynamic Impact GIF (320x160)
        # -------------------------------------------------------------------
        print("Rendering 24-frame Dark Link Archery & Dynamic Impact animation...")
        frames_dir = REPO_SHOWCASE / "_bow_frames"
        frames_dir.mkdir(parents=True, exist_ok=True)
        frame_images = []

        for f in range(24):
            # Sequence:
            # f: 0-4: Equip bow, pull arrow from back harness
            # f: 5-9: Nock arrow, draw string to maximum tension with crimson energy sparks
            # f: 10: Release! String snaps, muzzle flash burst
            # f: 11-15: Arrow streaks across arena (flight x: 80 -> 250)
            # f: 16: Impact detonation at target (x=255)
            # f: 17-20: Dynamic impact splash (sparks, wood splinters, blood mist, shockwave ring)
            # f: 21-23: Target shows embedded quivering arrow / deflection, Link lowers bow to idle

            target_x = 255
            target_y = 110

            if f <= 4:
                # Equip & Draw
                draw_step = f / 4.0
                bow_angle = 30 - draw_step * 30
                bow_svg = f"""<svg width="320" height="160" viewBox="0 0 320 160" xmlns="http://www.w3.org/2000/svg" style="image-rendering:pixelated;">
  <rect width="320" height="160" fill="#08080E"/>
  <line x1="0" y1="128" x2="320" y2="128" stroke="#161622" stroke-width="2"/>
  <rect x="0" y="129" width="320" height="31" fill="#0A0A10"/>
  <!-- Target Dummy / Shield at x=255 -->
  <g transform="translate({target_x}, {target_y})">
    <rect x="-6" y="-20" width="12" height="24" fill="#78350F" stroke="#A16207" stroke-width="2"/>
    <circle cx="0" cy="-8" r="4" fill="#DE2626"/>
    <circle cx="0" cy="-8" r="2" fill="#FFFFFF"/>
    <rect x="-2" y="4" width="4" height="14" fill="#451A03"/>
  </g>
  <!-- Dark Link pulling out bow -->
  <g transform="translate(60, 110)">
    <polygon points="-6,-18 6,-18 8,-12 -8,-12" fill="#000000"/>
    <rect x="-8" y="-12" width="16" height="6" fill="#000000"/>
    <rect x="-6" y="-6" width="12" height="4" fill="#14141a"/>
    <rect x="0" y="-5" width="2" height="2" fill="#DE2626"/>
    <rect x="-7" y="-2" width="14" height="8" fill="#000000"/>
    <rect x="-7" y="1" width="14" height="2" fill="#DE2626"/>
    <!-- Recurve bow being raised -->
    <g transform="translate(8, -2) rotate({bow_angle:.1f})">
      <path d="M0,-12 Q6,0 0,12" stroke="#DE2626" stroke-width="2.5" fill="none"/>
      <line x1="0" y1="-12" x2="0" y2="12" stroke="#FFFFFF" stroke-width="0.8"/>
    </g>
    <!-- Arrow pulled from back quiver -->
    <line x1="-8" y1="-14" x2="{-4 + f*2}" y2="{-10 + f*2}" stroke="#000000" stroke-width="1.5"/>
    <polygon points="{-4 + f*2},{-10 + f*2} {-2 + f*2},{-12 + f*2} {-2 + f*2},{-8 + f*2}" fill="#DE2626"/>
    <rect x="-6" y="6" width="5" height="6" fill="#000000"/>
    <rect x="2" y="6" width="5" height="6" fill="#000000"/>
  </g>
</svg>"""
            elif f <= 9:
                # Nock & Pull Back to Full Draw Tension
                draw_tension = (f - 5) / 4.0
                string_pull_x = 8 - draw_tension * 10
                bow_svg = f"""<svg width="320" height="160" viewBox="0 0 320 160" xmlns="http://www.w3.org/2000/svg" style="image-rendering:pixelated;">
  <rect width="320" height="160" fill="#08080E"/>
  <line x1="0" y1="128" x2="320" y2="128" stroke="#161622" stroke-width="2"/>
  <rect x="0" y="129" width="320" height="31" fill="#0A0A10"/>
  <!-- Target Dummy -->
  <g transform="translate({target_x}, {target_y})">
    <rect x="-6" y="-20" width="12" height="24" fill="#78350F" stroke="#A16207" stroke-width="2"/>
    <circle cx="0" cy="-8" r="4" fill="#DE2626"/>
    <circle cx="0" cy="-8" r="2" fill="#FFFFFF"/>
    <rect x="-2" y="4" width="4" height="14" fill="#451A03"/>
  </g>
  <!-- Dark Link in full draw tension -->
  <g transform="translate(60, 110)">
    <polygon points="-6,-18 6,-18 8,-12 -8,-12" fill="#000000"/>
    <rect x="-8" y="-12" width="16" height="6" fill="#000000"/>
    <rect x="-6" y="-6" width="12" height="4" fill="#14141a"/>
    <rect x="0" y="-5" width="2" height="2" fill="#DE2626"/>
    <rect x="-7" y="-2" width="14" height="8" fill="#000000"/>
    <!-- Deep Bow Flex -->
    <path d="M12,-14 Q{18 + draw_tension*4},0 12,14" stroke="#DE2626" stroke-width="2.5" fill="none"/>
    <polyline points="12,-14 {string_pull_x},0 12,14" stroke="#FFFFFF" stroke-width="1.2" fill="none"/>
    <!-- Nocked Arrow with Blazing Tip -->
    <line x1="{string_pull_x}" y1="0" x2="16" y2="0" stroke="#000000" stroke-width="2"/>
    <polygon points="18,0 14,-3 14,3" fill="#FFFFFF"/>
    <circle cx="17" cy="0" r="{1.5 + draw_tension*1.5}" fill="#DE2626"/>
    <!-- Swirling Crimson Energy Sparks -->
    <circle cx="{12 + math.cos(f)*8:.1f}" cy="{math.sin(f)*8:.1f}" r="1" fill="#DE2626"/>
    <circle cx="{14 - math.sin(f)*6:.1f}" cy="{-math.cos(f)*6:.1f}" r="1" fill="#FFFFFF"/>
    <rect x="-6" y="6" width="5" height="6" fill="#000000"/>
    <rect x="2" y="6" width="5" height="6" fill="#000000"/>
  </g>
</svg>"""
            elif f == 10:
                # Release Frame (String snaps forward, muzzle ring flash)
                bow_svg = f"""<svg width="320" height="160" viewBox="0 0 320 160" xmlns="http://www.w3.org/2000/svg" style="image-rendering:pixelated;">
  <rect width="320" height="160" fill="#08080E"/>
  <line x1="0" y1="128" x2="320" y2="128" stroke="#161622" stroke-width="2"/>
  <rect x="0" y="129" width="320" height="31" fill="#0A0A10"/>
  <!-- Target Dummy -->
  <g transform="translate({target_x}, {target_y})">
    <rect x="-6" y="-20" width="12" height="24" fill="#78350F" stroke="#A16207" stroke-width="2"/>
    <circle cx="0" cy="-8" r="4" fill="#DE2626"/>
    <circle cx="0" cy="-8" r="2" fill="#FFFFFF"/>
    <rect x="-2" y="4" width="4" height="14" fill="#451A03"/>
  </g>
  <!-- Dark Link Release Recoil -->
  <g transform="translate(60, 110)">
    <polygon points="-6,-18 6,-18 8,-12 -8,-12" fill="#000000"/>
    <rect x="-8" y="-12" width="16" height="6" fill="#000000"/>
    <rect x="-6" y="-6" width="12" height="4" fill="#14141a"/>
    <rect x="0" y="-5" width="2" height="2" fill="#DE2626"/>
    <rect x="-7" y="-2" width="14" height="8" fill="#000000"/>
    <!-- Bow string snapped forward -->
    <path d="M12,-14 Q16,0 12,14" stroke="#DE2626" stroke-width="2" fill="none"/>
    <line x1="12" y1="-14" x2="12" y2="14" stroke="#FFFFFF" stroke-width="1.2"/>
    <!-- Muzzle Flash Rings -->
    <circle cx="20" cy="0" r="8" stroke="#DE2626" stroke-width="2" fill="none"/>
    <circle cx="20" cy="0" r="4" fill="#FFFFFF"/>
    <!-- Arrow just launched -->
    <line x1="18" y1="0" x2="32" y2="0" stroke="#000000" stroke-width="2"/>
    <polygon points="34,0 30,-3 30,3" fill="#FFFFFF"/>
    <rect x="-6" y="6" width="5" height="6" fill="#000000"/>
    <rect x="2" y="6" width="5" height="6" fill="#000000"/>
  </g>
</svg>"""
            elif f <= 15:
                # Arrow Flight Across Arena
                flight_p = (f - 11) / 4.0
                arrow_x = 95 + flight_p * (target_x - 105)
                bow_svg = f"""<svg width="320" height="160" viewBox="0 0 320 160" xmlns="http://www.w3.org/2000/svg" style="image-rendering:pixelated;">
  <rect width="320" height="160" fill="#08080E"/>
  <line x1="0" y1="128" x2="320" y2="128" stroke="#161622" stroke-width="2"/>
  <rect x="0" y="129" width="320" height="31" fill="#0A0A10"/>
  <!-- Target Dummy -->
  <g transform="translate({target_x}, {target_y})">
    <rect x="-6" y="-20" width="12" height="24" fill="#78350F" stroke="#A16207" stroke-width="2"/>
    <circle cx="0" cy="-8" r="4" fill="#DE2626"/>
    <circle cx="0" cy="-8" r="2" fill="#FFFFFF"/>
    <rect x="-2" y="4" width="4" height="14" fill="#451A03"/>
  </g>
  <!-- Dark Link in Follow-Through -->
  <g transform="translate(60, 110)">
    <polygon points="-6,-18 6,-18 8,-12 -8,-12" fill="#000000"/>
    <rect x="-8" y="-12" width="16" height="6" fill="#000000"/>
    <rect x="-6" y="-6" width="12" height="4" fill="#14141a"/>
    <rect x="0" y="-5" width="2" height="2" fill="#DE2626"/>
    <rect x="-7" y="-2" width="14" height="8" fill="#000000"/>
    <path d="M10,-12 Q14,0 10,12" stroke="#DE2626" stroke-width="2" fill="none"/>
    <line x1="10" y1="-12" x2="10" y2="12" stroke="#FFFFFF" stroke-width="1"/>
    <rect x="-6" y="6" width="5" height="6" fill="#000000"/>
    <rect x="2" y="6" width="5" height="6" fill="#000000"/>
  </g>
  <!-- High-Speed Arrow with Motion Blur & Trailing Particle Wake -->
  <g transform="translate({arrow_x:.1f}, 110)">
    <!-- Crimson Wake Trail -->
    <line x1="-30" y1="0" x2="-8" y2="0" stroke="#DE2626" stroke-width="2" stroke-dasharray="4,2"/>
    <circle cx="-16" cy="-2" r="1.5" fill="#DE2626"/>
    <circle cx="-24" cy="2" r="1" fill="#FFFFFF"/>
    <!-- Arrow Body -->
    <line x1="-12" y1="0" x2="6" y2="0" stroke="#000000" stroke-width="2.5"/>
    <polygon points="-12,0 -16,-3 -14,0" fill="#DE2626"/>
    <polygon points="-12,0 -16,3 -14,0" fill="#DE2626"/>
    <polygon points="10,0 5,-3 5,3" fill="#FFFFFF"/>
    <circle cx="8" cy="0" r="2" fill="#DE2626"/>
  </g>
</svg>"""
            elif f <= 20:
                # Impact Detonation & Dynamic Splash
                impact_step = f - 16
                shock_r = 10 + impact_step * 8
                flash_bg = "#FFFFFF" if impact_step == 0 else "#08080E"
                bow_svg = f"""<svg width="320" height="160" viewBox="0 0 320 160" xmlns="http://www.w3.org/2000/svg" style="image-rendering:pixelated;">
  <rect width="320" height="160" fill="{flash_bg}"/>
  <line x1="0" y1="128" x2="320" y2="128" stroke="#161622" stroke-width="2"/>
  <rect x="0" y="129" width="320" height="31" fill="#0A0A10"/>
  <!-- Target Impact Point (255, 110) -->
  <g transform="translate({target_x}, {target_y})">
    <rect x="-6" y="-20" width="12" height="24" fill="#78350F" stroke="#A16207" stroke-width="2"/>
    <rect x="-2" y="4" width="4" height="14" fill="#451A03"/>
    <!-- Embedded vibrating arrow -->
    <line x1="-20" y1="{-8 + math.sin(f*3)*2:.1f}" x2="0" y2="-8" stroke="#000000" stroke-width="2"/>
    <polygon points="-20,{-8 + math.sin(f*3)*2:.1f} -24,{-11 + math.sin(f*3)*2:.1f} -22,{-8 + math.sin(f*3)*2:.1f}" fill="#DE2626"/>
    <!-- Dynamic Impact Shockwave Ring -->
    <circle cx="0" cy="-8" r="{shock_r}" stroke="#DE2626" stroke-width="2.5" fill="none"/>
    <circle cx="0" cy="-8" r="{shock_r - 4}" stroke="#FFFFFF" stroke-width="1.5" fill="none"/>
    <!-- Radial Spark & Splinter Burst -->
    <line x1="0" y1="-8" x2="{-shock_r - 6}" y2="{-16 - impact_step*3}" stroke="#FDE047" stroke-width="2"/>
    <line x1="0" y1="-8" x2="{-shock_r - 8}" y2="{4 + impact_step*3}" stroke="#FFFFFF" stroke-width="1.5"/>
    <polygon points="{-12 - impact_step*4},{-18} {-15 - impact_step*4},{-16} {-13 - impact_step*4},{-20}" fill="#A16207"/>
    <polygon points="{-14 - impact_step*4},{2} {-18 - impact_step*4},{4} {-15 - impact_step*4},{1}" fill="#A16207"/>
    <!-- Blood & Void Droplets -->
    <circle cx="{-6 - impact_step*4}" cy="{-12}" r="2" fill="#DE2626"/>
    <circle cx="{-8 - impact_step*3}" cy="{-2}" r="1.5" fill="#DE2626"/>
  </g>
  <!-- Dark Link Lowering Bow -->
  <g transform="translate(60, 110)">
    <polygon points="-6,-18 6,-18 8,-12 -8,-12" fill="#000000"/>
    <rect x="-8" y="-12" width="16" height="6" fill="#000000"/>
    <rect x="-6" y="-6" width="12" height="4" fill="#14141a"/>
    <rect x="0" y="-5" width="2" height="2" fill="#DE2626"/>
    <rect x="-7" y="-2" width="14" height="8" fill="#000000"/>
    <path d="M6,-8 Q10,2 6,14" stroke="#DE2626" stroke-width="2" fill="none"/>
    <rect x="-6" y="6" width="5" height="6" fill="#000000"/>
    <rect x="2" y="6" width="5" height="6" fill="#000000"/>
  </g>
</svg>"""
            else:
                # Quiver Settling & Dark Link Confident Combat Stance (distinct dynamic states)
                spark_drift = (f - 20) * 2.5
                vibe_y = (23 - f) * 0.6
                eye_flare = 2.2 - (f - 21) * 0.4
                bow_svg = f"""<svg width="320" height="160" viewBox="0 0 320 160" xmlns="http://www.w3.org/2000/svg" style="image-rendering:pixelated;">
  <rect width="320" height="160" fill="#08080E"/>
  <line x1="0" y1="128" x2="320" y2="128" stroke="#161622" stroke-width="2"/>
  <rect x="0" y="129" width="320" height="31" fill="#0A0A10"/>
  <!-- Target Dummy with Deeply Embedded Arrow -->
  <g transform="translate({target_x}, {target_y})">
    <rect x="-6" y="-20" width="12" height="24" fill="#78350F" stroke="#A16207" stroke-width="2"/>
    <circle cx="0" cy="-8" r="4" fill="#DE2626"/>
    <rect x="-2" y="4" width="4" height="14" fill="#451A03"/>
    <!-- Embedded Arrow Shaft with decaying vibration -->
    <line x1="-18" y1="{-8 + vibe_y:.1f}" x2="0" y2="-8" stroke="#000000" stroke-width="2"/>
    <polygon points="-18,{-8 + vibe_y:.1f} -22,{-10 + vibe_y:.1f} -20,{-8 + vibe_y:.1f}" fill="#DE2626"/>
    <polygon points="-18,{-8 + vibe_y:.1f} -22,{-6 + vibe_y:.1f} -20,{-8 + vibe_y:.1f}" fill="#DE2626"/>
    <!-- Lingering Impact Sparks Drifting Down -->
    <circle cx="{-10 - spark_drift:.1f}" cy="{-14 + spark_drift:.1f}" r="1" fill="#FDE047"/>
    <circle cx="{-12 - spark_drift:.1f}" cy="{0 + spark_drift:.1f}" r="1" fill="#DE2626"/>
  </g>
  <!-- Dark Link at Ready Idle -->
  <g transform="translate(60, 110)">
    <polygon points="-6,-18 6,-18 8,-12 -8,-12" fill="#000000"/>
    <rect x="-8" y="-12" width="16" height="6" fill="#000000"/>
    <rect x="-6" y="-6" width="12" height="4" fill="#14141a"/>
    <rect x="0" y="-5" width="{eye_flare:.1f}" height="{eye_flare:.1f}" fill="#DE2626"/>
    <rect x="-7" y="-2" width="14" height="8" fill="#000000"/>
    <path d="M4,-6 Q8,4 4,14" stroke="#DE2626" stroke-width="2" fill="none"/>
    <rect x="-6" y="6" width="5" height="6" fill="#000000"/>
    <rect x="2" y="6" width="5" height="6" fill="#000000"/>
  </g>
</svg>"""

            frame_path = frames_dir / f"bow_{f:02d}.png"
            await render_svg_to_png(bow_svg, 320, 160, [frame_path], bg="#08080E")
            frame_images.append(Image.open(frame_path))

        # Save 24-frame GIF
        bow_gif_path_repo = REPO_SHOWCASE / "shadow_link_bow_shoot_24frames.gif"
        frame_images[0].save(
            bow_gif_path_repo,
            save_all=True,
            append_images=frame_images[1:],
            duration=42,  # ~24 fps
            loop=0
        )
        export_asset_dual(
            bow_gif_path_repo,
            bow_gif_path_repo.name,
            RAW_SHOWCASE,
            B64_SHOWCASE,
            slug="shadow_link_bow_shoot_24frames"
        )
        print(f"Compiled 24-frame GIF + Base64: {bow_gif_path_repo.name} (loop=0, n_frames={len(frame_images)})")

        # -------------------------------------------------------------------
        # 5. Composite Archery & Dynamic Impact Showcase Banner (640x320)
        # -------------------------------------------------------------------
        showcase_html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  * {{ margin:0; padding:0; box-sizing:border-box; }}
  body {{ background:#050508; width:100vw; height:100vh; display:flex; align-items:center; justify-content:center; font-family:monospace; color:#FFF; }}
  #stage {{
    width: 640px; height: 320px; background: #0C0C12; border: 2px solid #1C1C24;
    display: flex; flex-direction: column; overflow: hidden; position: relative;
  }}
  .header-bar {{
    width: 100%; height: 34px; background: #14141E; border-bottom: 1px solid #22222E;
    display: flex; align-items: center; justify-content: space-between; padding: 0 16px; font-size: 11px;
  }}
  .split-pane {{
    flex: 1; display: flex; width: 100%; height: 100%;
  }}
  .pane-left {{
    flex: 1; background: #000000; border-right: 2px solid #DE2626;
    display: flex; flex-direction: column; align-items: center; justify-content: space-between; padding: 12px;
  }}
  .pane-right {{
    flex: 1; background: #070710;
    display: flex; flex-direction: column; align-items: center; justify-content: space-between; padding: 12px;
  }}
  .section-title {{ font-size: 13px; font-weight: bold; letter-spacing: 1px; color: #DE2626; }}
  .sheet-preview {{
    display: flex; gap: 8px; align-items: center; background: #0A0A10; border: 1px solid #22222E;
    padding: 6px; border-radius: 4px;
  }}
  .vfx-matrix-box {{
    display: flex; flex-direction: column; gap: 4px; width: 100%; background: #0A0A14;
    border: 1px solid #222232; border-radius: 4px; padding: 6px;
  }}
  .matrix-row {{
    display: flex; justify-content: space-between; align-items: center; font-size: 9px;
  }}
  .data-table {{
    width: 100%; border-collapse: collapse; font-size: 9px; margin-top: 4px;
  }}
  .data-table th {{ background: #161622; color: #DE2626; text-align: left; padding: 3px 6px; }}
  .data-table td {{ border-bottom: 1px solid #1C1C28; padding: 3px 6px; color: #CCCCCC; }}
</style>
</head>
<body>
  <div id="stage">
    <div class="header-bar">
      <span style="color:#DE2626; font-weight:bold;">DARK LINK ARCHERY & DYNAMIC IMPACT ENGINE</span>
      <span style="color:#888899;">BEJSON 105a · OBJECT DYNAMICS MATRIX</span>
    </div>
    <div class="split-pane">
      <!-- Left: Archery Animation & Flight Assets -->
      <div class="pane-left">
        <div style="display:flex; flex-direction:column; align-items:center; gap:2px;">
          <span class="section-title">DARK ARCHERY COMBAT SHEET</span>
          <span style="font-size:9px; color:#888888;">4 DIRECTIONS · EQUIP · NOCK · DRAW · RELEASE</span>
        </div>

        <!-- 3-Frame Draw Preview -->
        <div class="sheet-preview">
          <div style="width:32px; height:32px; overflow:hidden;">
            <img src="file://{REPO_BAD_GUY.resolve()}/shadow_link_bow_sheet_32x32.png" style="width:128px; height:128px; transform:translate(-32px, -64px); image-rendering:pixelated;" />
          </div>
          <div style="width:32px; height:32px; overflow:hidden;">
            <img src="file://{REPO_BAD_GUY.resolve()}/shadow_link_bow_sheet_32x32.png" style="width:128px; height:128px; transform:translate(-64px, -64px); image-rendering:pixelated;" />
          </div>
          <div style="width:32px; height:32px; overflow:hidden;">
            <img src="file://{REPO_BAD_GUY.resolve()}/shadow_link_bow_sheet_32x32.png" style="width:128px; height:128px; transform:translate(-96px, -64px); image-rendering:pixelated;" />
          </div>
        </div>

        <!-- Arrow Flight Strip -->
        <div style="display:flex; flex-direction:column; align-items:center; gap:4px; width:100%;">
          <span style="font-size:9px; color:#888899; text-transform:uppercase;">Directional Arrow Flight Sprites (128x32)</span>
          <img src="file://{REPO_BAD_GUY.resolve()}/shadow_arrow_flight_32x32.png" style="width:128px; height:32px; image-rendering:pixelated;" />
        </div>

        <div style="display:flex; justify-content:space-around; width:100%; font-size:9px; background:#111118; padding:4px; border-radius:3px;">
          <span>VELOCITY: <b style="color:#DE2626;">480 PX/S</b></span>
          <span>DRAW TIME: <b style="color:#FFFFFF;">250 MS</b></span>
          <span>PIERCE: <b style="color:#DE2626;">LEVEL 3</b></span>
        </div>
      </div>

      <!-- Right: Dynamic Impact vs Object Type Matrix -->
      <div class="pane-right">
        <div style="display:flex; flex-direction:column; align-items:center; gap:2px;">
          <span class="section-title" style="color:#FFFFFF;">DYNAMIC IMPACT VS OBJECT TYPE</span>
          <span style="font-size:9px; color:#888888;">BEJSON 105a PHYSICAL REACTION REGISTRY</span>
        </div>

        <table class="data-table">
          <tr>
            <th>OBJECT TYPE</th>
            <th>BEHAVIOR</th>
            <th>DMG</th>
            <th>RECOIL</th>
            <th>PARTICLES</th>
          </tr>
          <tr>
            <td style="color:#DE2626; font-weight:bold;">flesh_organic</td>
            <td>embed/bleed</td>
            <td>1.5x</td>
            <td>0.10</td>
            <td>24 (Blood Splatter)</td>
          </tr>
          <tr>
            <td style="color:#FFFFFF; font-weight:bold;">stone_masonry</td>
            <td>shatter</td>
            <td>0.25x</td>
            <td>0.70</td>
            <td>18 (Flint Spark)</td>
          </tr>
          <tr>
            <td style="color:#A16207; font-weight:bold;">wood_barrier</td>
            <td>embed/quiver</td>
            <td>0.85x</td>
            <td>0.40</td>
            <td>14 (Splinter Shards)</td>
          </tr>
          <tr>
            <td style="color:#FDE047; font-weight:bold;">metal_shield</td>
            <td>ricochet</td>
            <td>0.05x</td>
            <td>0.95</td>
            <td>32 (Spark Shower)</td>
          </tr>
        </table>

        <!-- Impact VFX Sheet Matrix Thumbnail Preview -->
        <div style="display:flex; gap:8px; align-items:center; background:#0A0A10; padding:4px 8px; border-radius:4px; border:1px solid #1C1C28;">
          <span style="font-size:9px; color:#888899;">VFX MATRIX (192x192):</span>
          <img src="file://{REPO_BAD_GUY.resolve()}/vfx_arrow_impact_dynamics_48x48.png" style="width:48px; height:48px; image-rendering:pixelated;" />
        </div>
      </div>
    </div>
  </div>
</body>
</html>"""
        banner_path_repo = REPO_SHOWCASE / "archery_impact_showcase_640x320.png"
        await page.set_content(showcase_html)
        await page.wait_for_timeout(100)
        stage = await page.query_selector("#stage")
        await stage.screenshot(path=str(banner_path_repo))
        export_asset_dual(
            banner_path_repo,
            banner_path_repo.name,
            RAW_SHOWCASE,
            B64_SHOWCASE,
            slug="archery_impact_showcase_640x320"
        )
        print(f"Rendered Archery Impact Showcase Banner + Base64: {banner_path_repo.name}")

        await browser.close()

    print("All archery combat assets, arrow flight sprites, impact VFX, Base64 data files, and 24-frame GIFs generated successfully.")

if __name__ == "__main__":
    asyncio.run(render_all())
