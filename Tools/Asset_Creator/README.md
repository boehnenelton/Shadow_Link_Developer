# Gaming_Editor_Asset_Development

Dedicated game asset development laboratory, top-down archery combat animator, and dynamic projectile impact engine for BEJSON 105a.

## Overview
This standalone repository isolates all game asset development, top-down sprite sheets, projectile flight graphics, dynamic impact splash VFX, companion BEJSON 105a data registries, and multi-frame animation capture routines from game runtimes.

- **Perspective**: Top-Down 2D Action/Adventure (Zelda: Link's Awakening perspective).
- **Bad Guy Faction (Player)**: Pure Tri-Color (`#000000`, `#DE2626`, `#FFFFFF`).
- **Hyrule Forces (Enemies)**: Royal Blue (`#1D4ED8`), White (`#FFFFFF`), Gold (`#F59E0B` / `#FDE047`).
- **Data Engine**: Canonical BEJSON 105a with Two-Tier Barrier Validation (Core + Gaming_Editors).

## BEJSON 105a Data Registries
- `data/projectile_impact_dynamics.105a.bejson`: Surface reactions across 6 object types (flesh, stone, wood, metal, holy barrier, water) with damage multipliers, particle counts, and recoil factors.
- `data/shadow_link_combat_animations.105a.bejson`: Complete top-down animation states (walks, slashes, spin attack, bow shots) with startup/active/recovery frame tags, hitboxes `[x, y, w, h]`, and stamina costs.
- `data/weapons_combat_registry.105a.bejson`: Full weapon stats, reach, elemental affinity, cadence, and block absorption for both factions.
- `data/projectile_combat_registry.105a.bejson`: Projectile flight mechanics, planar speeds, collision radii, and max ranges.

## Deliverables
- `exports/bad_guy_tri_color/shadow_link_bow_sheet_32x32.svg` & `.png` (128x128 4-directional 16-frame archery sheet)
- `exports/bad_guy_tri_color/shadow_arrow_flight_32x32.svg` & `.png` (128x32 directional arrow flight sprites)
- `exports/bad_guy_tri_color/vfx_arrow_impact_dynamics_48x48.svg` & `.png` (192x192 4x4 matrix vs object types: Flesh, Stone, Wood, Metal)
- `exports/showcase/shadow_link_dungeon_combat_topdown_24frames.gif` (24 frames, loop=0, 320x160, Top-Down stone dungeon room combat)
- `exports/showcase/topdown_combat_showcase_640x320.png` (Composite showcase banner contrasting top-down perspective and BEJSON 105a registries)

## License
PolyForm Noncommercial License 1.0.0 (`PolyForm-Noncommercial-1.0.0`).
Author: Elton Boehnen · boehnenelton2024@gmail.com · boehnenelton2024.pages.dev · github.com/boehnenelton
