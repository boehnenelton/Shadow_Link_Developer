# Shadow Link Developer Suite

Developer tooling ecosystem and level authoring suite for the **Shadow Link** / **Sword Slasher RPG** game engine, powered by BEJSON 105a schemas, `AI_Core` multi-provider dispatch, and BEHTML dual-toolbar web studios.

## Table of Contents

- [Architectural Isolation Principle](#architectural-isolation-principle)
- [Developer Tools Suite](#developer-tools-suite)
- [Quickstart Guide](#quickstart-guide)
- [Targeted-Chunk Procedural Generation CLI](#targeted-chunk-procedural-generation-cli)
- [Testing & Verification](#testing--verification)
- [Standards & Licensing](#standards--licensing)

---

## Architectural Isolation Principle

This repository maintains two decoupled project trees with independent lifecycles and self-contained library bundles:

```text
Shadow_Link_Developer/
├── README.md                        # Master repository overview
├── Shadow_Link_Development_Tools/   # Primary Developer Tools Suite
│   ├── lib/
│   │   └── AI_Core/                 # Shared BEJSON 105 Multi-AI Gateway & REST client
│   ├── Asset_Creator/               # Sprite generator & combat registries
│   ├── Asset_Manager/               # Asset sync studio & diff analyzer (Port 5055)
│   └── Map_Editor/                  # Dual-toolbar BEHTML map editor & ProcGen studio (Port 5056)
└── Shadow_Link_Awakeing/            # Isolated Game Runtime Project
```

> [!IMPORTANT]
> Both child directories maintain individual project trackers and self-contained `./lib/` bundles (`Core`, `Gaming_Editors`, `Graphics`, `Standards`, `AI_Core`).

---

## Developer Tools Suite

| Subsystem | Port / Interface | Description | Status |
|---|---|---|---|
| [`Map_Editor`](./Shadow_Link_Development_Tools/Map_Editor/README.md) | `5056` + `procgen_cli.py` | Dual-toolbar BEHTML canvas editor for map chunk loading, tile painting, targeted-chunk procedural biome synthesis, `AI_Core` prompt generation, and BEJSON 105a validation | **Active (v1.1.0 PKG 101)** |
| [`Asset_Manager`](./Shadow_Link_Development_Tools/Asset_Manager/README.md) | `5055` | Flask asset inventory manager, dropzone diff analyzer, and Base64 sidecar synchronizer | **Active** |
| [`Asset_Creator`](./Shadow_Link_Development_Tools/Asset_Creator/README.md) | CLI | Procedural combat dynamics, archery impact generators, and topdown dungeon scene export suite | **Active** |
| [`lib/AI_Core`](./Shadow_Link_Development_Tools/lib/AI_Core/README.md) | Python Library | Zero-dependency REST gateway (`Gemini_Rest_Client`, `JITKeyHandler`, `KeyRotator`, `Resolve_Model_Identifier`) | **Active (v2.0.1)** |

---

## Quickstart Guide

### 1. Launch Map Editor Studio
```bash
cd Shadow_Link_Development_Tools/Map_Editor
./run.sh --start
```
Starts the background server on `http://127.0.0.1:5056`, copies the URL to the system clipboard, and opens Chrome.

### 2. Launch Asset Manager Studio
```bash
cd Shadow_Link_Development_Tools/Asset_Manager
./run.sh --start
```
Starts the background server on `http://127.0.0.1:5055`.

---

## Targeted-Chunk Procedural Generation CLI

Test and run procedural or `AI_Core`-driven chunk synthesis directly from the terminal using the 49-column CLI utility:

```bash
cd Shadow_Link_Development_Tools/Map_Editor

# List all 10 biome presets (Format 104 & 105 WorldBiome catalog)
python3 procgen_cli.py --list-biomes

# List all 20 tile assets and ASCII preview glyphs
python3 procgen_cli.py --list-tiles

# Dry-run organic forest cluster & scatter generation on a targeted chunk
python3 procgen_cli.py --generate --level overworld_grid -x 0 -y 0 --biome forest --seed 777 --preview --dry-run

# Dry-run 4-5 Cellular Automata cavern generation
python3 procgen_cli.py --generate --level shadow_cave -x 1 -y 2 --biome cave --seed 404 --preview --dry-run

# Run AI_Core natural-language prompt synthesis and save validated 105a chunk
python3 procgen_cli.py --level overworld_grid -x 3 -y 3 \
  --prompt "goblin campsite in a forest clearing with central fire torches, crates, and a river bridge" \
  --seed 1337 --preview --save
```

---

## Testing & Verification

```bash
# Map Editor Core, Procedural Generator, and REST API unit test suite (6/6 tests)
python3 -m unittest Shadow_Link_Development_Tools/Map_Editor/tests/test_map_editor_core.py -v

# Playwright headless Chromium E2E UI verification & screenshot capture
python3 Shadow_Link_Development_Tools/Map_Editor/tests/test_playwright_e2e.py
```

---

## Standards & Licensing

- **Data Format**: BOEHNEN ELTON JSON (`BEJSON` 105a / 104a)
- **Author**: Elton Boehnen · boehnenelton2024@gmail.com · [boehnenelton2024.pages.dev](https://boehnenelton2024.pages.dev) · [github.com/boehnenelton](https://github.com/boehnenelton)
- **License**: PolyForm Noncommercial License 1.0.0 (`PolyForm-Noncommercial-1.0.0`)
