# Map Editor Studio · BEHTML Dual-Toolbar Editor

## Overview
**Map Editor Studio** is a dedicated map and level chunk editing platform designed for the **Shadow Link** / **Sword Slasher RPG** ecosystem. It features an interactive HTML5 2D canvas, dual-toolbar spatial layout adhering to [`BEHTML_Canvas.html`](file:///storage/emulated/0/Admin/Resources/Templates/BEHTML/BEHTML_Canvas.html), and strict BEJSON 105a integrity validation via the Core and Gaming_Editors libraries.

---

## Spatial Dual-Toolbar Architecture

```text
+---------------------------------------------------------------------------------+
| ROW 0: Windows-Style Menubar [Ry=32px] (File / Edit / View / Layer)             |
+---------------------------------------------------------------------------------+
| ROW 1: Top Toolbar - Primary Tools [Ry=32px]                                    |
| [Select / Pan] | Level: [▼] | Chunk: [▼] [New] | [Tile Tool] | Layer: [▼] | [+] |
+---------------------------------------------------------------------------------+
| ROW 2: Bottom Toolbar - Dynamic Tool Options [Ry=32px]                         |
|   Under Select/Pan: [Pan Canvas] [Inspect Cell] [Box Region]                    |
|   Under Tile Tool : [1x1] [2x2] [3x3] [Fill] [Eraser] | Palette: [■][■][■]...   |
+---------------------------------------------------------------------------------+
| WORKSPACE: Interactive 2D Canvas Stage                                          |
|   - 16x16 / 32x32 quantized tile matrix with smooth pan & zoom                  |
|   - Real-time brush painting & flood fill                                       |
|   - Semi-transparent crimson collision bitmask overlay                          |
|   - Spatial HUD: Coordinates, active tile ID, solid flag, and zoom              |
+---------------------------------------------------------------------------------+
```

---

## Features

1. **Map Data Loader Combo**:
   - Dynamically discovers and loads levels (`Shadow Cave`, `Overworld Grid`, `Debug Chamber`) from `levels.105.bejson`.
   - Enumerates chunk matrices (`cave_chunk_0_0.105.bejson`, local exports, or generates new blank chunks).
2. **Dynamic Tool Options**:
   - **Select / Pan**: Viewport panning, individual cell inspection, and bounding box selection.
   - **Tile Tool**: Switch between `1x1 Pencil`, `2x2 Block`, `3x3 Stamp`, `Flood Fill`, and `Eraser`.
   - **Graphic Palette**: Pick directly from registered tile assets (Dark Floor, Stone Paver, Stone Wall, Cavern Water, Mossy Rock, Iron Grate, Wooden Crate, Spike Trap, Wall Torch, Stalactite) with live color swatches and data URIs.
3. **Multi-Layer Support**:
   - `Ground Terrain`: Base floor matrices.
   - `Collision Bitmask`: Solid wall/hazard boundaries rendered with semi-transparent crimson crosshatching.
   - `Decor Overlay`: Crates, torches, and decorative objects.
   - `Fringe Canopy`: Ceilings, stalactites, and upper canopy overlays.
4. **Core Validation & Atomic Write**:
   - Serializes chunk matrices into canonical `BEJSON 105a` documents.
   - Enforces unique `field_uuid` on every field definition and column-0 `record_uuid`.
   - Verifies integrity via `lib_bejson_Core_bejson_validator.py` (`validate_bejson`).
   - Persists safely using `bejson_core_atomic_write`.

---

## REST API Specification

| Endpoint | Method | Description |
|---|---|---|
| `/api/status` | `GET` | Health check, path status, level/chunk/tile counts |
| `/api/config` | `GET`, `POST` | Retrieve or update server runtime configuration |
| `/api/levels` | `GET` | List available game levels |
| `/api/chunks` | `GET` | List available chunk files across game and exports |
| `/api/chunk` | `GET` | Load and parse a specific chunk's 2D matrices |
| `/api/chunk/new` | `POST` | Create a new blank chunk matrix for a level |
| `/api/chunk/save` | `POST` | Validate via Core validator and save chunk matrix |
| `/api/chunk/validate` | `POST` | Direct schema validation report using Core validator |
| `/api/tiles` | `GET` | Catalog of tile assets, colors, and data URIs |

---

## Verification & Screenshots

The application includes full unit and end-to-end test suites:

- **Unit & Core Validator Suite**: `tests/test_map_editor_core.py` (4/4 passing)
- **Playwright E2E UI Suite**: `tests/test_playwright_e2e.py` (0 errors)

Visual screenshots captured during automated test runs:
- [`01_select_pan_initial.png`](file:///storage/emulated/0/Admin/Dev/Repos/Shadow_Link_Developer/Shadow_Link_Development_Tools/Map_Editor/tests/screenshots/01_select_pan_initial.png): Initial Select / Pan tool state and combo boxes.
- [`02_tile_tool_palette.png`](file:///storage/emulated/0/Admin/Dev/Repos/Shadow_Link_Developer/Shadow_Link_Development_Tools/Map_Editor/tests/screenshots/02_tile_tool_palette.png): Dynamic bottom toolbar options with brush modes and tile graphic palette.
- [`03_painted_tiles.png`](file:///storage/emulated/0/Admin/Dev/Repos/Shadow_Link_Developer/Shadow_Link_Development_Tools/Map_Editor/tests/screenshots/03_painted_tiles.png): Interactive canvas tile painting.
- [`04_collision_overlay.png`](file:///storage/emulated/0/Admin/Dev/Repos/Shadow_Link_Developer/Shadow_Link_Development_Tools/Map_Editor/tests/screenshots/04_collision_overlay.png): Active collision bitmask overlay.

---

## Lifecycle Commands
```bash
# Start background server on port 5056
./run.sh --start

# Check server status
./run.sh --status

# Stop background server
./run.sh --stop
```

---

## Attribution & License
- **Author**: Elton Boehnen · boehnenelton2024@gmail.com · [boehnenelton2024.pages.dev](https://boehnenelton2024.pages.dev) · [github.com/boehnenelton](https://github.com/boehnenelton)
- **License**: PolyForm Noncommercial License 1.0.0 (`PolyForm-Noncommercial-1.0.0`)
