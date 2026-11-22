#!/usr/bin/env python3
# ==============================================================================
# Asset Manager Unit Tests | Verification of Core Scanning, Diffing & Import
# Version 1.0.0 | Date Created: 2026-11-22
# Author: Elton Boehnen · boehnenelton2024@gmail.com · github.com/boehnenelton
# License: PolyForm Noncommercial License 1.0.0 (PolyForm-Noncommercial-1.0.0)
# RELATIONAL_ID: TEST_ASSET_MANAGER_CORE_V100
# ==============================================================================

import os
import sys
import json
import shutil
import tempfile
import unittest

TEST_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(TEST_DIR, ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from lib.asset_inspector_core import (
    compute_file_sha256,
    load_config,
    save_config,
    scan_game_assets,
    scan_source_assets,
    compare_assets,
    inject_sprite_manifest_record,
    import_asset_to_game
)


class TestAssetManagerCore(unittest.TestCase):

    def setUp(self):
        self.test_dir = tempfile.mkdtemp(prefix="test_asset_mgr_")

    def tearDown(self):
        if os.path.isdir(self.test_dir):
            shutil.rmtree(self.test_dir)

    def test_compute_sha256(self):
        sample_file = os.path.join(self.test_dir, "sample.txt")
        with open(sample_file, "w", encoding="utf-8") as f:
            f.write("hello shadow link")
        sha = compute_file_sha256(sample_file)
        self.assertTrue(len(sha) == 64)
        self.assertIsInstance(sha, str)

    def test_config_lifecycle(self):
        custom_cfg_file = os.path.join(self.test_dir, "custom_config.json")
        data = {
            "game_root_path": "/fake/game",
            "asset_source_path": "/fake/source",
            "server_port": 5999
        }
        saved = save_config(data, custom_cfg_file)
        self.assertTrue(saved)
        loaded = load_config(custom_cfg_file)
        self.assertEqual(loaded["server_port"], 5999)
        self.assertEqual(loaded["game_root_path"], "/fake/game")

    def test_compare_assets_logic(self):
        source_items = [
            {
                "file_name": "spr_new.png",
                "base_name": "spr_new",
                "extension": ".png",
                "sha256": "hash_a",
                "modified_timestamp": 2000,
                "modified_iso": "2026-11-22T08:00:00",
                "has_base64_file": True
            },
            {
                "file_name": "spr_identical.png",
                "base_name": "spr_identical",
                "extension": ".png",
                "sha256": "hash_b",
                "modified_timestamp": 2000,
                "modified_iso": "2026-11-22T08:00:00",
                "has_base64_file": False
            },
            {
                "file_name": "spr_updated.png",
                "base_name": "spr_updated",
                "extension": ".png",
                "sha256": "hash_c_new",
                "modified_timestamp": 3000,
                "modified_iso": "2026-11-22T09:00:00",
                "has_base64_file": True
            }
        ]

        game_items = [
            {
                "file_name": "spr_identical.png",
                "base_name": "spr_identical",
                "sha256": "hash_b",
                "modified_timestamp": 2000,
                "modified_iso": "2026-11-22T08:00:00",
                "has_base64_data_uri": True
            },
            {
                "file_name": "spr_updated.png",
                "base_name": "spr_updated",
                "sha256": "hash_c_old",
                "modified_timestamp": 1000,
                "modified_iso": "2026-11-22T07:00:00",
                "has_base64_data_uri": False
            }
        ]

        diff = compare_assets(source_items, game_items)
        self.assertEqual(len(diff), 3)

        diff_by_name = {d["file_name"]: d for d in diff}
        self.assertEqual(diff_by_name["spr_new.png"]["status"], "NEW")
        self.assertEqual(diff_by_name["spr_identical.png"]["status"], "IDENTICAL")
        self.assertEqual(diff_by_name["spr_updated.png"]["status"], "NEWER_IN_SOURCE")

    def test_inject_sprite_manifest_record(self):
        manifest_file = os.path.join(self.test_dir, "sprites_manifest.105a.bejson")
        initial_manifest = {
            "Format": "BEJSON",
            "Format_Version": "105a",
            "Schema_Version": "2.0.0-105",
            "Fields": [
                {"name": "spr_uuid", "type": "string"},
                {"name": "spr_slug_code", "type": "string"},
                {"name": "spr_image_source_data_uri", "type": "string"},
                {"name": "spr_created_utc_timestamp", "type": "string"}
            ],
            "Values": []
        }
        with open(manifest_file, "w", encoding="utf-8") as f:
            json.dump(initial_manifest, f)

        record = {
            "spr_slug_code": "spr_test_hero",
            "spr_image_source_data_uri": "data:image/png;base64,mockdata"
        }
        res = inject_sprite_manifest_record(manifest_file, record, backup=False)
        self.assertTrue(res)

        with open(manifest_file, "r", encoding="utf-8") as f:
            updated = json.load(f)

        self.assertEqual(len(updated["Values"]), 1)
        self.assertEqual(updated["Values"][0][1], "spr_test_hero")
        self.assertEqual(updated["Values"][0][2], "data:image/png;base64,mockdata")


if __name__ == "__main__":
    unittest.main()
