# Asset Manager Studio (Tools/Asset_Manager)

# Feedback From User
You did well, the app looks good but most importantly it functions 

Couple small changes needed and it merits the behavior correction protocol.

1. header row is for the title the hamburger menu button and sometimes the settings cog, so that is a violation everything should be on the toolbar so all of the side bars. 

2. Even though the header stuff isn't the wrong place, The stuff you did add did not horizontally scroll on overflow, before that's a violation of the behavioral protocol and needs correction. 

3. whenever dealing with tables of different types of anything right now we're dealing with image assets but there are different types, so going forward we need a couple box above all tables to filter the table view from different types of what we're looking at. Right now I think we have sprites and visual effects, A combo box with "all" as the first option and VFX and Sprites is needed.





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
