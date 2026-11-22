#!/usr/bin/env python3
"""
Tool:          generate_topdown_dungeon_scene.py
Description:   Renders an authentic TOP-DOWN 2D dungeon combat scene (Zelda: Link's Awakening perspective)
               featuring Dark Link drawing his bow and shooting a shadow arrow across a dungeon room,
               striking a Hyrule Royal Guard's shield with dynamic top-down ricochet sparks,
               and compiling a 24-frame multi-frame animated GIF and companion showcase banner.
Project:       Gaming_Editor_Asset_Development
Version:       1.0.0
Author:        Elton Boehnen · boehnenelton2024@gmail.com · boehnenelton2024.pages.dev · github.com/boehnenelton
License:       PolyForm-Noncommercial-1.0.0
RELATIONAL_ID: 9e8d7c6b-5a4f-3e2d-1c0b-9a8f7e6d5c4b
"""

import asyncio
import math
import os
import sys
from pathlib import Path
from termux_playwright import async_playwright_termux, launch
from PIL import Image

DEV_DIR = Path(__file__).resolve().parent
REPO_ROOT = DEV_DIR.parent
LIB_DIR = REPO_ROOT / "lib"

sys.path.insert(0, str(LIB_DIR))
sys.path.insert(0, str(LIB_DIR / "Core"))
sys.path.insert(0, str(LIB_DIR / "Graphics"))
sys.path.insert(0, str(LIB_DIR / "Gaming_Editors"))
from lib_bejson_asset_base64_converter import export_asset_dual

EXPORTS_DIR = REPO_ROOT / "exports"
REPO_SHOWCASE = EXPORTS_DIR / "showcase"
RAW_SHOWCASE = EXPORTS_DIR / "raw_images" / "showcase"
B64_SHOWCASE = EXPORTS_DIR / "base64_data" / "showcase"

REPO_SHOWCASE.mkdir(parents=True, exist_ok=True)
RAW_SHOWCASE.mkdir(parents=True, exist_ok=True)
B64_SHOWCASE.mkdir(parents=True, exist_ok=True)


