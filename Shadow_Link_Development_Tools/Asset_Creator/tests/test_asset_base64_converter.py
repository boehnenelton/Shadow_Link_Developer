#!/usr/bin/env python3
"""
Unit Tests:    test_asset_base64_converter.py
Family:        Gaming_Editors / Asset_Tools
Description:   Tests for Base64 Asset Conversion, dual-section exporting, and BEJSON 105a manifest generation.
Author:        Elton Boehnen · boehnenelton2024@gmail.com · boehnenelton2024.pages.dev · github.com/boehnenelton
License:       PolyForm-Noncommercial-1.0.0
Release_Version: 300
"""

import json
import shutil
import tempfile
import unittest
from pathlib import Path

# Add local lib to sys.path
TEST_DIR = Path(__file__).resolve().parent
REPO_ROOT = TEST_DIR.parent
LIB_DIR = REPO_ROOT / "lib"

import sys
sys.path.insert(0, str(LIB_DIR))
sys.path.insert(0, str(LIB_DIR / "Core"))
sys.path.insert(0, str(LIB_DIR / "Graphics"))
sys.path.insert(0, str(LIB_DIR / "Gaming_Editors"))

from lib_bejson_asset_base64_converter import (
    get_mime_type,
    encode_bytes_to_base64,
    bytes_to_data_uri,
    file_to_data_uri,
    export_asset_dual,
    separate_asset_directories,
    build_sprites_manifest_105a,
)


class TestAssetBase64Converter(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = Path(tempfile.mkdtemp(prefix="test_b64_"))
        self.raw_dir = self.tmp_dir / "raw_images"
        self.b64_dir = self.tmp_dir / "base64_data"

    def tearDown(self):
        shutil.rmtree(self.tmp_dir, ignore_errors=True)

    def test_mime_type_resolution(self):
        self.assertEqual(get_mime_type("sprite.png"), "image/png")
        self.assertEqual(get_mime_type("vector.svg"), "image/svg+xml")
        self.assertEqual(get_mime_type("anim.gif"), "image/gif")
        self.assertEqual(get_mime_type("photo.jpg"), "image/jpeg")
        self.assertEqual(get_mime_type(Path("test.png")), "image/png")

    def test_bytes_to_data_uri(self):
        sample = b"<svg></svg>"
        uri = bytes_to_data_uri(sample, "image/svg+xml")
        self.assertTrue(uri.startswith("data:image/svg+xml;base64,"))
        b64_part = uri.split(",")[1]
        self.assertEqual(encode_bytes_to_base64(sample), b64_part)

    def test_export_asset_dual_from_bytes(self):
        png_bytes = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"
        res = export_asset_dual(
            png_bytes,
            "test_sprite.png",
            self.raw_dir,
            self.b64_dir,
            slug="test_sprite",
            metadata={"category": "test"},
        )
        # Check raw image file
        raw_file = self.raw_dir / "test_sprite.png"
        self.assertTrue(raw_file.is_file())
        self.assertEqual(raw_file.read_bytes(), png_bytes)

        # Check Base64 data file
        b64_txt_file = self.b64_dir / "test_sprite.png.b64.txt"
        self.assertTrue(b64_txt_file.is_file())
        self.assertTrue(b64_txt_file.read_text().startswith("data:image/png;base64,"))

        # Check raw Base64 file
        b64_raw_file = self.b64_dir / "test_sprite.png.b64"
        self.assertTrue(b64_raw_file.is_file())
        self.assertFalse(b64_raw_file.read_text().startswith("data:"))

        # Check metadata JSON
        meta_file = self.b64_dir / "test_sprite.png.meta.json"
        self.assertTrue(meta_file.is_file())
        meta = json.loads(meta_file.read_text())
        self.assertEqual(meta["slug"], "test_sprite")
        self.assertEqual(meta["category"], "test")

    def test_build_sprites_manifest_105a(self):
        assets = [
            {
                "slug": "shadow_link_bow",
                "data_uri": "data:image/png;base64,ABCDEF123456",
                "frame_width": 32,
                "frame_height": 32,
                "total_frames": 16,
            }
        ]
        out_manifest = self.tmp_dir / "sprites_manifest.105a.bejson"
        doc = build_sprites_manifest_105a(assets, out_manifest)

        self.assertEqual(doc["Format"], "BEJSON")
        self.assertEqual(doc["Format_Version"], "105a")
        self.assertEqual(doc["Schema_Version"], "2.0.0-105")
        self.assertEqual(len(doc["Values"]), 1)
        row = doc["Values"][0]
        # Check that row length equals fields count
        self.assertEqual(len(row), len(doc["Fields"]) + 1)
        self.assertEqual(row[3], "shadow_link_bow")
        self.assertEqual(row[10], "data:image/png;base64,ABCDEF123456")

    def test_separate_asset_directories(self):
        src_dir = self.tmp_dir / "src_assets"
        src_dir.mkdir()
        (src_dir / "a.png").write_bytes(b"image_a")
        (src_dir / "b.svg").write_text("<svg>b</svg>", encoding="utf-8")

        items = separate_asset_directories(src_dir, self.raw_dir, self.b64_dir, "test_set")
        self.assertEqual(len(items), 2)
        self.assertTrue((self.raw_dir / "test_set" / "a.png").exists())
        self.assertTrue((self.b64_dir / "test_set" / "a.png.b64.txt").exists())
        self.assertTrue((self.raw_dir / "test_set" / "b.svg").exists())
        self.assertTrue((self.b64_dir / "test_set" / "b.svg.b64.txt").exists())


if __name__ == "__main__":
    unittest.main()
