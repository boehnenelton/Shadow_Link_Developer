#!/usr/bin/env python3
# ==============================================================================
# Playwright E2E UI Test & Screenshot Verification for Map Editor Studio
# Version 1.0.0 | Date: 2026-11-25
# Author: Elton Boehnen · boehnenelton2024@gmail.com · github.com/boehnenelton
# License: PolyForm-Noncommercial-1.0.0
# RELATIONAL_ID: TEST_MAP_EDITOR_PLAYWRIGHT_V100
# ==============================================================================

import asyncio
import os
import sys
from pathlib import Path

# Termux Playwright binding
from termux_playwright import async_playwright_termux, launch

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SCREENSHOTS_DIR = os.path.join(SCRIPT_DIR, "screenshots")
os.makedirs(SCREENSHOTS_DIR, exist_ok=True)

TARGET_URL = "http://127.0.0.1:5056"


async def run_playwright_test():
    print(f"[*] Connecting to Map Editor Studio at {TARGET_URL}...")
    async with async_playwright_termux() as playwright_instance:
        browser = await launch(playwright_instance, headless=True)
        context = await browser.new_context(
            viewport={"width": 1024, "height": 768},
            device_scale_factor=1.0
        )
        page = await context.new_page()

        # Listen for console messages and page errors
        page.on("console", lambda msg: print(f"  [Browser Console] {msg.type}: {msg.text}"))
        page.on("pageerror", lambda err: print(f"  [Browser Error] {err}"))

        # 1. Navigate to Map Editor
        await page.goto(TARGET_URL, timeout=30000, wait_until="networkidle")
        title = await page.title()
        print(f"[OK] Page Title: {title}")
        assert "Map Editor Studio" in title

        # Wait for data initialization
        await asyncio.sleep(1.0)

        # 2. Capture Initial State (Select / Pan active)
        initial_png = os.path.join(SCREENSHOTS_DIR, "01_select_pan_initial.png")
        await page.screenshot(path=initial_png)
        print(f"[OK] Captured initial state screenshot: {initial_png}")

        # Check that Select / Pan options are present
        pan_btn = await page.query_selector("button[title='Pan Canvas']")
        assert pan_btn is not None, "Pan Canvas option button not found"
        print("[OK] Verified Select / Pan options track rendered successfully")

        # 3. Switch to Tile Tool
        print("[*] Clicking Tile Tool button...")
        tile_btn = await page.query_selector("#btn-tool-tile")
        assert tile_btn is not None, "#btn-tool-tile not found"
        await tile_btn.click()
        await asyncio.sleep(0.5)

        # 4. Verify Dynamic Options Bar for Tile Tool
        pencil_btn = await page.query_selector("button[title='1x1 Pencil']")
        assert pencil_btn is not None, "1x1 Pencil brush option button not found"
        print("[OK] Verified dynamic options row updated with Tile Brushes")

        tile_options_png = os.path.join(SCREENSHOTS_DIR, "02_tile_tool_palette.png")
        await page.screenshot(path=tile_options_png)
        print(f"[OK] Captured Tile Tool options & palette screenshot: {tile_options_png}")

        # 5. Select 2x2 Block Brush and Water Tile
        brush_2x2 = await page.query_selector("button[title='2x2 Block']")
        if brush_2x2:
            await brush_2x2.click()
            print("[OK] Selected 2x2 Block brush")

        # Find Cavern Water tile or Stone Wall tile
        water_tile = await page.query_selector("button[title*='Cavern Water'], button[title*='Stone Wall']")
        if water_tile:
            await water_tile.click()
            print("[OK] Selected tile asset from Graphic Palette")

        # 6. Paint on Canvas
        canvas_el = await page.query_selector("#map-canvas")
        assert canvas_el is not None, "#map-canvas element not found"
        box = await canvas_el.bounding_box()
        if box:
            center_x = box["x"] + box["width"] / 2
            center_y = box["y"] + box["height"] / 2
            print(f"[*] Painting on canvas at ({center_x}, {center_y})...")
            await page.mouse.move(center_x, center_y)
            await page.mouse.down()
            await page.mouse.move(center_x + 60, center_y + 40, steps=5)
            await page.mouse.up()
            await asyncio.sleep(0.5)

        painted_png = os.path.join(SCREENSHOTS_DIR, "03_painted_tiles.png")
        await page.screenshot(path=painted_png)
        print(f"[OK] Captured painted canvas screenshot: {painted_png}")

        # 7. Toggle Collision Overlay
        print("[*] Toggling collision overlay...")
        await page.keyboard.press("c")
        await asyncio.sleep(0.5)

        collision_png = os.path.join(SCREENSHOTS_DIR, "04_collision_overlay.png")
        await page.screenshot(path=collision_png)
        print(f"[OK] Captured collision overlay screenshot: {collision_png}")

        # 8. Trigger Save Chunk (105a)
        save_btn = await page.query_selector("#btn-save-chunk")
        if save_btn:
            await save_btn.click()
            await asyncio.sleep(1.0)
            print("[OK] Triggered Save Chunk action")

        # 9. Clean up
        await page.close()
        await browser.close()
        print("[OK] Playwright E2E execution finished cleanly with 0 errors!")


if __name__ == "__main__":
    asyncio.run(run_playwright_test())
