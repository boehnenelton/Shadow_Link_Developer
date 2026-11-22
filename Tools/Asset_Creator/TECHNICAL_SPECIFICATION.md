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

## 2. Mathematical Coordinate Models & Projection Mechanics

### 2.1 Top-Down 2D Projection Space
The engine operates on a strict **Top-Down 2D Orthographic Projection** (*Zelda: Link's Awakening* / *A Link to the Past* standard). Side-scrolling or platformer physics are strictly prohibited.

World space coordinates are three-dimensional $(X, Y, Z)$ where:
- $X \in \mathbb{R}$: Horizontal planar axis (West $\rightarrow$ East).
- $Y \in \mathbb{R}$: Depth planar axis (North $\rightarrow$ South).
- $Z \in \mathbb{R}_{\ge 0}$: Top-down elevation / vertical altitude above ground plane.

The orthographic mapping from continuous world space $(X, Y, Z)$ to screen pixel coordinates $(x_{\text{screen}}, y_{\text{screen}})$ is governed by:

$$\begin{aligned}
x_{\text{screen}} &= X \\
y_{\text{screen}} &= Y - Z
\end{aligned}$$

Drop shadows for elevated entities (arrows, airborne projectiles, leaping actors) project strictly onto the ground plane at $(X, Y, 0)$:

$$\begin{aligned}
x_{\text{shadow}} &= X \\
y_{\text{shadow}} &= Y + \delta_{\text{shadow}} \quad (\delta_{\text{shadow}} \approx 8\text{ px})
\end{aligned}$$

### 2.2 Projectile Trajectory Mathematics
#### A. Planar Linear Flight (Arrows, Energy Slashes, Light Beams)
Projectiles with zero gravity ($g = 0$) travel along constant elevation $Z_0$ with velocity vector $\vec{v}$:

$$\begin{aligned}
X(t) &= X_0 + v_{\text{speed}} \cdot \cos(\theta) \cdot t \\
Y(t) &= Y_0 + v_{\text{speed}} \cdot \sin(\theta) \cdot t \\
Z(t) &= Z_0 \quad (\text{constant elevation})
\end{aligned}$$

Where $\theta = \operatorname{atan2}(Y_{\text{target}} - Y_0, X_{\text{target}} - X_0)$.

#### B. Lobbed Parabolic Flight (Void Bombs, Thrown Items)
Projectiles subject to gravity drop ($g = 980\text{ px/s}^2$) follow a ballistic arc:

$$Z(t) = Z_0 + v_{z0} \cdot t - \frac{1}{2} g t^2$$

Impact occurs when $Z(t) \le 0$, triggering the ground detonation and AoE blast radius query.

---

## 3. Combat Physics & Collision Resolution Algorithms

### 3.1 Axis-Aligned Bounding Box (AABB) Collision Math
Every combat entity possesses an origin position $(X_e, Y_e)$, an active Hurtbox, and dynamically timed Hitboxes.

A bounding box $B$ is defined by relative offsets $[x_{\text{off}}, y_{\text{off}}, w, h]$:

$$\begin{aligned}
B_{\text{left}}   &= X_e + x_{\text{off}} \\
B_{\text{right}}  &= X_e + x_{\text{off}} + w \\
B_{\text{top}}    &= Y_e + y_{\text{off}} \\
B_{\text{bottom}} &= Y_e + y_{\text{off}} + h
\end{aligned}$$

Collision between Hitbox $A$ and Hurtbox $B$ evaluates to true if and only if:

$$\text{Overlap}(A, B) = (A_{\text{left}} < B_{\text{right}}) \land (A_{\text{right}} > B_{\text{left}}) \land (A_{\text{top}} < B_{\text{bottom}}) \land (A_{\text{bottom}} > B_{\text{top}})$$

### 3.2 Frame Timing & Hitbox Lifecycle
Animation sequences are divided into three discrete phases:

```
+--------------------+------------------------+-----------------------+
|  Startup Frames    |     Active Frames      |    Recovery Frames    |
| (Windup / Anticip) | (Hitbox Enabled / Dmg) | (Follow-thru / Pause) |
|   Hitbox: OFF      |      Hitbox: ON        |     Hitbox: OFF       |
|   Hurtbox: VULN    |      Hurtbox: VULN     |     Hurtbox: VULN     |
+--------------------+------------------------+-----------------------+
```

1. **Startup (Frames $0 \dots f_{\text{start}}-1$):** Weapon drawn back; actor vulnerable; cannot be canceled unless interrupted by hitstun.
2. **Active (Frames $f_{\text{start}} \dots f_{\text{end}}$):** Hitbox geometry enabled in world space; collision queried against hostile Hurtboxes.
3. **Recovery (Frames $f_{\text{end}}+1 \dots f_{\text{total}}-1$):** Hitbox disabled; weapon follow-through; actor locked in recovery animation.

### 3.3 Kinetic Knockback & Recoil Vector
When Hitbox $A$ connects with Target $B$:

$$\begin{aligned}
\Delta X &= X_B - X_A \\
\Delta Y &= Y_B - Y_A \\
D &= \sqrt{\Delta X^2 + \Delta Y^2} \\
\hat{n}_x &= \frac{\Delta X}{D}, \quad \hat{n}_y = \frac{\Delta Y}{D} \\
\vec{v}_{B,\text{knockback}} &= \left( \hat{n}_x \cdot v_{\text{knockback}}, \; \hat{n}_y \cdot v_{\text{knockback}} \right)
\end{aligned}$$

Target velocity is modified instantaneously, decaying exponentially via ground friction coefficient $\mu = 0.85$ per frame.

---

## 4. Dynamic Surface Impact Physics & Ricochet Calculations

### 4.1 Damage Calculation Formula
Effective damage $D_{\text{eff}}$ delivered to a struck entity is calculated by:

$$D_{\text{eff}} = D_{\text{base}} \cdot M_{\text{surface}} \cdot \left(1.0 - H_{\text{surface}} \cdot A_{\text{block}}\right)$$

Where:
- $D_{\text{base}}$: Base weapon/projectile damage from `weapons_combat_registry.105a`.
- $M_{\text{surface}}$: Damage multiplier from `projectile_impact_dynamics.105a` (e.g. `1.5x` for flesh, `0.05x` for shield).
- $H_{\text{surface}}$: Surface hardness coefficient ($0.0 \dots 1.0$).
- $A_{\text{block}}$: Shield block absorption ratio ($1.0 = 100\%$ block).

### 4.2 Specular Ricochet Rebound
When an arrow strikes a surface with `penetration_behavior == "ricochet"` (e.g. `metal_shield` with $H \ge 0.95$):
The incident velocity vector $\vec{v}_{\text{inc}}$ reflects across the surface normal $\hat{n}$:

$$\vec{v}_{\text{rebound}} = \left(\vec{v}_{\text{inc}} - 2 (\vec{v}_{\text{inc}} \cdot \hat{n}) \hat{n}\right) \cdot K_{\text{recoil}}$$

Where $K_{\text{recoil}}$ is the `kinetic_recoil_factor` ($0.95$ for shield).

### 4.3 Quiver Vibration Decay Function
When an arrow embeds in elastic wood (`wood_barrier`), the arrow shaft vibrates with decaying sinusoidal displacement:

$$y_{\text{shaft}}(t) = A_0 \cdot e^{-\lambda t} \cdot \sin(2\pi f_{\text{vib}} t)$$

Where initial amplitude $A_0 = 3.5\text{ px}$, decay constant $\lambda = 0.012\text{ ms}^{-1}$, and frequency $f_{\text{vib}} = 18\text{ Hz}$.

---

## 5. BEJSON 105a Data Registries Specification

All data stores strictly follow **BEJSON Format 105a** with column-0 `record_uuid`, field-level UUIDv4 fingerprints, and Two-Tier Barrier validation.

### 5.1 Memory Layout & O(1) Field Map Tables

#### A. `projectile_impact_dynamics.105a.bejson`
```
Records_Type: ["ProjectileImpactDynamics"]
Schema_Version: "10501"
```
| Col | Field Name | Data Type | Field UUID | Description |
|:---:|:---|:---:|:---|:---|
| `0` | `record_uuid` | `string` (UUIDv4) | N/A (Column 0 reserved) | Unique persistent record identifier |
| `1` | `object_type` | `string` | `c4a5b6c7-4444-4000-8000-000000000001` | Physical surface classification key |
| `2` | `surface_hardness` | `number` | `c4a5b6c7-4444-4000-8000-000000000002` | Elastic hardness coefficient (0.0 to 1.0) |
| `3` | `penetration_behavior` | `string` | `c4a5b6c7-4444-4000-8000-000000000003` | `embed`, `shatter`, `ricochet`, `dispel`, `drag_sink` |
| `4` | `damage_multiplier` | `number` | `c4a5b6c7-4444-4000-8000-000000000004` | Damage scalar applied to base weapon damage |
| `5` | `splash_particle_count`| `integer`| `c4a5b6c7-4444-4000-8000-000000000005` | Count of visual debris/spark motes spawned |
| `6` | `kinetic_recoil_factor`| `number` | `c4a5b6c7-4444-4000-8000-000000000006` | Momentum transfer ratio to target actor |
| `7` | `primary_particle_color`| `string`| `c4a5b6c7-4444-4000-8000-000000000007` | Dominant hex color for impact particle spray |
| `8` | `secondary_particle_color`| `string`| `c4a5b6c7-4444-4000-8000-000000000008` | Accent hex color for particle dust/shards |
| `9` | `impact_vfx_preset` | `string` | `c4a5b6c7-4444-4000-8000-000000000009` | Preset key matching `vfx_arrow_impact_dynamics` |
| `10`| `sound_cue_id` | `string` | `c4a5b6c7-4444-4000-8000-000000000010` | SFX audio playback trigger |
| `11`| `quiver_vibration_ms` | `integer`| `c4a5b6c7-4444-4000-8000-000000000011` | Duration of embedded shaft vibration (ms) |
| `12`| `status_debuff_inflicted`| `string`| `c4a5b6c7-4444-4000-8000-000000000012`| Applied status debuff: `bleed_slow`, `stun_deflect`, `holy_blind` |

#### B. `shadow_link_combat_animations.105a.bejson`
```
Records_Type: ["GamingCombatAnimationState"]
Schema_Version: "10501"
```
| Col | Field Name | Data Type | Field UUID | Description |
|:---:|:---|:---:|:---|:---|
| `0` | `record_uuid` | `string` | N/A | Persistent record UUID |
| `1` | `anim_id` | `string` | `d1a10001-1111-4000-8000-000000000002` | Unique state ID (`slash_down`, `bow_shoot_right`) |
| `2` | `direction` | `string` | `d1a10001-1111-4000-8000-000000000003` | Facing orientation: `down`, `up`, `left`, `right`, `all` |
| `3` | `frame_count` | `integer`| `d1a10001-1111-4000-8000-000000000004` | Total animation keyframe count in timeline |
| `4` | `frame_duration_ms` | `integer`| `d1a10001-1111-4000-8000-000000000005` | Milliseconds per frame (cadence) |
| `5` | `hitbox_active_start_frame` | `integer`| `d1a10001-1111-4000-8000-000000000006` | Inclusive frame index where hitbox enables |
| `6` | `hitbox_active_end_frame` | `integer`| `d1a10001-1111-4000-8000-000000000007` | Inclusive frame index where hitbox disables |
| `7` | `hitbox_relative_box_json` | `string` | `d1a10001-1111-4000-8000-000000000008` | Relative bounding box JSON `[x, y, w, h]` |
| `8` | `damage_value` | `number` | `d1a10001-1111-4000-8000-000000000009` | Base HP damage dealt on collision |
| `9` | `knockback_speed` | `number` | `d1a10001-1111-4000-8000-000000000010` | Impulse velocity imparted to struck entity |
| `10`| `stamina_cost` | `number` | `d1a10001-1111-4000-8000-000000000011` | Stamina or magic drained upon initiation |
| `11`| `vfx_trigger_key` | `string` | `d1a10001-1111-4000-8000-000000000012` | Visual effect animation linked to action |
| `12`| `sfx_cue` | `string` | `d1a10001-1111-4000-8000-000000000013` | SFX playback trigger |

#### C. `weapons_combat_registry.105a.bejson`
```
Records_Type: ["GamingWeaponCombatRecord"]
Schema_Version: "10501"
```
| Col | Field Name | Data Type | Field UUID | Description |
|:---:|:---|:---:|:---|:---|
| `0` | `record_uuid` | `string` | N/A | Persistent record UUID |
| `1` | `weapon_id` | `string` | `d2a20001-2222-4000-8000-000000000002` | Canonical weapon key |
| `2` | `faction` | `string` | `d2a20001-2222-4000-8000-000000000003` | `bad_guy_tri_color` or `hyrule_forces` |
| `3` | `category` | `string` | `d2a20001-2222-4000-8000-000000000004` | `sword`, `bow`, `shield`, `halberd`, `staff` |
| `4` | `base_damage` | `number` | `d2a20001-2222-4000-8000-000000000005` | Base weapon attack power |
| `5` | `reach_px` | `integer`| `d2a20001-2222-4000-8000-000000000006` | Effective weapon collision range in pixels |
| `6` | `swing_cadence_ms` | `integer`| `d2a20001-2222-4000-8000-000000000007` | Full animation duration from start to idle |
| `7` | `block_absorption_pct`| `number`| `d2a20001-2222-4000-8000-000000000008` | Damage mitigation ratio (1.0 = 100%) |
| `8` | `elemental_affinity`| `string` | `d2a20001-2222-4000-8000-000000000009` | `dark`, `void`, `holy`, `holy_radiance` |
| `9` | `sprite_key` | `string` | `d2a20001-2222-4000-8000-000000000010` | 16x16 icon/item sprite asset key |
| `10`| `projectile_ref` | `string` | `d2a20001-2222-4000-8000-000000000011` | Linked projectile ID or `none` |

#### D. `projectile_combat_registry.105a.bejson`
```
Records_Type: ["GamingProjectileRecord"]
Schema_Version: "10501"
```
| Col | Field Name | Data Type | Field UUID | Description |
|:---:|:---|:---:|:---|:---|
| `0` | `record_uuid` | `string` | N/A | Persistent record UUID |
| `1` | `projectile_id` | `string` | `d3a30001-3333-4000-8000-000000000002` | Canonical projectile key |
| `2` | `faction` | `string` | `d3a30001-3333-4000-8000-000000000003` | Faction allegiance |
| `3` | `flight_speed_px_s` | `number` | `d3a30001-3333-4000-8000-000000000004` | Planar velocity in pixels per second |
| `4` | `collision_radius_px`| `integer`| `d3a30001-3333-4000-8000-000000000005` | Radial collision boundary for hit testing |
| `5` | `max_range_px` | `integer`| `d3a30001-3333-4000-8000-000000000006` | Max travel distance before self-destruction |
| `6` | `pierce_limit` | `integer`| `d3a30001-3333-4000-8000-000000000007` | Entity hit penetration count (1 = stops) |
| `7` | `topdown_elevation_z`| `number` | `d3a30001-3333-4000-8000-000000000008` | Flight altitude above ground plane ($Z$) |
| `8` | `wake_particle_color`| `string` | `d3a30001-3333-4000-8000-000000000009` | Hex code for particle trail |
| `9` | `impact_dynamics_key`| `string` | `d3a30001-3333-4000-8000-000000000010` | Foreign key linking to impact dynamics store |
| `10`| `sfx_flight` | `string` | `d3a30001-3333-4000-8000-000000000011` | Looping audio cue during flight |

---

## 6. Finite State Machine (FSM) Combat Transitions

The Dark Link combat actor transitions across discrete operational states adhering to the following state diagram:

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Walking: Move Input [v > 0]
    Walking --> Idle: Input Released [v == 0]
    
    Idle --> Sword_Windup: Attack Button [B]
    Walking --> Sword_Windup: Attack Button [B]
    
    Sword_Windup --> Sword_Active: Timer >= Startup (80ms)
    Sword_Active --> Sword_Recovery: Hitbox Query Finished
    Sword_Recovery --> Idle: Timer >= Cadence (320ms)
    
    Idle --> Spin_Charge: Hold Attack [B >= 500ms]
    Spin_Charge --> Spin_Active: Release [B]
    Spin_Active --> Spin_Recovery: 360 Rotation Complete (12 frames)
    Spin_Recovery --> Idle: Recovery Finished
    
    Idle --> Bow_Equip: Ranged Button [Y]
    Walking --> Bow_Equip: Ranged Button [Y]
    Bow_Equip --> Bow_Nock: Bow Unsheathed
    Bow_Nock --> Bow_Draw: Hold [Y]
    Bow_Draw --> Bow_Hold: Tension == 100% (250ms)
    Bow_Hold --> Bow_Release: Release [Y]
    Bow_Release --> Idle: Arrow Loosed & Recoil Reset
    
    Sword_Windup --> Hitstun: Hostile Hit Connected
    Sword_Active --> Hitstun: Hostile Hit Connected
    Bow_Draw --> Hitstun: Hostile Hit Connected
    Hitstun --> Idle: Stun Timer Expired
```

---

## 7. Sprite Pixel Geometry & Canvas Specifications

### 7.1 Grid Quantization Standards
Every sprite sheet conforms to square power-of-two cell dimensions:

```
+--------------------------------------------------------------------------+
|  SPRITE SHEET GRID ARCHITECTURE                                          |
|                                                                          |
|  1. Walk & Sword Sheet:  128x128 px (4 rows x 4 cols = 16 cells @ 32x32) |
|     - Row 0: Facing Down                                                 |
|     - Row 1: Facing Up                                                   |
|     - Row 2: Facing Left                                                 |
|     - Row 3: Facing Right                                                |
|                                                                          |
|  2. Bow Sheet:           128x128 px (4 rows x 4 cols = 16 cells @ 32x32) |
|     - Col 0: Equip & Draw Bow                                            |
|     - Col 1: Nock Arrow                                                  |
|     - Col 2: Full Draw Tension                                           |
|     - Col 3: Loose & Recoil                                              |
|                                                                          |
|  3. Arrow Flight Sheet:  128x32 px  (1 row x 4 cols = 4 cells @ 32x32)   |
|     - Col 0: Down | Col 1: Up | Col 2: Left | Col 3: Right               |
|                                                                          |
|  4. Impact VFX Matrix:   192x192 px (4 rows x 4 cols = 16 cells @ 48x48) |
|     - Row 0: Flesh / Organic (Puncture -> Radial Splatter -> Mist)       |
|     - Row 1: Stone / Masonry (Flint Spark -> Shards -> Dust Cloud)       |
|     - Row 2: Wood / Barrier  (Puncture Thud -> Splinters -> Quiver)      |
|     - Row 3: Metal / Shield  (Flash -> 120° Sparks -> Shock Ring)        |
+--------------------------------------------------------------------------+
```

### 7.2 Playwright Rasterization Pipeline
Rasterization of vector SVGs to pixel-perfect PNGs and multi-frame animated GIFs is executed via native Android Playwright ARM64 (`termux_playwright`):
1. **Device Scale Factor:** Configured at `device_scale_factor=2` to ensure crisp pixel boundary sampling.
2. **CSS Rendering Primitives:**
   ```css
   image-rendering: pixelated;
   shape-rendering: crispEdges;
   ```
3. **GIF Compilation:** 
   - Uses PIL `Image.save()` with `save_all=True`, `loop=0`, and `duration=42` (~24 fps).
   - Invariant: Consecutive frames must exhibit dynamic pixel delta ($>0$) to prevent PIL deduplication from dropping frame count below $24$.

---

## 8. Two-Tier Barrier of Entry Validation Engine

Every document in `data/` must successfully clear the Two-Tier Barrier enforced by `lib_bejson_Gaming_Editors_validator.py`:

```mermaid
flowchart TD
    Doc[Input BEJSON Document] --> T1[Tier 1: Core Family Barrier]
    T1 -->|Format != BEJSON| Err1[Reject: E_UNSUPPORTED_FORMAT]
    T1 -->|Format_Version != 105a| Err2[Reject: E_INVALID_VERSION]
    T1 -->|Missing record_uuid| Err3[Reject: E90 UUID Rule]
    T1 -->|Invalid field type| Err4[Reject: E_INVALID_FIELDS]
    
    T1 -->|Core Valid: OK| T2[Tier 2: Gaming_Editors Domain Barrier]
    T2 -->|Unregistered Records_Type| Err5[Warning: E_GAMING_EDITORS_INVALID_RECORDS_TYPE]
    T2 -->|Cell size not in {16,24,32,48,64}| Err6[Reject: E_GAMING_EDITORS_INVALID_SPRITE_GRID]
    T2 -->|Domain Valid: OK| Pass[BARRIER CLEARED: Valid 105a Document]
```

### Validation Execution Commands
To re-verify all data registries against the Two-Tier Barrier:
```bash
python3 /storage/emulated/0/Admin/Dev/Repos/Gaming_Editor_Asset_Development/dev/build_combat_data_registries.py
```
To run the full unit test suite for the `Gaming_Editors` ecosystem family:
```bash
python3 /storage/emulated/0/Admin/Libraries/libraries_105/Lib_PY/Gaming_Editors/tests/test_gaming_editors.py
```

---

## 9. Resumption & Extension Protocol
When continuing development in subsequent sessions:
1. **Never alter game directories:** All work remains strictly within `Gaming_Editor_Asset_Development` and `libraries_105`.
2. **Top-Down Perspective is mandatory:** Never introduce side-scrolling platformer stages or horizontal 2D camera angles.
3. **Multi-Frame GIF rule:** Every new animated sequence must compile with `n_frames >= 24` and `loop=0`.
4. **Candidate expansions for future turns:**
   - **Dark Magic Spells:** Top-down void vortex and dark flame projectile sheets.
   - **Enemy AI Combat FSM Data:** Aggro distance, phalanx shield lock, and flank pathing data in BEJSON 105a.
   - **Dungeon Tilemap Palette:** 16x16 / 32x32 stone blockades, pit tiles, and switch triggers.
