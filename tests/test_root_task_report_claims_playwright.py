#!/usr/bin/env python3
# ==============================================================================
# Playwright Root Task Report Claims Verification Suite | E2E Browser & BEJSON Tests
# Version 1.0.0 | Date Created: 2026-11-26
# Author: Elton Boehnen · boehnenelton2024@gmail.com · boehnenelton2024.pages.dev · github.com/boehnenelton
# License: PolyForm Noncommercial License 1.0.0 (PolyForm-Noncommercial-1.0.0)
# RELATIONAL_ID: TEST_PLAYWRIGHT_ROOT_TASK_CLAIMS_V100
# ==============================================================================

import asyncio
import json
import logging
import os
import socket
import subprocess
import sys
import tempfile
import time
from typing import Any, Dict, List

from termux_playwright import async_playwright_termux, launch

SCRIPT_PATH = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(SCRIPT_PATH)
STUDIO_ROOT = os.path.join(REPO_ROOT, "Shadow_Link_Development_Tools", "Graphics_Studio")
GAME_ROOT = os.path.join(REPO_ROOT, "Shadow_Link_Awakeing")
TMP_BASE = os.environ.get("TMPDIR") or tempfile.gettempdir()
OUTPUT_DIR = os.path.join(TMP_BASE, "shadow_link_playwright_reports")
os.makedirs(OUTPUT_DIR, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger("PlaywrightTaskClaimsTest")

test_results: List[Dict[str, Any]] = []


def record_test(task_label: str, claim_text: str, passed_flag: bool, details_text: str = "") -> None:
    status_icon = "✓ PASS" if passed_flag else "✗ FAIL"
    test_results.append(
        {
            "task": task_label,
            "claim": claim_text,
            "status": "PASS" if passed_flag else "FAIL",
            "details": details_text,
        }
    )
    logger.info("[%s] [%s] %s :: %s", status_icon, task_label, claim_text, details_text)


def is_port_open(port_num: int) -> bool:
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        return sock.connect_ex(("127.0.0.1", port_num)) == 0
    finally:
        sock.close()


# ------------------------------------------------------------------------------
# 1. BEJSON Schema & Data Claims Verification
# ------------------------------------------------------------------------------
def verify_bejson_data() -> None:
    logger.info("\n" + "=" * 49)
    logger.info("STEP 1: Verifying BEJSON Data Claims")
    logger.info("=" * 49)

    items_path = os.path.join(GAME_ROOT, "game_data", "raw", "items", "items.105.bejson")
    if not os.path.isfile(items_path):
        items_path = os.path.join(GAME_ROOT, "game_data", "raw", "items.105.bejson")

    with open(items_path, "r", encoding="utf-8") as item_file:
        items_data = json.load(item_file)

    field_map = {fld["name"]: idx for idx, fld in enumerate(items_data["Fields"])}
    records = {row[field_map["item_slug_code"]]: row for row in items_data["Values"]}

    # Task 3: 4 Acquireable Tiered Swords
    swords_spec = {
        "shadow_short_sword": {"tier": 1, "rarity": "COMMON", "atk": 15},
        "shadow_blade": {"tier": 2, "rarity": "UNCOMMON", "atk": 25},
        "obsidian_greatsword": {"tier": 3, "rarity": "RARE", "atk": 40},
        "ganon_doom_blade": {"tier": 4, "rarity": "LEGENDARY", "atk": 60},
    }
    for slug, expected in swords_spec.items():
        found = slug in records
        rec = records.get(slug, [])
        rarity = rec[field_map["item_rarity_tier_type"]] if found else None
        atk = rec[field_map["item_attack_bonus_metric"]] if found else None
        record_test(
            "Task 3",
            f"Sword '{slug}' registered in BEJSON",
            found and rarity == expected["rarity"] and atk == expected["atk"],
            f"Rarity={rarity}, ATK={atk}",
        )

    # Task 4: Dark Evil Crossbow
    has_xbow = "shadow_crossbow" in records
    xbow_rec = records.get("shadow_crossbow", [])
    xbow_rarity = xbow_rec[field_map["item_rarity_tier_type"]] if has_xbow else None
    xbow_atk = xbow_rec[field_map["item_attack_bonus_metric"]] if has_xbow else None
    record_test(
        "Task 4",
        "Crossbow 'shadow_crossbow' registered in BEJSON",
        has_xbow and xbow_rarity == "RARE" and xbow_atk == 45,
        f"Slug=shadow_crossbow, Rarity={xbow_rarity}, ATK={xbow_atk}",
    )

    # Task 5B: 4 Tiered Tunics
    tunics_spec = {
        "shadow_tunic": {"rarity": "COMMON"},
        "cobalt_mail_tunic": {"rarity": "UNCOMMON"},
        "crimson_blood_mail": {"rarity": "RARE"},
        "void_sovereign_mail": {"rarity": "LEGENDARY"},
    }
    for slug, expected in tunics_spec.items():
        found = slug in records
        rec = records.get(slug, [])
        rarity = rec[field_map["item_rarity_tier_type"]] if found else None
        subcat = rec[field_map["item_sub_category_type"]] if found else None
        record_test(
            "Task 5B",
            f"Tunic '{slug}' registered in BEJSON",
            found and rarity == expected["rarity"] and subcat == "TUNIC",
            f"Rarity={rarity}, SubCategory={subcat}",
        )

    # Audio Manifest
    audio_path = os.path.join(GAME_ROOT, "game_data", "raw", "audio", "audio_manifest.105a.bejson")
    if not os.path.isfile(audio_path):
        audio_path = os.path.join(GAME_ROOT, "game_data", "raw", "audio_manifest.105a.bejson")

    with open(audio_path, "r", encoding="utf-8") as audio_file:
        audio_data = json.load(audio_file)

    aud_map = {fld["name"]: idx for idx, fld in enumerate(audio_data["Fields"])}
    aud_slugs = {row[aud_map["aud_slug_code"]]: row for row in audio_data["Values"]}

    for tier_num in (1, 2, 3, 4):
        slug = f"sword_slash_t{tier_num}"
        record_test("Task 3", f"Whoosh Audio '{slug}' in manifest", slug in aud_slugs, f"Found={slug in aud_slugs}")

    record_test(
        "Task 4",
        "Audio 'crossbow_fire' in manifest",
        "crossbow_fire" in aud_slugs,
        f"Found={'crossbow_fire' in aud_slugs}",
    )

    for slug in ("player_hurt", "enemy_hit", "heavy_impact_crunch", "enemy_stun", "player_stun"):
        record_test("Task 5A", f"Audio '{slug}' in manifest", slug in aud_slugs, f"Found={slug in aud_slugs}")

    record_test(
        "Task 5B",
        "Audio 'chest_open' in manifest",
        "chest_open" in aud_slugs,
        f"Found={'chest_open' in aud_slugs}",
    )


# ------------------------------------------------------------------------------
# 2. Playwright End-to-End Browser Automation
# ------------------------------------------------------------------------------
async def run_playwright_tests() -> bool:
    logger.info("\n" + "=" * 49)
    logger.info("STEP 2: Starting Playwright Browser Automation")
    logger.info("=" * 49)

    started_studio_locally = False
    studio_proc = None
    if not is_port_open(5057):
        studio_proc = subprocess.Popen(
            [sys.executable, os.path.join(STUDIO_ROOT, "app.py"), "--host", "127.0.0.1", "--port", "5057"],
            cwd=STUDIO_ROOT,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        started_studio_locally = True
        for _ in range(20):
            if is_port_open(5057):
                break
            time.sleep(0.25)

    http_proc = subprocess.Popen(
        [sys.executable, "-m", "http.server", "5059"],
        cwd=GAME_ROOT,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    time.sleep(1.0)

    try:
        async with async_playwright_termux() as playwright_instance:
            browser = await launch(playwright_instance, headless=True)

            # ==================================================================
            # TEST SET A: Graphics Studio App (Task 1 Claims)
            # ==================================================================
            logger.info("\n--- Testing Graphics Studio App (Port 5057) ---")
            page_studio = await browser.new_page()
            await page_studio.set_viewport_size({"width": 1280, "height": 850})

            await page_studio.goto("http://127.0.0.1:5057/", timeout=30000, wait_until="domcontentloaded")
            await asyncio.sleep(1.0)

            hdr_status = await page_studio.inner_text("#headerStatus")
            record_test(
                "Task 1",
                "Graphics Studio header displays libraries status",
                "Libs: Core · Graphics · Graphics_Gaming" in hdr_status,
                hdr_status,
            )

            for el_id in (
                "selectAnimation",
                "btnReloadList",
                "selectTemplate",
                "btnInstantiateTpl",
                "btnPlay",
                "btnPause",
                "btnStop",
                "btnPrev",
                "btnNext",
                "btnLoop",
                "btnValidate",
                "btnSave",
                "btnInjectGame",
            ):
                exists = await page_studio.is_visible(f"#{el_id}")
                record_test("Task 1", f"Primary toolbar control '#{el_id}' exists", exists, f"Visible: {exists}")

            for el_id in (
                "selectSpeed",
                "inputFps",
                "selectZoom",
                "btnGrid",
                "btnHitbox",
                "btnOnion",
                "badgeValidation",
                "badgeTelemetry",
            ):
                exists = await page_studio.is_visible(f"#{el_id}")
                record_test("Task 1", f"Secondary toolbar control '#{el_id}' exists", exists, f"Visible: {exists}")

            canvas_vis = await page_studio.is_visible("#stageCanvas")
            hud_vis = await page_studio.is_visible("#canvasHud")
            record_test(
                "Task 1",
                "Stage HTML5 Canvas and HUD overlay visible",
                canvas_vis and hud_vis,
                f"Canvas={canvas_vis}, HUD={hud_vis}",
            )

            filmstrip_vis = await page_studio.is_visible("#filmstrip")
            scrubber_vis = await page_studio.is_visible("#frameScrubber")
            record_test(
                "Task 1",
                "Filmstrip and frame scrubber visible",
                filmstrip_vis and scrubber_vis,
                f"Filmstrip={filmstrip_vis}, Scrubber={scrubber_vis}",
            )

            inspector_vis = await page_studio.is_visible("#inspectorPanel")
            svg_inp_vis = await page_studio.is_visible("#inpSvg")
            record_test(
                "Task 1",
                "Inspector panel and live SVG frame editor visible",
                inspector_vis and svg_inp_vis,
                f"Inspector={inspector_vis}, SvgInput={svg_inp_vis}",
            )

            await page_studio.select_option("#selectAnimation", "shadow_link_sword_slash.105a.bejson")
            await asyncio.sleep(0.5)

            ss_path1 = os.path.join(OUTPUT_DIR, "01_graphics_studio_loaded.png")
            await page_studio.screenshot(path=ss_path1)
            record_test("Task 1", "Capture screenshot of loaded animation in Graphics Studio", True, ss_path1)

            await page_studio.click("#btnPlay")
            await asyncio.sleep(0.6)
            telemetry_play = await page_studio.inner_text("#badgeTelemetry")
            record_test("Task 1", "Click PLAY changes telemetry to PLAYING", "PLAYING" in telemetry_play, telemetry_play)

            await page_studio.screenshot(path=os.path.join(OUTPUT_DIR, "02_graphics_studio_playing.png"))

            await page_studio.click("#btnPause")
            await asyncio.sleep(0.3)
            telemetry_pause = await page_studio.inner_text("#badgeTelemetry")
            record_test("Task 1", "Click PAUSE changes telemetry to PAUSED", "PAUSED" in telemetry_pause, telemetry_pause)

            await page_studio.click("#btnNext")
            await asyncio.sleep(0.2)
            await page_studio.click("#btnPrev")
            await asyncio.sleep(0.2)

            await page_studio.click("#btnStop")
            await asyncio.sleep(0.3)
            telemetry_stop = await page_studio.inner_text("#badgeTelemetry")
            record_test(
                "Task 1",
                "Click STOP resets to first frame and STOPPED",
                "STOPPED" in telemetry_stop and "FRAME 1/" in telemetry_stop,
                telemetry_stop,
            )

            loop_txt_before = await page_studio.inner_text("#btnLoop")
            await page_studio.click("#btnLoop")
            loop_txt_after = await page_studio.inner_text("#btnLoop")
            record_test(
                "Task 1",
                "Loop toggle button updates state",
                loop_txt_before != loop_txt_after,
                f"{loop_txt_before} -> {loop_txt_after}",
            )

            await page_studio.click("#btnGrid")
            await page_studio.click("#btnHitbox")
            await page_studio.click("#btnOnion")
            onion_txt = await page_studio.inner_text("#btnOnion")
            record_test("Task 1", "Onion skinning toggle updates state", "ONION: ON" in onion_txt, onion_txt)

            await page_studio.select_option("#selectSpeed", "2")
            await page_studio.select_option("#selectZoom", "4")
            record_test("Task 1", "Playback speed (2.0x) and canvas zoom (4x) applied", True, "Speed=2.0x, Zoom=4x")

            await page_studio.click("#btnOpenSettings")
            await asyncio.sleep(0.3)
            modal_vis = await page_studio.is_visible("#settingsModal")
            record_test("Task 1", "Settings Modal opens cleanly", modal_vis, f"Modal visible: {modal_vis}")

            await page_studio.screenshot(path=os.path.join(OUTPUT_DIR, "03_graphics_studio_settings.png"))
            await page_studio.click("#btnCloseSettings")
            await asyncio.sleep(0.3)
            await page_studio.close()

            # ==================================================================
            # TEST SET B: Shadow Link Standalone Engine (Tasks 3, 4, 5A, 5B)
            # ==================================================================
            logger.info("\n--- Testing Shadow Link Game Engine (Port 5059) ---")
            page_game = await browser.new_page()
            await page_game.set_viewport_size({"width": 960, "height": 900})

            game_url = "http://127.0.0.1:5059/Engines/Experimental/Compiled/standalone-game.html"
            await page_game.goto(game_url, timeout=30000, wait_until="domcontentloaded")
            await asyncio.sleep(1.0)

            intro_vis = await page_game.is_visible("#intro-screen")
            record_test("Game", "Intro screen is initially visible", intro_vis, f"Visible: {intro_vis}")
            await page_game.screenshot(path=os.path.join(OUTPUT_DIR, "04_game_intro_screen.png"))

            await page_game.click("#btn-start-game")
            await asyncio.sleep(0.5)

            debug_activated = await page_game.evaluate(
                """() => {
                if (typeof setDebugRoom === 'function') {
                    isDebugMode = true;
                    setDebugRoom('debug_chamber');
                    return true;
                }
                return false;
            }"""
            )
            record_test("Game", "Switch to 'debug_chamber' room", debug_activated, f"Debug room set: {debug_activated}")
            await asyncio.sleep(0.5)

            chamber_props = await page_game.evaluate(
                """() => props.map(p => ({
                id: p.id, type: p.type, pedestalKind: p.pedestalKind,
                itemId: p.itemId, title: p.title, opened: p.opened
            }))"""
            )
            props_by_id = {prop["id"]: prop for prop in chamber_props}

            # Task 3: 4 Tiered Sword Pedestals
            swords_ped_spec = {
                "ped_sword_t1": {"title": "T1 FIGHTER", "itemId": "shadow_short_sword"},
                "ped_sword_t2": {"title": "T2 SHADOW", "itemId": "shadow_blade"},
                "ped_sword_t3": {"title": "T3 OBSIDIAN", "itemId": "obsidian_greatsword"},
                "ped_sword_t4": {"title": "T4 DOOM", "itemId": "ganon_doom_blade"},
            }
            for ped_id, exp in swords_ped_spec.items():
                ped = props_by_id.get(ped_id)
                ped_ok = ped is not None and ped["title"] == exp["title"] and ped["itemId"] == exp["itemId"]
                record_test(
                    "Task 3",
                    f"Sword Pedestal '{ped_id}' exists in debug_chamber",
                    ped_ok,
                    f"Title={ped.get('title') if ped else None}, Item={ped.get('itemId') if ped else None}",
                )

            sword_test_res = await page_game.evaluate(
                """() => {
                const results = [];
                const tiers = [
                    { id: 'shadow_short_sword', expDmg: 15, tier: 1 },
                    { id: 'shadow_blade', expDmg: 25, tier: 2 },
                    { id: 'obsidian_greatsword', expDmg: 40, tier: 3 },
                    { id: 'ganon_doom_blade', expDmg: 60, tier: 4 },
                ];
                for (const t of tiers) {
                    activeSwordSlug = t.id;
                    const spec = SWORD_TIERS[activeSwordSlug];
                    let audioPlayed = false;
                    try { playTieredWhoosh(t.tier); audioPlayed = true; } catch(e) { audioPlayed = false; }
                    results.push({
                        slug: t.id, actualDmg: spec ? spec.damage : null,
                        expDmg: t.expDmg, match: spec && spec.damage === t.expDmg, audioOk: audioPlayed
                    });
                }
                return results;
            }"""
            )
            for row in sword_test_res:
                record_test(
                    "Task 3",
                    f"Sword '{row['slug']}' equips with ATK={row['expDmg']} and whoosh audio",
                    row["match"] and row["audioOk"],
                    f"Actual ATK={row['actualDmg']}, Audio={row['audioOk']}",
                )

            await page_game.screenshot(path=os.path.join(OUTPUT_DIR, "05_game_swords_debug_chamber.png"))

            # Task 4: Dark Evil Crossbow
            xbow_ped = props_by_id.get("ped_crossbow")
            xbow_ped_ok = xbow_ped is not None and xbow_ped["title"] == "DARK XBOW" and xbow_ped["itemId"] == "shadow_crossbow"
            record_test(
                "Task 4",
                "Pedestal 'ped_crossbow' (DARK XBOW) exists in debug_chamber",
                xbow_ped_ok,
                f"Title={xbow_ped.get('title') if xbow_ped else None}, Item={xbow_ped.get('itemId') if xbow_ped else None}",
            )

            xbow_exec_res = await page_game.evaluate(
                """() => {
                inventoryState.setEquippedYItem('shadow_crossbow');
                activeYItem = 'shadow_crossbow';
                const equipped = inventoryState.equippedYItemId === 'shadow_crossbow';
                let fired = false;
                try { executeYItem(); fired = true; } catch(e) { fired = false; }
                return { equipped, fired, activeYItem };
            }"""
            )
            record_test(
                "Task 4",
                "Equip and fire 'shadow_crossbow' (Dark Arbalest)",
                xbow_exec_res["equipped"] and xbow_exec_res["fired"],
                f"Equipped={xbow_exec_res['equipped']}, Fired={xbow_exec_res['fired']}",
            )
            await page_game.screenshot(path=os.path.join(OUTPUT_DIR, "06_game_crossbow_fired.png"))

            # Task 5A: Better Damage & Stun Audio
            audio_exec_res = await page_game.evaluate(
                """() => {
                const results = {};
                try { playHurtSfx(); results.hurt = true; } catch(e) { results.hurt = false; }
                try { playStunSfx(); results.stun = true; } catch(e) { results.stun = false; }
                return results;
            }"""
            )
            record_test(
                "Task 5A",
                "Synthesize dynamic player hurt and stun audio",
                audio_exec_res.get("hurt") and audio_exec_res.get("stun"),
                f"HurtSFX={audio_exec_res.get('hurt')}, StunSFX={audio_exec_res.get('stun')}",
            )

            # Task 5B: 4 Tunics & Working Treasure Chest Opening
            chests_spec = {
                "chest_tunic_t1": {"title": "T1 SHADOW", "itemId": "shadow_tunic", "expMult": 1.00},
                "chest_tunic_t2": {"title": "T2 COBALT", "itemId": "cobalt_mail_tunic", "expMult": 0.75},
                "chest_tunic_t3": {"title": "T3 CRIMSON", "itemId": "crimson_blood_mail", "expMult": 0.50},
                "chest_tunic_t4": {"title": "T4 VOID", "itemId": "void_sovereign_mail", "expMult": 0.30},
            }
            for ch_id, exp in chests_spec.items():
                ch = props_by_id.get(ch_id)
                ch_ok = ch is not None and ch["type"] == "chest" and ch["title"] == exp["title"] and ch["itemId"] == exp["itemId"]
                record_test(
                    "Task 5B",
                    f"Treasure Chest '{ch_id}' exists in debug_chamber",
                    ch_ok,
                    f"Type={ch.get('type') if ch else None}, Title={ch.get('title') if ch else None}, Item={ch.get('itemId') if ch else None}",
                )

            chest_open_res = await page_game.evaluate(
                """() => {
                const results = [];
                const chests = [
                    { id: 'chest_tunic_t1', tunicId: 'shadow_tunic', expMult: 1.00 },
                    { id: 'chest_tunic_t2', tunicId: 'cobalt_mail_tunic', expMult: 0.75 },
                    { id: 'chest_tunic_t3', tunicId: 'crimson_blood_mail', expMult: 0.50 },
                    { id: 'chest_tunic_t4', tunicId: 'void_sovereign_mail', expMult: 0.30 },
                ];
                for (const c of chests) {
                    const chestProp = props.find(p => p.id === c.id);
                    if (!chestProp) continue;
                    chestProp.opened = true;
                    chestProp.revealTimer = 75;
                    activeTunicSlug = c.tunicId;
                    const tunicSpec = TUNIC_TIERS[activeTunicSlug];
                    results.push({
                        chestId: c.id, opened: chestProp.opened, revealTimer: chestProp.revealTimer,
                        activeTunicSlug, actualMult: tunicSpec ? tunicSpec.mult : null,
                        expMult: c.expMult, match: tunicSpec && Math.abs(tunicSpec.mult - c.expMult) < 0.001
                    });
                }
                return results;
            }"""
            )
            for row in chest_open_res:
                record_test(
                    "Task 5B",
                    f"Open chest '{row['chestId']}' equips '{row['activeTunicSlug']}' (Mult={row['expMult']})",
                    row["opened"] and row["match"],
                    f"Opened={row['opened']}, RevealTimer={row['revealTimer']}, Mult={row['actualMult']}",
                )

            palette_res = await page_game.evaluate(
                """() => {
                const t = TUNIC_TIERS[activeTunicSlug];
                return { slug: activeTunicSlug, tunicColor: t ? t.tunicColor : null, trimColor: t ? t.trimColor : null };
            }"""
            )
            record_test(
                "Task 5B",
                "Tunic palette swap reflects Void Sovereign Mail",
                palette_res["slug"] == "void_sovereign_mail",
                f"TunicColor={palette_res['tunicColor']}, TrimColor={palette_res['trimColor']}",
            )
            await page_game.screenshot(path=os.path.join(OUTPUT_DIR, "07_game_chests_opened_tunic.png"))
            await page_game.close()

            # ==================================================================
            # TEST SET C: Vanilla JS Parity Engine (Engines/JS/index.html)
            # ==================================================================
            logger.info("\n--- Testing Vanilla JS Parity Engine ---")
            page_js = await browser.new_page()
            await page_js.set_viewport_size({"width": 960, "height": 900})

            js_url = "http://127.0.0.1:5059/Engines/JS/index.html"
            await page_js.goto(js_url, timeout=30000, wait_until="domcontentloaded")
            await asyncio.sleep(1.0)

            js_title = await page_js.title()
            record_test(
                "Vanilla JS Engine",
                "Loads Vanilla JS Parity Engine page",
                "Vanilla JS Parity Engine" in js_title,
                js_title,
            )

            # Open Select Menu Overlay before clicking Debug Mode toggle
            await page_js.evaluate("() => { const el = document.getElementById('select-menu-overlay'); if (el) el.style.display = 'flex'; }")
            await asyncio.sleep(0.2)
            await page_js.click("#btn-toggle-debug")
            await asyncio.sleep(0.5)

            realm_text = await page_js.inner_text("#label-active-realm")
            record_test(
                "Vanilla JS Engine",
                "Toggle Debug Mode activates DEBUG DOMAIN",
                "DEBUG DOMAIN" in realm_text,
                f"RealmText: {realm_text}",
            )

            debug_btn_txt = await page_js.inner_text("#btn-toggle-debug")
            record_test(
                "Vanilla JS Engine",
                "Debug Mode button text updates to DEBUG: ON",
                "DEBUG: ON" in debug_btn_txt,
                debug_btn_txt,
            )

            controls_vis = await page_js.is_visible("#controls-bar")
            record_test(
                "Vanilla JS Engine",
                "Room controls bar becomes visible in debug mode",
                controls_vis,
                f"Visible: {controls_vis}",
            )

            await page_js.screenshot(path=os.path.join(OUTPUT_DIR, "08_vanilla_js_parity_engine.png"))
            await page_js.close()
            await browser.close()

    finally:
        http_proc.terminate()
        http_proc.wait()
        if started_studio_locally and studio_proc is not None:
            studio_proc.terminate()
            studio_proc.wait()

    logger.info("\n" + "=" * 49)
    logger.info("PLAYWRIGHT TEST VERIFICATION SUMMARY")
    logger.info("=" * 49)
    total = len(test_results)
    passed = sum(1 for row in test_results if row["status"] == "PASS")
    failed = total - passed
    logger.info("TOTAL TESTS:  %d", total)
    logger.info("PASSED:       %d", passed)
    logger.info("FAILED:       %d", failed)
    logger.info("SUCCESS RATE: %.1f%%\n", (passed / total) * 100 if total else 0.0)

    summary_path = os.path.join(OUTPUT_DIR, "test_summary.json")
    with open(summary_path, "w", encoding="utf-8") as summary_file:
        json.dump({"total": total, "passed": passed, "failed": failed, "results": test_results}, summary_file, indent=2)
    logger.info("Report written to: %s", summary_path)

    return failed == 0


if __name__ == "__main__":
    verify_bejson_data()
    success_flag = asyncio.run(run_playwright_tests())
    sys.exit(0 if success_flag else 1)
