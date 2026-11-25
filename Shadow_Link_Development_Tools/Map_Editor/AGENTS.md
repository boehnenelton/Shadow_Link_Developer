# Map Editor Studio · Developer Guidelines

## Overview
Map Editor Studio is a specialized developer tool within `Shadow_Link_Development_Tools` for authoring, editing, loading, and synchronizing map chunks and levels for the Shadow Link game ecosystem.

## Architectural Boundaries
- This tool is part of the `Shadow_Link_Development_Tools` project suite.
- It resides in complete isolation from the game runtime repo `Shadow_Link_Awakeing`.
- It consumes and produces canonical BEJSON 105 chunk matrices (`TileChunkMatrix` with fields: `chk_uuid`, `chk_record_type`, `chk_storage_encoding_type`, `chk_lvl_uuid_fk`, `chk_lvl_slug_code`, `chk_grid_coord_x_index`, `chk_grid_coord_y_index`, `chk_width_tiles_count`, `chk_height_tiles_count`, `chk_ground_layer_matrix_json`, `chk_decor_layer_matrix_json`, `chk_fringe_layer_matrix_json`, `chk_collision_bitmask_matrix_json`, `chk_created_utc_timestamp`).

## UI Principles
- Adheres strictly to the canonical dual-toolbar spatial layout from `/storage/emulated/0/Admin/Resources/Templates/BEHTML/BEHTML_Canvas.html`.
- Row 0 (Ry = 32px): Main menubar (`File`, `Edit`, `View`, `Tools`, `Help`).
- Row 1 (Ry = 32px): Top primary tools toolbar (`Select / Pan`, Map Data Loader combo box, `Tile` Tool, Layer selector, Grid toggles, Zoom, and Save/Export).
- Row 2 (Ry = 32px): Bottom dynamic options toolbar that updates dynamically based on the active main tool (`Select/Pan` options vs `Tile` brush options & tile graphic palette).
- Workspace: Interactive 2D Canvas supporting Pan, Zoom, Tile painting, Collision editing, and Hover coordinate HUD.

## Server Lifecycle (Law 13)
- Managed via `server_manager.py` / `run.sh` with `.server.pid`, loopback binding `127.0.0.1:5056`, and standardized 57-column terminal menu.
