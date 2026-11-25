# Shadow Link Development Tools Suite

## Overview
`Shadow_Link_Development_Tools` is the authoritative developer tooling repository for the Shadow Link / Sword Slasher game engine. It provides high-performance, single-purpose studios for map authoring, asset synchronization, sprite generation, and BEJSON 105 data integrity enforcement.

---

## Tooling Catalog

### 1. [Map Editor Studio (`Map_Editor`)](file:///storage/emulated/0/Admin/Dev/Repos/Shadow_Link_Developer/Shadow_Link_Development_Tools/Map_Editor/README.md)
A production-grade map chunk and level editor built strictly using the BEHTML dual-toolbar template:
- **Spatial UI**: Row 0 menubar (File/Edit/View/Layer), Row 1 main tools (`Select / Pan`, Map Loader combo boxes, `Tile Tool`, layer selector, zoom), Row 2 dynamic options (selection inspection vs tile brushes and graphic asset palette).
- **Interactive 2D Canvas**: 60fps pan/zoom matrix, real-time tile stamping (1x1, 2x2, 3x3, flood fill, eraser), and semi-transparent red collision overlays.
- **Core Validator Barrier**: Enforces strict `validate_bejson` integrity checks with compiled `field_uuid` values and column-0 `record_uuid`.
- **Port**: `5056`

### 2. [Asset Manager Studio (`Asset_Manager`)](file:///storage/emulated/0/Admin/Dev/Repos/Shadow_Link_Developer/Shadow_Link_Development_Tools/Asset_Manager/README.md)
Asset synchronization and dropzone comparison platform:
- Scans game runtime assets against developer exports.
- Computes SHA-256 digests and highlights asset additions, modifications, or deletions.
- Automatically discovers and packages Base64 sidecar files (`.b64.txt`, `.meta.json`) into runtime data URIs.
- **Port**: `5055`

### 3. [Asset Creator (`Asset_Creator`)](file:///storage/emulated/0/Admin/Dev/Repos/Shadow_Link_Developer/Shadow_Link_Development_Tools/Asset_Creator/README.md)
Procedural content pipeline for combat registries and sprite animations:
- Generates weapon dynamics, projectile trajectories, and impact registries in BEJSON 105a format.
- Exports SS2-compatible sprite sheets and Base64 sidecars.

---

## Server Management (Law 13 Compliance)

Both `Map_Editor` and `Asset_Manager` feature asynchronous background server managers (`server_manager.py` / `run.sh`):

```bash
# Start Map Editor in background and launch Chrome
./Map_Editor/run.sh --start

# Inspect status of running server
./Map_Editor/run.sh --status

# View recent server log output
./Map_Editor/run.sh --logs

# Stop server gracefully
./Map_Editor/run.sh --stop
```

---

## Attribution & License
- **Author**: Elton Boehnen · boehnenelton2024@gmail.com · [boehnenelton2024.pages.dev](https://boehnenelton2024.pages.dev) · [github.com/boehnenelton](https://github.com/boehnenelton)
- **License**: PolyForm Noncommercial License 1.0.0 (`PolyForm-Noncommercial-1.0.0`)
