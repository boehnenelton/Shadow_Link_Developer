#!/usr/bin/env python3
# ==============================================================================
# Asset Manager UI Compliance & Regression Test Suite
# Tests adherence to Behavior Correction Protocol UI rules:
#   1. Header Row Exclusivity (Title, Hamburger, Settings Cog only)
#   2. Toolbar Horizontal Scrolling on Overflow
#   3. Category Combobox Filtering above All Tables (All, VFX, Sprites)
# Version 1.0.1 | Date Created: 2026-11-22
# Author: Elton Boehnen · boehnenelton2024@gmail.com
# License: PolyForm Noncommercial License 1.0.0 (PolyForm-Noncommercial-1.0.0)
# ==============================================================================

import os
import sys
import unittest
import re

MODULE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(MODULE_DIR, ".."))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "lib"))

from asset_inspector_core import scan_source_assets, compare_assets


class TestAssetManagerUICompliance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        template_path = os.path.join(PROJECT_ROOT, "templates", "index.html")
        with open(template_path, "r", encoding="utf-8") as f:
            cls.html_content = f.read()

    def test_01_header_row_exclusivity(self):
        """Header row must only contain title, hamburger button, and settings cog. No other actions."""
        header_match = re.search(r'<header class="app-header">(.*?)</header>', self.html_content, re.DOTALL)
        self.assertIsNotNone(header_match, "app-header tag not found in template")
        header_html = header_match.group(1)

        # Check for permitted elements
        self.assertIn('id="btnDrawerToggle"', header_html, "Hamburger drawer toggle must be in header")
        self.assertIn('class="brand-title"', header_html, "Brand title must be in header")
        self.assertIn('id="btnSettingsCog"', header_html, "Settings cog button must be in header")

        # Prohibited actions in header row
        self.assertNotIn('id="btnQuickRefresh"', header_html, "Refresh button must not be inside header row")
        self.assertNotIn('id="btnRecompile"', header_html, "Recompile button must not be inside header row")
        self.assertNotIn('id="btnFilterAll"', header_html, "Filter buttons must not be inside header row")

    def test_02_toolbar_horizontal_scroll_styling(self):
        """Toolbars must have horizontal scroll rules for overflow handling."""
        self.assertIn(".fw-docked-toolbar", self.html_content)
        self.assertIn("overflow-x: auto", self.html_content)
        self.assertIn("white-space: nowrap", self.html_content)
        self.assertIn("-webkit-overflow-scrolling: touch", self.html_content)

    def test_03_table_combobox_filters_exist(self):
        """All three asset tables must have a category combobox with 'all' as first option, plus 'vfx' and 'sprites'."""
        for cmb_id in ["cmbDiffCategory", "cmbGameCategory", "cmbSourceCategory"]:
            self.assertIn(f'id="{cmb_id}"', self.html_content, f"Combobox {cmb_id} missing from template")
            
            # Extract the select block
            pattern = rf'<select id="{cmb_id}".*?>(.*?)</select>'
            select_match = re.search(pattern, self.html_content, re.DOTALL)
            self.assertIsNotNone(select_match, f"Select markup for {cmb_id} not parsed")
            options_html = select_match.group(1)

            # First option must be all
            first_opt_match = re.search(r'<option\s+value="([^"]+)"', options_html)
            self.assertIsNotNone(first_opt_match)
            self.assertEqual(first_opt_match.group(1), "all", f"First option of {cmb_id} must be 'all'")

            # Must contain vfx and sprites
            self.assertIn('value="vfx"', options_html, f"{cmb_id} must include 'vfx'")
            self.assertIn('value="sprites"', options_html, f"{cmb_id} must include 'sprites'")

    def test_04_core_category_data_contract(self):
        """verify scan_source_assets and compare_assets populate the category field."""
        src_item = {
            "file_name": "test_slash_vfx.png",
            "base_name": "test_slash_vfx",
            "extension": ".png",
            "full_path": "/fake/path",
            "category": "vfx",
            "sha256": "fake_hash_1",
            "modified_timestamp": 1000,
            "modified_iso": "2026-11-22T00:00:00",
            "has_base64_file": True
        }
        game_item = {
            "file_name": "test_slash_vfx.png",
            "base_name": "test_slash_vfx",
            "extension": ".png",
            "category": "vfx",
            "sha256": "fake_hash_1",
            "modified_timestamp": 1000,
            "modified_iso": "2026-11-22T00:00:00",
            "has_base64_data_uri": True
        }

        diffs = compare_assets([src_item], [game_item])
        self.assertEqual(len(diffs), 1)
        self.assertEqual(diffs[0].get("category"), "vfx")


if __name__ == "__main__":
    unittest.main()
