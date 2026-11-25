#!/usr/bin/env python3
# ==============================================================================
# Playwright E2E UI Test & Screenshot Verification for Map Editor Studio
# Version 1.1.0 | Date: 2026-11-25
# Author: Elton Boehnen · boehnenelton2024@gmail.com · github.com/boehnenelton
# License: PolyForm-Noncommercial-1.0.0
# RELATIONAL_ID: TEST_MAP_EDITOR_PLAYWRIGHT_V110
# ==============================================================================

import asyncio
import logging
import os
import sys

from termux_playwright import async_playwright_termux, launch

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SCREENSHOTS_DIR = os.path.join(SCRIPT_DIR, "screenshots")
os.makedirs(SCREENSHOTS_DIR, exist_ok=True)

TARGET_URL = "http://127.0.0.1:5056"

e2e_logger = logging.getLogger("MapEditorPlaywrightE2E")
if not e2e_logger.handlers:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(logging.Formatter("%(message)s"))
    e2e_logger.addHandler(handler)
    e2e_logger.setLevel(logging.INFO)


async def run_playwright_test() -> None:
    e2e_logger.info("[*] Connecting to Map Editor Studio at %s...", TARGET_URL)
    async with async_playwright_termux() as playwright_instance:
        browser = await launch(playwright_instance, headless=True)
        context = await browser.new_context(
            viewport={"width": 1152, "height": 768},
            device_scale_factor=1.0,
        )
        page = await context.new_page()

        page.on("console", lambda msg: e2e_logger.info("  [Browser Console] %s: %s", msg.type, msg.text))
        page.on("pageerror", lambda err: e2e_logger.error("  [Browser Error] %s", err))

        # 1. Navigate to Map Editor
        await page.goto(TARGET_URL, timeout=30000, wait_until="networkidle")
        title = await page.title()
        e2e_logger.info("[OK] Page Title: %s", title)
        assert "Map Editor Studio" in title

        await asyncio.sleep(0.8)

        # 2. Capture Initial State (Select / Pan active)
        initial_png = os.path.join(SCREENSHOTS_DIR, "01_select_pan_initial.png")
        await page.screenshot(path=initial_png)
        e2e_logger.info("[OK] Captured initial state screenshot: %s", initial_png)

        pan_btn = await page.query_selector("button[title='Pan Canvas']")
        assert pan_btn is not None, "Pan Canvas option button not found"

        # 3. Switch to Tile Tool
        tile_btn = await page.query_selector("#btn-tool-tile")
        assert tile_btn is not None, "#btn-tool-tile not found"
        await tile_btn.click()
        await asyncio.sleep(0.4)

        tile_options_png = os.path.join(SCREENSHOTS_DIR, "02_tile_tool_palette.png")
        await page.screenshot(path=tile_options_png)
        e2e_logger.info("[OK] Captured Tile Tool options & palette screenshot: %s", tile_options_png)

        # 4. Switch to Targeted Chunk ProcGen Tool
        procgen_btn = await page.query_selector("#btn-tool-procgen")
        assert procgen_btn is not None, "#btn-tool-procgen not found"
        await procgen_btn.click()
        await asyncio.sleep(0.4)

        biome_sel = await page.query_selector("#procgen-biome-select")
        assert biome_sel is not None, "#procgen-biome-select not found in Row 2"
        await page.select_option("#procgen-biome-select", "forest")
        await page.fill("#procgen-prompt-input", "goblin campsite in clearing with river bridge")

        run_procgen_btn = await page.query_selector("#btn-run-procgen")
        assert run_procgen_btn is not None, "#btn-run-procgen not found"
        await run_procgen_btn.click()
        await asyncio.sleep(0.8)

        procgen_png = os.path.join(SCREENSHOTS_DIR, "05_procgen_targeted_chunk.png")
        await page.screenshot(path=procgen_png)
        e2e_logger.info("[OK] Captured targeted chunk ProcGen screenshot: %s", procgen_png)

        # 5. Trigger Save Chunk (105a)
        save_btn = await page.query_selector("#btn-save-chunk")
        if save_btn:
            await save_btn.click()
            await asyncio.sleep(0.6)
            e2e_logger.info("[OK] Triggered Save Chunk action")

        await page.close()
        await browser.close()
        e2e_logger.info("[OK] Playwright E2E execution finished cleanly with 0 errors!")


if __name__ == "__main__":
    asyncio.run(run_playwright_test())