def svg_topdown_dungeon_frame(f: int) -> str:
    """Renders a single frame (320x160) in authentic 2D TOP-DOWN perspective."""
    # Top-Down Dungeon Coordinates:
    # Room: 320x160
    # Top wall: y=0 to y=28 (stone blocks, dungeon torches at x=80, x=240)
    # Floor: y=28 to y=160 (32x32 stone tiles)
    # Dark Link position: (64, 112)
    # Hyrule Guard position: starts at (240, 64)

    # Torch flicker animation (flickers every frame)
    torch1_r = 3.5 + math.sin(f * 1.5) * 1.0
    torch2_r = 3.5 + math.cos(f * 1.5) * 1.0

    # Guard position with recoil
    guard_recoil_x = 0.0
    guard_recoil_y = 0.0
    if 16 <= f <= 20:
        step = f - 16
        guard_recoil_x = (step + 1) * 3.5
        guard_recoil_y = -(step + 1) * 1.5
    elif f > 20:
        guard_recoil_x = 16.0
        guard_recoil_y = -6.0

    guard_x = 240 + guard_recoil_x
    guard_y = 64 + guard_recoil_y

    # Link position & bow state:
    # f 0-4: Steps into position, draws bow from back
    # f 5-9: Aims diagonally up-right, draws string to cheek (tension glow)
    # f 10: Release! (muzzle flash shock ring on floor)
    # f 11-15: Arrow flight diagonally across floor (from 80, 102 -> 232, 66)
    # f 16-20: Impact explosion & 120° top-down ricochet sparks on shield
    # f 21-23: Smoke settling, guard bracing, Link ready

    # Trajectory: from (78, 104) to (236, 68)
    arrow_start_x = 78.0
    arrow_start_y = 104.0
    arrow_hit_x = 236.0
    arrow_hit_y = 68.0

    svg_parts = [
        f"""<svg width="320" height="160" viewBox="0 0 320 160" xmlns="http://www.w3.org/2000/svg" style="image-rendering:pixelated;shape-rendering:crispEdges;">
  <!-- ==================== TOP-DOWN DUNGEON ROOM ==================== -->
  <rect width="320" height="160" fill="#0C0C14"/>

  <!-- Top Wall (Masonry Blocks) -->
  <rect x="0" y="0" width="320" height="28" fill="#181824"/>
  <line x1="0" y1="28" x2="320" y2="28" stroke="#2A2A3C" stroke-width="2"/>
  <!-- Wall brick seams -->
  <line x1="40" y1="0" x2="40" y2="28" stroke="#101018" stroke-width="1"/>
  <line x1="120" y1="0" x2="120" y2="28" stroke="#101018" stroke-width="1"/>
  <line x1="200" y1="0" x2="200" y2="28" stroke="#101018" stroke-width="1"/>
  <line x1="280" y1="0" x2="280" y2="28" stroke="#101018" stroke-width="1"/>

  <!-- Top-Down Torches with Radial Light Casting on Floor -->
  <g transform="translate(80, 18)">
    <circle cx="0" cy="0" r="{14 + torch1_r * 2:.1f}" fill="#DE2626" opacity="0.15"/>
    <circle cx="0" cy="0" r="{8 + torch1_r:.1f}" fill="#DE2626" opacity="0.3"/>
    <circle cx="0" cy="0" r="{torch1_r:.1f}" fill="#FDE047"/>
    <rect x="-2" y="2" width="4" height="6" fill="#451A03"/>
  </g>
  <g transform="translate(240, 18)">
    <circle cx="0" cy="0" r="{14 + torch2_r * 2:.1f}" fill="#DE2626" opacity="0.15"/>
    <circle cx="0" cy="0" r="{8 + torch2_r:.1f}" fill="#DE2626" opacity="0.3"/>
    <circle cx="0" cy="0" r="{torch2_r:.1f}" fill="#FDE047"/>
    <rect x="-2" y="2" width="4" height="6" fill="#451A03"/>
  </g>

  <!-- Dungeon Floor Flagstones (32x32 Grid in Top-Down Perspective) -->
  <g stroke="#14141E" stroke-width="1">
    <line x1="0" y1="60" x2="320" y2="60"/>
    <line x1="0" y1="92" x2="320" y2="92"/>
    <line x1="0" y1="124" x2="320" y2="124"/>
    <line x1="0" y1="156" x2="320" y2="156"/>
    <line x1="32" y1="28" x2="32" y2="160"/>
    <line x1="64" y1="28" x2="64" y2="160"/>
    <line x1="96" y1="28" x2="96" y2="160"/>
    <line x1="128" y1="28" x2="128" y2="160"/>
    <line x1="160" y1="28" x2="160" y2="160"/>
    <line x1="192" y1="28" x2="192" y2="160"/>
    <line x1="224" y1="28" x2="224" y2="160"/>
    <line x1="256" y1="28" x2="256" y2="160"/>
    <line x1="288" y1="28" x2="288" y2="160"/>
  </g>
  <!-- Floor cracks & details -->
  <path d="M140,80 L146,84 L144,90" stroke="#08080E" stroke-width="1" fill="none"/>
  <path d="M210,130 L216,132 L220,130" stroke="#08080E" stroke-width="1" fill="none"/>
  <!-- Top-Down Golden Treasure Chest behind guard -->
  <g transform="translate(288, 48)">
    <rect x="-8" y="-6" width="16" height="12" fill="#F59E0B" stroke="#B45309" stroke-width="1.5"/>
    <line x1="-8" y1="0" x2="8" y2="0" stroke="#451A03" stroke-width="1"/>
    <rect x="-2" y="-1" width="4" height="3" fill="#FFFFFF"/>
  </g>
"""
    ]

    # --- TOP-DOWN HYRULE ROYAL GUARD (At target position) ---
    guard_shield_tilt = 0.0
    if 16 <= f <= 20:
        guard_shield_tilt = -15.0

    svg_parts.append(f"""
  <!-- ==================== TOP-DOWN HYRULE GUARD ==================== -->
  <g transform="translate({guard_x:.1f}, {guard_y:.1f})">
    <!-- Top-down drop shadow on floor -->
    <ellipse cx="0" cy="8" rx="10" ry="5" fill="#000000" opacity="0.4"/>
    <!-- Guard Helmet (Viewed from top-down / 45° angle) -->
    <circle cx="0" cy="0" r="7" fill="#1D4ED8"/>
    <polygon points="0,-7 3,-1 0,1 -3,-1" fill="#F59E0B"/>
    <rect x="-4" y="1" width="8" height="2" fill="#FFFFFF"/>
    <!-- Shoulders & Royal Blue Mantle -->
    <ellipse cx="0" cy="4" rx="11" ry="6" fill="#1D4ED8"/>
    <rect x="-8" y="2" width="16" height="3" fill="#FFFFFF"/>
    <!-- Halberd held upright/angled -->
    <line x1="10" y1="8" x2="14" y2="-12" stroke="#F59E0B" stroke-width="2"/>
    <polygon points="14,-14 17,-8 11,-8" fill="#FFFFFF"/>
    <!-- Top-Down Royal Kite Shield facing down-left toward Dark Link -->
    <g transform="translate(-8, 3) rotate({guard_shield_tilt})">
      <path d="M-6,-4 L4,-4 L2,7 L-1,10 L-4,7 Z" fill="#1D4ED8" stroke="#F59E0B" stroke-width="1.5"/>
      <polygon points="-1,0 1,4 -3,4" fill="#F59E0B"/>
    </g>
  </g>
""")

    # --- TOP-DOWN DARK LINK (At 64, 112) ---
    link_x = 64.0
    link_y = 112.0
    # Calculate draw tension (f: 5-9)
    draw_amount = 0.0
    if 5 <= f <= 9:
        draw_amount = (f - 5) / 4.0
    elif f == 10:
        draw_amount = 1.0

    svg_parts.append(f"""
  <!-- ==================== TOP-DOWN DARK LINK ==================== -->
  <g transform="translate({link_x}, {link_y})">
    <!-- Drop shadow -->
    <ellipse cx="0" cy="8" rx="9" ry="5" fill="#000000" opacity="0.5"/>
    <!-- Top-Down Hood & Tunic (Pointed black cap trailing back-left) -->
    <polygon points="-4,-4 -12,-8 -8,-2" fill="#000000"/>
    <circle cx="0" cy="0" r="7" fill="#000000"/>
    <!-- Face glint facing top-right -->
    <rect x="2" y="-2" width="4" height="4" fill="#14141a"/>
    <circle cx="4" cy="-1" r="1.5" fill="#DE2626"/>
    <!-- Shoulders & Red Belt -->
    <ellipse cx="0" cy="4" rx="10" ry="5" fill="#000000"/>
    <rect x="-6" y="3" width="12" height="2" fill="#DE2626"/>
    <!-- Boots in angled combat stance -->
    <rect x="-6" y="8" width="4" height="4" fill="#000000"/>
    <rect x="2" y="8" width="4" height="4" fill="#000000"/>

    <!-- Top-Down Recurve Void Bow Aimed at 45° (Toward Guard) -->
    <g transform="translate(6, -2) rotate(-25)">
      <!-- Bow Limbs -->
      <path d="M-4,-12 Q6,0 -4,12" stroke="#DE2626" stroke-width="2.5" fill="none"/>
      <!-- Bowstring (Pulled back based on draw_amount) -->
      <polyline points="-4,-12 {-4 - draw_amount * 8:.1f},0 -4,12" stroke="#FFFFFF" stroke-width="1" fill="none"/>
      <!-- Nocked Arrow (Present during f: 5-9) -->
""")

    if 5 <= f <= 9:
        arrow_pull_x = -4.0 - draw_amount * 8.0
        spark_r = 1.5 + draw_amount * 1.5
        svg_parts.append(f"""
      <line x1="{arrow_pull_x:.1f}" y1="0" x2="8" y2="0" stroke="#000000" stroke-width="2"/>
      <polygon points="11,0 7,-3 7,3" fill="#FFFFFF"/>
      <!-- Swirling Crimson Aura at Arrowhead -->
      <circle cx="10" cy="0" r="{spark_r:.1f}" fill="#DE2626"/>
      <circle cx="8" cy="0" r="1" fill="#FFFFFF"/>
""")

    svg_parts.append("""
    </g>
  </g>
""")

    # --- TOP-DOWN MUZZLE FLASH SHOCKWAVE RING (f == 10) ---
    if f == 10:
        svg_parts.append("""
  <!-- Top-Down Circular Shockwave on Floor at Launch -->
  <g transform="translate(74, 106)">
    <ellipse cx="0" cy="0" rx="16" ry="8" stroke="#DE2626" stroke-width="2" fill="none"/>
    <ellipse cx="0" cy="0" rx="8" ry="4" fill="#FFFFFF" opacity="0.8"/>
  </g>
""")

    # --- TOP-DOWN ARROW FLIGHT ACROSS DUNGEON FLOOR (f: 11-15) ---
    if 11 <= f <= 15:
        progress = (f - 11) / 4.0
        cur_arrow_x = arrow_start_x + progress * (arrow_hit_x - arrow_start_x)
        cur_arrow_y = arrow_start_y + progress * (arrow_hit_y - arrow_start_y)
        angle_rad = math.atan2(arrow_hit_y - arrow_start_y, arrow_hit_x - arrow_start_x)
        angle_deg = math.degrees(angle_rad)

        svg_parts.append(f"""
  <!-- Top-Down Arrow in High-Speed Flight across Flagstones -->
  <g transform="translate({cur_arrow_x:.1f}, {cur_arrow_y:.1f}) rotate({angle_deg:.1f})">
    <!-- Ground Shadow of Flying Arrow (offset down-right) -->
    <line x1="-18" y1="8" x2="6" y2="8" stroke="#000000" stroke-width="1.5" opacity="0.3"/>
    <!-- Crimson Wake Trail -->
    <line x1="-36" y1="0" x2="-8" y2="0" stroke="#DE2626" stroke-width="2" stroke-dasharray="4,2"/>
    <circle cx="-16" cy="-2" r="1.5" fill="#DE2626"/>
    <circle cx="-24" cy="2" r="1" fill="#FFFFFF"/>
    <!-- Obsidian Arrow Body & Razor White Head -->
    <line x1="-12" y1="0" x2="6" y2="0" stroke="#000000" stroke-width="2.5"/>
    <polygon points="-12,0 -16,-3 -14,0" fill="#DE2626"/>
    <polygon points="-12,0 -16,3 -14,0" fill="#DE2626"/>
    <polygon points="10,0 5,-3 5,3" fill="#FFFFFF"/>
    <circle cx="8" cy="0" r="2" fill="#DE2626"/>
  </g>
""")

    # --- TOP-DOWN DYNAMIC IMPACT RICOCHET SPRAY (f: 16-20) ---
    if 16 <= f <= 20:
        impact_step = f - 16
        ring_rx = 10 + impact_step * 7
        ring_ry = 6 + impact_step * 4
        flash_white = (impact_step == 0)

        svg_parts.append(f"""
  <!-- ==================== TOP-DOWN IMPACT DETONATION ==================== -->
  <g transform="translate({guard_x - 10:.1f}, {guard_y + 4:.1f})">
    <!-- Top-Down Elliptical Shock Ring on Floor -->
    <ellipse cx="0" cy="0" rx="{ring_rx}" ry="{ring_ry}" stroke="#DE2626" stroke-width="2.5" fill="none"/>
    <ellipse cx="0" cy="0" rx="{ring_rx - 4}" ry="{ring_ry - 2}" stroke="#FDE047" stroke-width="1.5" fill="none"/>
""")
        if flash_white:
            svg_parts.append("""    <circle cx="0" cy="0" r="8" fill="#FFFFFF"/>\n""")

        # 120-degree ricochet spark lines spraying back-left toward floor
        for spark_idx, (sx, sy, col) in enumerate([
            (-ring_rx - 4, -8 - impact_step * 2, "#FDE047"),
            (-ring_rx - 8, 4 + impact_step * 2, "#FFFFFF"),
            (-ring_rx - 2, 10 + impact_step * 3, "#DE2626"),
            (-ring_rx - 10, -2, "#FDE047"),
            (-ring_rx - 6, -12, "#FFFFFF")
        ]):
            svg_parts.append(f"""    <line x1="0" y1="0" x2="{sx}" y2="{sy}" stroke="{col}" stroke-width="1.8"/>
    <circle cx="{sx}" cy="{sy}" r="1.5" fill="{col}"/>
""")

        # Snapped bouncing arrow shaft
        svg_parts.append(f"""    <line x1="{-6 - impact_step*3}" y1="{-2 + impact_step*2}" x2="{-16 - impact_step*3}" y2="{-6 + impact_step*2}" stroke="#000000" stroke-width="2"/>
  </g>
""")

    # --- SETTLING DRIFTING PARTICLES (f >= 21) ---
    if f >= 21:
        settle_p = (f - 21) * 2.5
        svg_parts.append(f"""
  <!-- Settling Smoke Motes on Dungeon Floor -->
  <circle cx="{guard_x - 14 - settle_p:.1f}" cy="{guard_y + 8 + settle_p:.1f}" r="1" fill="#DE2626"/>
  <circle cx="{guard_x - 22 - settle_p:.1f}" cy="{guard_y - 2 + settle_p:.1f}" r="1" fill="#FDE047"/>
  <circle cx="{guard_x - 18 - settle_p:.1f}" cy="{guard_y + 14 + settle_p:.1f}" r="1" fill="#64748B"/>
  <!-- Broken Arrow Fragment on Floor -->
  <line x1="{guard_x - 26}" y1="{guard_y + 12}" x2="{guard_x - 34}" y2="{guard_y + 16}" stroke="#000000" stroke-width="1.8"/>
  <polygon points="{guard_x - 34},{guard_y + 16} {guard_x - 37},{guard_y + 14} {guard_x - 36},{guard_y + 18}" fill="#DE2626"/>
""")

    svg_parts.append("</svg>")
    return "".join(svg_parts)


