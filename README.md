# Shadow Link Developer Suite

## Overview
`Shadow_Link_Developer` houses the game engine runtime and developer tool ecosystem for the **Shadow Link** / **Sword Slasher RPG** universe. It unites the client game environment with specialized BEJSON 105 developer suites.

---

## Architectural Isolation Principle

Per repository governance specifications in [`AGENTS.MD`](file:///storage/emulated/0/Admin/Dev/Repos/Shadow_Link_Developer/AGENTS.MD), this repository maintains two completely isolated, decoupled project trees:

```text
Shadow_Link_Developer/
├── AGENTS.MD                        # Root governance policy
├── README.md                        # Master repository overview
├── Shadow_Link_Development_Tools/   # Primary Developer Tools Suite
│   ├── Asset_Creator/               # Sprite generator & combat registries
│   ├── Asset_Manager/               # Asset sync studio & diff analyzer
│   └── Map_Editor/                  # Dual-toolbar BEHTML map chunk editor
└── Shadow_Link_Awakeing/            # Isolated Game Runtime Project (submodule/remote)
```

> [!IMPORTANT]
> Both child directories maintain individual trackers, independent lifecycles, and self-contained library bundles. Neither project may source internal modules from the other directly.

---

## Developer Tools Suite (`Shadow_Link_Development_Tools`)

| Subsystem | Port | Description | Status |
|---|---|---|---|
| [`Map_Editor`](file:///storage/emulated/0/Admin/Dev/Repos/Shadow_Link_Developer/Shadow_Link_Development_Tools/Map_Editor/README.md) | `5056` | Dual-toolbar BEHTML canvas editor for map chunk loading, tile painting, and BEJSON 105a validation | **Active** |
| [`Asset_Manager`](file:///storage/emulated/0/Admin/Dev/Repos/Shadow_Link_Developer/Shadow_Link_Development_Tools/Asset_Manager/README.md) | `5055` | Standalone Flask asset inventory manager, dropzone diff analyzer, and Base64 sidecar synchronizer | **Active** |
| [`Asset_Creator`](file:///storage/emulated/0/Admin/Dev/Repos/Shadow_Link_Developer/Shadow_Link_Development_Tools/Asset_Creator/README.md) | CLI | Procedural combat dynamics, archery impact generators, and topdown dungeon scene export suite | **Active** |

---

## Quickstart Guide

### 1. Launch Map Editor Studio
```bash
cd /storage/emulated/0/Admin/Dev/Repos/Shadow_Link_Developer/Shadow_Link_Development_Tools/Map_Editor
./run.sh --start
```
*Automatically copies `http://127.0.0.1:5056` to the clipboard and dispatches Chrome.*

### 2. Launch Asset Manager Studio
```bash
cd /storage/emulated/0/Admin/Dev/Repos/Shadow_Link_Developer/Shadow_Link_Development_Tools/Asset_Manager
./run.sh --start
```
*Operates on `http://127.0.0.1:5055`.*

### 3. Run Automated Validation Suites
```bash
# Map Editor Core and Validator test suite
python3 -m unittest Shadow_Link_Development_Tools/Map_Editor/tests/test_map_editor_core.py

# Playwright E2E verification
python3 Shadow_Link_Development_Tools/Map_Editor/tests/test_playwright_e2e.py
```

---

## Standards & Licensing
- **Data Format**: BOEHNEN ELTON JSON (`BEJSON` 105a / 104a)
- **Author**: Elton Boehnen · boehnenelton2024@gmail.com · [boehnenelton2024.pages.dev](https://boehnenelton2024.pages.dev) · [github.com/boehnenelton](https://github.com/boehnenelton)
- **License**: PolyForm Noncommercial License 1.0.0 (`PolyForm-Noncommercial-1.0.0`)
