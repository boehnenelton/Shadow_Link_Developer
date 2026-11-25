#!/usr/bin/env python3
# ==============================================================================
# Map Editor Studio Test Suite | BEJSON 105 & Core Validator Verification
# Version 1.0.0 | Date: 2026-11-25
# Author: Elton Boehnen · boehnenelton2024@gmail.com · github.com/boehnenelton
# License: PolyForm-Noncommercial-1.0.0
# RELATIONAL_ID: TEST_MAP_EDITOR_CORE_V100
# ==============================================================================

import os
import sys
import unittest
import json
import tempfile
import shutil

TEST_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(TEST_DIR, ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from lib.map_editor_core import (
    load_config,
    save_config,
    load_game_levels,
    list_chunk_files,
    load_chunk_data,
    create_blank_chunk,
    save_chunk_data,
    load_tile_assets,
    resolve_doc_field_map
)
from lib.Core.lib_bejson_Core_bejson_validator import validate_bejson
from lib.Core.lib_bejson_Core_bejson_core import bejson_core_get_field_map, bejson_core_atomic_write
from app import app


class TestMapEditorCoreAndValidators(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.mkdtemp(prefix="map_editor_test_")
        self.test_client = app.test_client()

    def tearDown(self):
        shutil.rmtree(self.tmp_dir, ignore_errors=True)

    def test_01_blank_chunk_creation_and_core_validation(self):
        """Test creating a blank chunk and validating against Core validator."""
        chunk = create_blank_chunk(
            lvl_slug_code="shadow_cave",
            coord_x=0,
            coord_y=0,
            width=16,
            height=16
        )
        self.assertEqual(chunk["chk_width_tiles_count"], 16)
        self.assertEqual(chunk["chk_height_tiles_count"], 16)
        self.assertEqual(len(chunk["ground_matrix"]), 16)
        self.assertEqual(len(chunk["ground_matrix"][0]), 16)

        # Save and validate with Core validator
        export_path = os.path.join(self.tmp_dir, "test_chunk.105a.bejson")
        saved_path, val_res = save_chunk_data(chunk, export_path)

        self.assertTrue(os.path.isfile(saved_path))
        self.assertTrue(val_res.valid, f"Validation errors: {val_res.errors}")
        self.assertEqual(val_res.errors, [])

    def test_02_field_map_cache_and_atomic_persistence(self):
        """Verify Core O(1) field map derivation and round-trip read."""
        chunk = create_blank_chunk(lvl_slug_code="overworld_grid", coord_x=1, coord_y=2)
        export_path = os.path.join(self.tmp_dir, "ow_chunk.105a.bejson")
        save_chunk_data(chunk, export_path)

        with open(export_path, "r", encoding="utf-8") as f:
            doc = json.load(f)

        # Validate with Core field map derivation
        field_map = resolve_doc_field_map(doc)
        self.assertIn("record_uuid", field_map)
        self.assertIn("chk_lvl_slug_code", field_map)
        self.assertIn("chk_ground_layer_matrix_json", field_map)

        # Load back via core loader
        loaded = load_chunk_data(export_path)
        self.assertEqual(loaded["chk_lvl_slug_code"], "overworld_grid")
        self.assertEqual(loaded["chk_grid_coord_x_index"], 1)
        self.assertEqual(loaded["chk_grid_coord_y_index"], 2)
        self.assertTrue(loaded["is_valid"])

    def test_03_levels_and_tiles_loading(self):
        """Verify levels and tiles discovery."""
        levels = load_game_levels()
        self.assertGreaterEqual(len(levels), 1)
        slugs = [l["lvl_slug_code"] for l in levels]
        self.assertIn("shadow_cave", slugs)

        tiles = load_tile_assets()
        self.assertGreaterEqual(len(tiles), 5)
        tile_ids = [t["tile_id"] for t in tiles]
        self.assertIn(0, tile_ids)
        self.assertIn(1, tile_ids)
        self.assertIn(2, tile_ids)

    def test_04_flask_api_endpoints(self):
        """Verify all Flask REST endpoints."""
        # 1. Status
        res = self.test_client.get("/api/status")
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data["service"], "Map Editor Studio")

        # 2. Levels
        res = self.test_client.get("/api/levels")
        self.assertEqual(res.status_code, 200)
        self.assertTrue(res.get_json()["success"])

        # 3. Tiles
        res = self.test_client.get("/api/tiles")
        self.assertEqual(res.status_code, 200)
        self.assertTrue(res.get_json()["success"])

        # 4. New Chunk
        res = self.test_client.post("/api/chunk/new", json={"lvl_slug_code": "debug_chamber"})
        self.assertEqual(res.status_code, 200)
        chunk_data = res.get_json()["chunk"]
        self.assertEqual(chunk_data["chk_lvl_slug_code"], "debug_chamber")

        # 5. Save Chunk
        res = self.test_client.post("/api/chunk/save", json={"chunk": chunk_data})
        self.assertEqual(res.status_code, 200)
        save_resp = res.get_json()
        self.assertTrue(save_resp["success"])
        self.assertTrue(save_resp["validation_valid"])

        # 6. Validate Chunk
        res = self.test_client.post("/api/chunk/validate", json={"chunk": chunk_data})
        self.assertEqual(res.status_code, 200)
        self.assertTrue(res.get_json()["success"])


if __name__ == "__main__":
    unittest.main()