async def render_topdown_scene():
    print("Beginning generation of Top-Down 2D Dungeon Combat animation...")
    frames_dir = REPO_SHOWCASE / "_topdown_frames"
    frames_dir.mkdir(parents=True, exist_ok=True)
    frame_images = []

    async with async_playwright_termux() as p:
        browser = await launch(p, headless=True)
        context = await browser.new_context(device_scale_factor=2)
        page = await context.new_page()

        async def render_svg(svg_str, width, height, out_path, bg="#0C0C14"):
            html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  * {{ margin:0; padding:0; box-sizing:border-box; }}
  body {{ background: {bg}; width: 100vw; height: 100vh; display:flex; align-items:center; justify-content:center; }}
  #stage {{ width:{width}px; height:{height}px; background:{bg}; }}
</style>
</head>
<body>
  <div id="stage">{svg_str}</div>
</body>
</html>"""
            await page.set_content(html)
            await page.wait_for_timeout(40)
            stage = await page.query_selector("#stage")
            await stage.screenshot(path=str(out_path))

        # Render all 24 frames
        for f in range(24):
            svg_content = svg_topdown_dungeon_frame(f)
            frame_path = frames_dir / f"topdown_{f:02d}.png"
            await render_svg(svg_content, 320, 160, frame_path)
            frame_images.append(Image.open(frame_path).convert("RGBA"))
            print(f"Rendered Top-Down Frame: {f:02d}/23")

        # Compile 24-frame Top-Down GIF
        gif_path_repo = REPO_SHOWCASE / "shadow_link_dungeon_combat_topdown_24frames.gif"
        gif_path_tmpl = TMPL_SHOWCASE / "shadow_link_dungeon_combat_topdown_24frames.gif"

        frame_images[0].save(
            gif_path_repo,
            save_all=True,
            append_images=frame_images[1:],
            duration=42,  # ~24 fps
            loop=0
        )
        gif_path_tmpl.write_bytes(gif_path_repo.read_bytes())
        print(f"Compiled 24-frame Top-Down GIF: {gif_path_repo.name} (loop=0, n_frames={len(frame_images)})")

        # -------------------------------------------------------------------
        # Showcase Banner: Top-Down Combat Scene + BEJSON Data Registry Overview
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
  .pane-scene {{
    flex: 1.1; background: #080810; border-right: 2px solid #DE2626;
    display: flex; flex-direction: column; align-items: center; justify-content: space-between; padding: 10px;
  }}
  .pane-data {{
    flex: 0.9; background: #06060C;
    display: flex; flex-direction: column; justify-content: space-between; padding: 10px;
  }}
  .title-label {{ font-size: 11px; font-weight: bold; letter-spacing: 0.5px; color: #DE2626; }}
  .data-card {{
    background: #0E0E18; border: 1px solid #1C1C2C; border-radius: 4px; padding: 6px; width: 100%;
  }}
  .data-title {{ font-size: 9px; font-weight: bold; color: #F59E0B; text-transform: uppercase; }}
  .data-table {{ width: 100%; border-collapse: collapse; font-size: 8.5px; margin-top: 2px; }}
  .data-table th {{ color: #888899; text-align: left; padding: 2px 4px; border-bottom: 1px solid #1F1F30; }}
  .data-table td {{ color: #DDD; padding: 2px 4px; border-bottom: 1px solid #161624; }}
</style>
</head>
<body>
  <div id="stage">
    <div class="header-bar">
      <span style="color:#DE2626; font-weight:bold;">TOP-DOWN 2D DUNGEON COMBAT & BEJSON 105a DATA ENGINE</span>
      <span style="color:#888899;">AUTHENTIC TOP-DOWN PERSPECTIVE · ZERO-SQL DATA REGISTRIES</span>
    </div>
    <div class="split-pane">
      <!-- Left: Top-Down Dungeon Scene Capture -->
      <div class="pane-scene">
        <div style="display:flex; flex-direction:column; align-items:center; gap:2px;">
          <span class="title-label">TOP-DOWN 2D DUNGEON COMBAT (320x160)</span>
          <span style="font-size:8.5px; color:#888888;">ZELDA LINK'S AWAKENING PERSPECTIVE · STONE ROOM · DIAGONAL SHOT</span>
        </div>
        
        <!-- Impact Frame Preview -->
        <div style="width:320px; height:160px; border:1px solid #222230; overflow:hidden;">
          <img src="file://{frames_dir.resolve()}/topdown_16.png" style="width:320px; height:160px;" />
        </div>

        <div style="display:flex; justify-content:space-around; width:100%; font-size:8.5px; background:#12121C; padding:4px; border-radius:3px;">
          <span>CAMERA: <b style="color:#DE2626;">TOP-DOWN 2D</b></span>
          <span>WEAPON: <b style="color:#FFFFFF;">VOID BOW</b></span>
          <span>REACTION: <b style="color:#FDE047;">RICOCHET</b></span>
        </div>
      </div>

      <!-- Right: Companion BEJSON 105a Data Registries -->
      <div class="pane-data">
        <div style="display:flex; flex-direction:column; gap:2px;">
          <span class="title-label" style="color:#FFFFFF;">COMPANION BEJSON 105a REGISTRIES</span>
          <span style="font-size:8.5px; color:#888888;">VERIFIED TWO-TIER BARRIER OF ENTRY</span>
        </div>

        <!-- 1. Combat Animations Data -->
        <div class="data-card">
          <span class="data-title">shadow_link_combat_animations.105a</span>
          <table class="data-table">
            <tr><th>ACTION</th><th>DIR</th><th>ACTIVE</th><th>HITBOX [X,Y,W,H]</th></tr>
            <tr><td style="color:#DE2626;">slash_down</td><td>down</td><td>f1-f2</td><td>[-12, 12, 24, 16]</td></tr>
            <tr><td style="color:#DE2626;">spin_attack</td><td>all</td><td>f3-f10</td><td>[-36, -36, 72, 72]</td></tr>
            <tr><td style="color:#DE2626;">bow_shoot</td><td>diag</td><td>f3</td><td>[16, 0, 8, 8]</td></tr>
          </table>
        </div>

        <!-- 2. Weapons Registry Data -->
        <div class="data-card">
          <span class="data-title">weapons_combat_registry.105a</span>
          <table class="data-table">
            <tr><th>WEAPON</th><th>DMG</th><th>REACH</th><th>BLOCK %</th></tr>
            <tr><td style="color:#FFFFFF;">shadow_blade</td><td>40.0</td><td>28 px</td><td>0.0 (Offense)</td></tr>
            <tr><td style="color:#FFFFFF;">recurve_void_bow</td><td>25.0</td><td>320 px</td><td>0.0 (Ranged)</td></tr>
            <tr><td style="color:#FFFFFF;">obsidian_shield</td><td>15.0</td><td>16 px</td><td>100.0% Absorb</td></tr>
          </table>
        </div>

        <!-- 3. Projectile Impact Dynamics Data -->
        <div class="data-card">
          <span class="data-title">projectile_impact_dynamics.105a</span>
          <table class="data-table">
            <tr><th>SURFACE</th><th>BEHAVIOR</th><th>DMG MULT</th><th>PARTICLES</th></tr>
            <tr><td style="color:#FDE047;">metal_shield</td><td>ricochet</td><td>0.05x</td><td>32 Sparks</td></tr>
            <tr><td style="color:#DE2626;">flesh_organic</td><td>embed/bleed</td><td>1.50x</td><td>24 Droplets</td></tr>
            <tr><td style="color:#A16207;">wood_barrier</td><td>embed/quiver</td><td>0.85x</td><td>14 Splinters</td></tr>
          </table>
        </div>
      </div>
    </div>
  </div>
</body>
</html>"""

        banner_path_repo = REPO_SHOWCASE / "topdown_combat_showcase_640x320.png"
        await page.set_content(showcase_html)
        await page.wait_for_timeout(100)
        stage = await page.query_selector("#stage")
        await stage.screenshot(path=str(banner_path_repo))
        print(f"Rendered Top-Down Combat Showcase Banner: {banner_path_repo.name}")

        # Automatically export raw image and Base64 converted data file
        export_asset_dual(
            dungeon_gif_path_repo,
            dungeon_gif_path_repo.name,
            RAW_SHOWCASE,
            B64_SHOWCASE,
            slug="shadow_link_dungeon_combat_topdown_24frames"
        )
        export_asset_dual(
            banner_path_repo,
            banner_path_repo.name,
            RAW_SHOWCASE,
            B64_SHOWCASE,
            slug="topdown_combat_showcase_640x320"
        )
        print("Exported raw image files and Base64 data files for dungeon scene.")

        await browser.close()

    print("All top-down dungeon combat animations, Base64 data files, and showcase banners generated successfully.")

if __name__ == "__main__":
    asyncio.run(render_topdown_scene())
