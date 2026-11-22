# Technical Specification & Architecture Manual
**Project:** `Gaming_Editor_Asset_Development`  
**Location:** `/storage/emulated/0/Admin/Dev/Repos/Gaming_Editor_Asset_Development`  
**Version:** `1.0.0` · **Package:** `100` · **Relational ID:** `9e8d7c6b-5a4f-3e2d-1c0b-9a8f7e6d5c4b`  
**Format:** `BEJSON 105a` · **License:** `PolyForm-Noncommercial-1.0.0`  
**Author:** Elton Boehnen · boehnenelton2024@gmail.com · boehnenelton2024.pages.dev · github.com/boehnenelton  

---

## 1. Architectural Scope & Isolation Boundary
This repository is an **independent, isolated game asset development studio and combat data engine**.

> [!IMPORTANT]
> **Strict Isolation Invariant:** This project is completely detached from the runtime game engine repository (`Shadow_Link_Awakening`). No assets, configs, or scripts from this repository are to be injected into `Shadow_Link_Awakening` without explicit user instruction. All asset production, Playwright rendering, and data compilation reside exclusively in this workspace and its companion template capture directory (`/storage/emulated/0/Admin/Resources/Templates/Canvas_SVG_Capture_Templates`).

---

## 2. Perspective & Gameplay Invariants
1. **Camera Perspective:** **Strict 2D Top-Down Orthographic / 3/4 Dungeon Perspective** (in the authentic tradition of *The Legend of Zelda: Link's Awakening* and *A Link to the Past*).
   - Side-scrolling or platformer mechanics and side-view clashes are **strictly prohibited**.
   - Coordinate space: `+X` = East / Right, `+Y` = South / Down, `+Z` = Top-Down Elevation above ground.
2. **Animation Invariants (Policy §2 & §3):**
   - All animated GIFs must be true multi-frame sequences with **`n_frames >= 24`**, **`loop=0`**, and framerate between `10` and `24 fps`.
   - Single-frame or deduplicated animated GIFs (`n_frames < 24`) constitute broken builds.
3. **Faction Color Tokens:**
   - **Player Faction (Bad Guy - Shadow Link):** Pure Tri-Color palette (`#000000`, `#DE2626`, `#FFFFFF`).
   - **Enemy Faction (Hyrule Forces):** Royal Blue (`#1D4ED8`), White (`#FFFFFF`), Gold (`#F59E0B` / `#FDE047`).

---

## 3. Asset Inventory & Deliverables Catalog

### 3.1 Bad Guy Faction (Player: Pure Tri-Color)
Located in [`exports/bad_guy_tri_color/`](file:///storage/emulated/0/Admin/Dev/Repos/Gaming_Editor_Asset_Development/exports/bad_guy_tri_color/):
- **`shadow_link_bow_sheet_32x32.svg` & `.png` (128x128):** 4 directions (Down, Up, Left, Right) x 4 action frames (Equip Bow, Nock Arrow, Full Draw Tension, Loose Recoil).
- **`shadow_arrow_flight_32x32.svg` & `.png` (128x32):** 4 directional flight sprites with obsidian shaft, razor white tip, crimson fletching, and trailing particle wake streaks.
- **`vfx_arrow_impact_dynamics_48x48.svg` & `.png` (192x192):** 4x4 matrix of dynamic impact splash animations across 4 surface types (Flesh, Stone, Wood, Metal).
- **`shadow_link_attack_sheet_32x32.svg` & `.png` (128x128):** 4 directions x 4 sword slash/thrust frames with crimson energy blades.
- **`vfx_blood_slash_arc_32x32.svg` & `.png` (128x32):** 4-frame directional crimson crescent slash VFX.
- **`vfx_dark_spin_burst_48x48.svg` & `.png` (192x48):** 4-frame 360° expanding dark energy spin ring burst.

### 3.2 Showcase & Multi-Frame Animations
Located in [`exports/showcase/`](file:///storage/emulated/0/Admin/Dev/Repos/Gaming_Editor_Asset_Development/exports/showcase/):
- **`shadow_link_dungeon_combat_topdown_24frames.gif` (320x160, 24 frames, loop=0):** Authentic top-down stone dungeon room animation. Dark Link aims his void bow diagonally up-right, releases with a ground shockwave ring, the arrow streaks across the flagstones, and strikes a guarding Hyrule Royal Guard's shield dead-on with a 120° ricochet spark shower and kinetic knockback recoil.
- **`shadow_link_bow_shoot_24frames.gif` (320x160, 24 frames, loop=0):** 24-frame action sequence of Dark Link pulling out bow, drawing under crimson tension, firing, and detonating target dummy with dynamic impact debris.
- **`shadow_link_spin_attack_24frames.gif` (160x160, 24 frames, loop=0):** 24-frame 360° Dark Spin Attack.
- **`topdown_combat_showcase_640x320.png`:** High-contrast composite banner showing the 2D top-down dungeon scene alongside companion BEJSON 105a data tables.
- **`archery_impact_showcase_640x320.png`:** Composite banner displaying the bow sheet, flight sprites, and physical reaction matrix.

---

## 4. BEJSON 105a Data Registries Specification
Located in [`data/`](file:///storage/emulated/0/Admin/Dev/Repos/Gaming_Editor_Asset_Development/data/). All files pass the Two-Tier Barrier of Entry:

### 4.1 `projectile_impact_dynamics.105a.bejson`
- **Records Type:** `ProjectileImpactDynamics`
- **Fields (12):** `object_type` (string), `surface_hardness` (number), `penetration_behavior` (string: embed, shatter, ricochet, dispel, drag_sink), `damage_multiplier` (number), `splash_particle_count` (integer), `kinetic_recoil_factor` (number), `primary_particle_color` (string), `secondary_particle_color` (string), `impact_vfx_preset` (string), `sound_cue_id` (string), `quiver_vibration_ms` (integer), `status_debuff_inflicted` (string).
- **Physical Surfaces Mapped:** `flesh_organic`, `stone_masonry`, `wood_barrier`, `metal_shield`, `holy_barrier`, `water_liquid`.

### 4.2 `shadow_link_combat_animations.105a.bejson`
- **Records Type:** `GamingCombatAnimationState`
- **Fields (12):** `anim_id` (string), `direction` (string), `frame_count` (integer), `frame_duration_ms` (integer), `hitbox_active_start_frame` (integer), `hitbox_active_end_frame` (integer), `hitbox_relative_box_json` (string `[x, y, w, h]`), `damage_value` (number), `knockback_speed` (number), `stamina_cost` (number), `vfx_trigger_key` (string), `sfx_cue` (string).
- **States Mapped:** 4 walk cycles, 4 directional sword slashes, 360° spin attack, and 4 directional bow shots.

### 4.3 `weapons_combat_registry.105a.bejson`
- **Records Type:** `GamingWeaponCombatRecord`
- **Fields (10):** `weapon_id` (string), `faction` (string), `category` (string), `base_damage` (number), `reach_px` (integer), `swing_cadence_ms` (integer), `block_absorption_pct` (number), `elemental_affinity` (string), `sprite_key` (string), `projectile_ref` (string).
- **Weapons Mapped:** `shadow_blade`, `recurve_void_bow`, `obsidian_shield`, `master_broadsword`, `hyrule_halberd`, `royal_kite_shield`, `sacred_light_staff`.

### 4.4 `projectile_combat_registry.105a.bejson`
- **Records Type:** `GamingProjectileRecord`
- **Fields (10):** `projectile_id` (string), `faction` (string), `flight_speed_px_s` (number), `collision_radius_px` (integer), `max_range_px` (integer), `pierce_limit` (integer), `topdown_elevation_z` (number), `wake_particle_color` (string), `impact_dynamics_key` (string), `sfx_flight` (string).
- **Projectiles Mapped:** `shadow_arrow`, `blood_slash_wave`, `void_bomb_lob`, `royal_arrow`, `holy_light_beam`.

---

## 5. Ecosystem Tooling & Python SDK Integration
- **Ecosystem Library:** [`libraries_105/Lib_PY/Gaming_Editors/`](file:///storage/emulated/0/Admin/Libraries/libraries_105/Lib_PY/Gaming_Editors/)
  - `lib_bejson_Gaming_Editors_errors.py` (Error codes `520–539`)
  - `lib_bejson_Gaming_Editors_schemas.py` (`Build_Field_Map_105`, `Create_Projectile_Impact_Registry_105a`)
  - `lib_bejson_Gaming_Editors_validator.py` (`validate_gaming_editors_barrier`, `bejson_gaming_editors_validator_validate_file`)
- **Repository Automation Scripts:**
  - `dev/build_combat_data_registries.py`: Generates and barrier-validates all BEJSON 105a combat registries.
  - `dev/generate_topdown_dungeon_scene.py`: Compiles the 2D top-down dungeon combat scene and 24-frame GIF via Playwright.
  - `dev/generate_archery_impact_assets.py`: Compiles archery sheets, flight sprites, and impact VFX matrices.

---

## 6. Resumption Protocol & Next Steps
When resuming work on this project in future sessions:
1. **Validate Environment:**
   ```bash
   python3 /storage/emulated/0/Admin/Libraries/libraries_105/Lib_PY/Gaming_Editors/tests/test_gaming_editors.py
   ```
2. **Re-Validate All Data Registries:**
   ```bash
   python3 /storage/emulated/0/Admin/Dev/Repos/Gaming_Editor_Asset_Development/dev/build_combat_data_registries.py
   ```
3. **Candidate Extensions for Next Turn:**
   - **Magic & Spell Casting:** Top-down dark fire / void wave casting animations and spell effect strips.
   - **Enemy AI State Machine Data:** BEJSON 105a registry for Hyrule Guard patrol paths, aggro ranges, and phalanx shield lock states.
   - **Top-Down Dungeon Tilemap Palette:** 16x16 / 32x32 stone walls, locked doors, pushable blocks, and floor pit hazards.
