#!/usr/bin/env bash
# ==============================================================================
# Asset Manager Studio Launcher Shell Script
# ==============================================================================
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 "${SCRIPT_DIR}/server_manager.py" "$@"
