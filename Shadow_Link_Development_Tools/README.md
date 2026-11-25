# Shadow Link Development Tools Suite

Authoritative developer tooling suite for the **Shadow Link** / **Sword Slasher** game engine, providing specialized studios for map chunk authoring, procedural biome synthesis, asset synchronization, sprite generation, and BEJSON 105a integrity enforcement.

## Table of Contents

- [Tooling Catalog](#tooling-catalog)
- [Shared & Local Library Architecture](#shared--local-library-architecture)
- [Background Server Lifecycle Management](#background-server-lifecycle-management)
- [Attribution & License](#attribution--license)

---

## Tooling Catalog

### 1. [Map Editor Studio (`Map_Editor`)](./Map_Editor/README.md) — `v1.1.0 (PKG 101)`
Map chunk and level authoring studio built on the BEHTML dual-toolbar layout:
- **Spatial Dual-Toolbar UI**:
  - **Row 0**: Windows-style menubar (`File`, `Edit`, `View`, `Layer`).
  - **Row 1**: Primary tool selectors (`Select / Pan`, Level & Chunk Loader combo boxes, `Tile Tool`, `⚡ ProcGen`, Target Layer selector, grid/collision toggles, zoom, and save).
  - **Row 2**: Context-sensitive dynamic tool options (viewport panning & cell inspection, 1x1/2x2/3x3/fill/eraser tile brushes + 20-tile graphic asset palette, or targeted-chunk procedural & `AI_Core` synthesis controls).
- **Targeted-Chunk Procedural & `AI_Core` Synthesis**:
  - Includes [`map_editor_procgen.py`](./Map_Editor/lib/map_editor_procgen.py) and the standalone 49-column CLI testing utility [`procgen_cli.py`](./Map_Editor/procgen_cli.py).
  - Supports 10 biome presets across `organic_cluster` (2D bilinear value-noise clusters + stochastic scatter + trail carving), `cellular_cave` (4-5 cellular automata), `bsp_rooms` (dungeon room & corridor carving), and `ai_prompt` (`AI_Core` Gemini REST + semantic spatial fallback).
- **Core & Gaming_Editors Validation**: Enforces `validate_bejson` and `validate_gaming_editors_barrier` with `field_uuid` headers and column-0 `record_uuid`.
- **Port**: `5056`

### 2. [Asset Manager Studio (`Asset_Manager`)](./Asset_Manager/README.md)
Asset synchronization and dropzone comparison platform:
- Scans game runtime assets against developer exports.
- Computes SHA-256 digests and highlights asset additions, modifications, or deletions.
- Automatically discovers and packages Base64 sidecar files (`.b64.txt`, `.meta.json`) into runtime data URIs.
- **Port**: `5055`

### 3. [Asset Creator (`Asset_Creator`)](./Asset_Creator/README.md)
Procedural content pipeline for combat registries and sprite animations:
- Generates weapon dynamics, projectile trajectories, and impact registries in BEJSON 105a format.
- Exports sprite sheets and Base64 sidecars.

---

## Shared & Local Library Architecture

Every tool maintains self-contained portability via its local `./lib/` bundle while sharing canonical `libraries_105` families in [`./lib/AI_Core/`](./lib/AI_Core/README.md):

- **`Core`**: Atomic file persistence (`bejson_core_atomic_write`), O(1) field map caching, and era-aware schema validation (`validate_bejson`).
- **`Gaming_Editors`**: Cross-barrier gaming schema enforcement (`validate_gaming_editors_barrier`).
- **`AI_Core`**: Multi-AI REST gateway (`Gemini_Rest_Client`, `JITKeyHandler`, `KeyRotator`, `AIEnvVault`, and `Resolve_Model_Identifier`).
- **`Graphics` & `Standards`**: Sprite encoding, palette quantization, and structured logging helpers.

---

## Background Server Lifecycle Management

Both `Map_Editor` and `Asset_Manager` include non-blocking background server managers (`server_manager.py` / `run.sh`) with PID tracking in `.server.pid`:

```bash
# Start Map Editor in background, copy URL to clipboard, and launch Chrome
./Map_Editor/run.sh --start

# Inspect status of running server
./Map_Editor/run.sh --status

# View recent server log output
./Map_Editor/run.sh --logs

# Stop server cleanly
./Map_Editor/run.sh --stop
```

---

## Attribution & License

- **Author**: Elton Boehnen · boehnenelton2024@gmail.com · [boehnenelton2024.pages.dev](https://boehnenelton2024.pages.dev) · [github.com/boehnenelton](https://github.com/boehnenelton)
- **License**: PolyForm Noncommercial License 1.0.0 (`PolyForm-Noncommercial-1.0.0`)
