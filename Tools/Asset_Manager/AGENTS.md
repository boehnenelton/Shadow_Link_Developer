# Asset Manager Studio (Tools/Asset_Manager)

## UI Architecture & Layout Invariants (Behavior Correction Protocol)
- **Header Row Law**: The top sticky header row (`.app-header`) is strictly reserved for:
  1. Title and format badge (`.brand-title`)
  2. Hamburger drawer toggle button (`#btnDrawerToggle`)
  3. Settings cog icon button (`#btnSettingsCog`)
  - NEVER place general actions, refresh buttons, or compilation buttons in the header row.
- **Toolbar Horizontal Overflow Invariant**: Every toolbar, docked action row, and button container MUST support horizontal scrolling on viewport overflow:
  - Must include `overflow-x: auto; white-space: nowrap; flex-wrap: nowrap; -webkit-overflow-scrolling: touch; scrollbar-width: thin;`.
  - Wrapping or overflowing off-screen without horizontal scrolling is strictly prohibited.
- **Table Category Combobox Filter Rule**: Whenever presenting tables of different record or asset types:
  - A category combo box (`<select class="form-select filter-combobox">`) MUST be placed above the table in the content box header or toolbar.
  - The first option MUST be `"all"` (`All`), followed by domain categories (e.g. `vfx` [VFX], `sprites` [Sprites]).
  - The table filter logic must reactively update table rows and item count badges on change.





## Package Overview & Architectural Isolation
- **Role**: Dedicated Flask application for managing, inspecting, diffing, and synchronizing game assets between external export dropzones and game engine repositories.
- **Port**: `5055` (Loopback `127.0.0.1` only).
- **Isolation Principle**: This package is completely decoupled from any specific game engine or asset generator repository. It does not import or hardcode external project directories. All target locations (`game_root_path`, `asset_source_path`) are dynamically resolved at runtime via `config/config.json` or the web UI settings interface.

## Capabilities
1. **Game Asset Discovery**:
   - Recursively enumerates assets under `<game_root_path>/public/assets/` across categories (`sprites`, `vfx`, `tiles`, `audio`).
   - Reads and cross-references `sprites_manifest.105a.bejson` (both raw and public mirrors) to verify whether Base64 Data URIs are embedded.
   - Computes SHA-256 hashes and captures modification timestamps.
2. **Source Dropzone Discovery**:
   - Scans `<asset_source_path>/raw_images/` for raw images (PNG, SVG, GIF, JPEG).
   - Scans `<asset_source_path>/base64_data/` for `.b64.txt` and `.meta.json` files.
3. **Diff & Verification Engine**:
   - Compares Source vs Game engine assets.
   - Categorizes status into `NEW` (Not in Game), `NEWER_IN_SOURCE` (Update Available), `IDENTICAL`, and `DIFFERENT`.
   - Identifies whether Base64 data is prepared and whether it is embedded in the engine's manifest.
4. **Import & Manifest Synchronization**:
   - Selectively or in batch copies raw assets to `<game_root_path>/public/assets/<category>/`.
   - Injects sprite records with embedded Base64 Data URIs into `game_data/raw/sprites/sprites_manifest.105a.bejson` and `public/data/sprites/sprites_manifest.105a.bejson`.
   - Enforces BEJSON 105 schema rules and creates timestamped `.bak` files before manifest mutation.
   - Provides optional one-click recompile trigger calling the game's `Compile.py`.

## Lifecycle Management
- Start server: `python3 server_manager.py start` or `./run.sh start`
- Interactive TUI: `python3 server_manager.py`
- Stop server: `python3 server_manager.py stop`
- Check status: `python3 server_manager.py status`
- View logs: `python3 server_manager.py logs`

## Testing
- Execute test suite: `python3 -m unittest discover -s tests`
