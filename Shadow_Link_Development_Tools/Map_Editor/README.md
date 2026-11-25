# Map Editor Studio · BEHTML Dual-Toolbar & Procedural Synthesis Studio

Map and level chunk authoring studio for the **Shadow Link** / **Sword Slasher RPG** ecosystem (`v1.1.0 · PKG 101`). Built on the BEHTML dual-toolbar spatial layout with an interactive 2D HTML5 canvas, targeted-chunk procedural biome synthesis, `AI_Core` natural-language prompt generation, a standalone 49-column CLI testing utility (`procgen_cli.py`), and BEJSON 105a validation via `Core` and `Gaming_Editors`.

## Table of Contents

- [Spatial Dual-Toolbar Architecture](#spatial-dual-toolbar-architecture)
- [Core Features & Capabilities](#core-features--capabilities)
- [Targeted-Chunk Procedural & AI_Core Synthesis](#targeted-chunk-procedural--ai_core-synthesis)
- [Standalone CLI Testing Tool (`procgen_cli.py`)](#standalone-cli-testing-tool-procgen_clipy)
- [Visual Interface Tour](#visual-interface-tour)
- [REST API Specification](#rest-api-specification)
- [Lifecycle & Testing Commands](#lifecycle--testing-commands)
- [Attribution & License](#attribution--license)

---

## Spatial Dual-Toolbar Architecture

```text
+-----------------------------------------------------------------------------------------+
| ROW 0: Menubar [Ry=32px] (File / Edit / View / Layer)                                   |
+-----------------------------------------------------------------------------------------+
| ROW 1: Top Toolbar - Primary Tools [Ry=32px]                                            |
| [Select/Pan] | Level:[▼] Chunk:[▼][New] | [Tile Tool] | [⚡ ProcGen] | Layer:[▼] | [Save]|
+-----------------------------------------------------------------------------------------+
| ROW 2: Bottom Toolbar - Context-Sensitive Dynamic Tool Options [Ry=32px]                |
|   Select/Pan : [Pan Canvas] [Inspect Cell] [Box Region]                                 |
|   Tile Tool  : [1x1] [2x2] [3x3] [Flood Fill] [Eraser] | Graphic Palette: [■][■][■]...  |
|   ⚡ ProcGen  : [Auto][Organic][Cave][BSP][AI_Core] | Biome:[▼] Seed:[#] AI:[...] [Gen] |
+-----------------------------------------------------------------------------------------+
| WORKSPACE: Interactive 2D Canvas Stage                                                  |
|   - 16x16 quantized tile matrix with smooth pan & zoom (50% - 600%)                     |
|   - Multi-layer rendering: Ground Terrain, Decor Overlay, Fringe Canopy, Collision      |
|   - Semi-transparent crimson collision bitmask overlay                                  |
|   - Spatial HUD: Active chunk, cursor coordinates, layer, brush, tile ID, solid flag    |
+-----------------------------------------------------------------------------------------+
```

---

## Core Features & Capabilities

1. **Map Data Loader Combo**:
   - Discovers and loads game levels (`Shadow Cave`, `Overworld 8x8 Sector Grid`, `Debug Chamber`) from `levels.105.bejson`.
   - Lists existing chunk matrices from both game data and local `exports/`, or initializes blank 16x16 chunks.
2. **Dynamic Tool Options**:
   - **Select / Pan**: Viewport panning, cell coordinate inspection, and bounding box selection.
   - **Tile Tool**: `1x1 Pencil`, `2x2 Block`, `3x3 Stamp`, `Flood Fill`, and `Eraser`.
   - **20-Tile Graphic Asset Palette**: Covers cavern, dungeon, forest, village, mountain, and desert biomes (`dark_tile`, `stone_floor`, `stone_wall`, `cavern_water`, `mossy_rock`, `dungeon_grate`, `wooden_crate`, `spike_trap`, `torch_sconce`, `fringe_canopy`, `grass_tile`, `tall_grass`, `dirt_path`, `sand_tile`, `obsidian_tile`, `forest_bush`, `apple_tree`, `obsidian_pillar`, `desert_cactus`, `wild_flower`).
3. **Targeted-Chunk Procedural & `AI_Core` Generator (`⚡ ProcGen`)**:
   - Synthesizes terrain, decor, fringe, and synchronized collision bitmasks strictly onto the active targeted chunk in-memory.
   - Pushes prior chunk state onto the Undo stack (`Ctrl+Z`) so procedural passes can be inspected, hand-painted over, or reverted before saving.
4. **Core Validation & Atomic Write**:
   - Serializes chunk matrices into canonical `BEJSON 105a` (`TileChunkMatrix`) documents with explicit `field_uuid` headers and column-0 `record_uuid`.
   - Enforces `validate_bejson` (`lib_bejson_Core_bejson_validator.py`) and `validate_gaming_editors_barrier` (`lib_bejson_Gaming_Editors_validator.py`).

---

## Targeted-Chunk Procedural & `AI_Core` Synthesis

Implemented in [`lib/map_editor_procgen.py`](./lib/map_editor_procgen.py), supporting 10 biome presets (`forest`, `dark_grass`, `dark_woods`, `village`, `mountains`, `cave`, `subterranean_cave`, `castle`, `sanctuary_obsidian`, `desert_sand`) across four synthesis modes:

| Algorithm Mode | Description |
|---|---|
| `organic_cluster` | 2D bilinear value-noise cluster blobs + stochastic object scatter + meandering trail carver modeled after the classic `biomes.bejson` cluster/scatter specification |
| `cellular_cave` | 4-5 Cellular Automata cavern generator with central chamber reachability, cardinal doorway carving, and subterranean water/stalagmite pools |
| `bsp_rooms` | Binary Space Partitioning room and L-corridor carver with corner torches, obsidian pillars, floor grates, crates, and spike traps |
| `ai_prompt` | Dispatches structured JSON generation via bundled [`lib/AI_Core`](./lib/AI_Core/README.md) (`Gemini_Rest_Client`, `JITKeyHandler`, `Resolve_Model_Identifier`) with a deterministic semantic spatial synthesizer fallback |

---

## Standalone CLI Testing Tool (`procgen_cli.py`)

[`procgen_cli.py`](./procgen_cli.py) provides a 49-column terminal interface with persistent target context locking (`config/procgen_target_state.105a.bejson`) and ASCII chunk previews:

```bash
# Display author attribution and license
python3 procgen_cli.py --about

# List all 10 biome presets and default algorithms
python3 procgen_cli.py --list-biomes

# List all 20 tile definitions with ASCII glyphs and collision flags
python3 procgen_cli.py --list-tiles

# Lock a persistent target chunk context
python3 procgen_cli.py --set-target --level overworld_grid -x 0 -y 0 --biome forest

# Generate and preview an organic forest chunk in-memory (dry-run)
python3 procgen_cli.py --generate --seed 777 --preview --dry-run

# Generate a cellular cavern chunk on shadow_cave [1, 2]
python3 procgen_cli.py --generate --level shadow_cave -x 1 -y 2 --biome cave --seed 404 --preview --dry-run

# Synthesize a chunk from an AI_Core natural-language prompt and save to exports/
python3 procgen_cli.py --level overworld_grid -x 3 -y 3 \
  --prompt "goblin campsite in a forest clearing with central fire torches, crates, and a river bridge" \
  --seed 1337 --preview --save
```

---

## Visual Interface Tour

### 1. Select / Pan Mode & Map Loader Combos
![Select / Pan Initial State](./tests/screenshots/01_select_pan_initial.png)

### 2. Tile Tool & 20-Tile Graphic Asset Palette
![Tile Tool Options & Palette](./tests/screenshots/02_tile_tool_palette.png)

### 3. Interactive Canvas Painting & Collision Bitmask Overlay
![Painted Canvas](./tests/screenshots/03_painted_tiles.png)

### 4. Targeted-Chunk `⚡ ProcGen` & `AI_Core` Synthesis
![Targeted Chunk ProcGen](./tests/screenshots/05_procgen_targeted_chunk.png)

---

## REST API Specification

| Endpoint | Method | Description |
|---|---|---|
| `/api/status` | `GET` | Health check, path status, level/chunk/tile counts |
| `/api/config` | `GET`, `POST` | Retrieve or update server runtime configuration |
| `/api/levels` | `GET` | List available game levels from `levels.105.bejson` |
| `/api/chunks` | `GET` | List available chunk files across game data and `exports/` |
| `/api/chunk` | `GET` | Load and unpack a specific chunk's 2D layer matrices |
| `/api/chunk/new` | `POST` | Initialize a new blank 16x16 chunk matrix |
| `/api/chunk/generate` | `POST` | Synthesize procedural or `AI_Core` layers onto the targeted chunk |
| `/api/chunk/save` | `POST` | Validate via Core validator and atomically save chunk (`105a`) |
| `/api/chunk/validate` | `POST` | Direct schema validation report using Core validator |
| `/api/tiles` | `GET` | Catalog of 20 tile assets, colors, patterns, and collision flags |
| `/api/biomes` | `GET` | Catalog of 10 biome presets and procedural cluster/scatter rules |

---

## Lifecycle & Testing Commands

```bash
# Start background server on port 5056
./run.sh --start

# Check server status
./run.sh --status

# Stop background server
./run.sh --stop

# Run unit & Core validator test suite (6/6 tests)
python3 -m unittest tests/test_map_editor_core.py -v

# Run Playwright E2E UI verification
python3 tests/test_playwright_e2e.py
```

---

## Attribution & License

- **Author**: Elton Boehnen · boehnenelton2024@gmail.com · [boehnenelton2024.pages.dev](https://boehnenelton2024.pages.dev) · [github.com/boehnenelton](https://github.com/boehnenelton)
- **License**: PolyForm Noncommercial License 1.0.0 (`PolyForm-Noncommercial-1.0.0`)
