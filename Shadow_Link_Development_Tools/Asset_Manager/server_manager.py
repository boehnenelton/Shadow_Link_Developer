#!/usr/bin/env python3
# ==============================================================================
# Asset Manager Server Manager | Law 13 Background Lifecycle Controller
# Version 1.0.0 | Date Created: 2026-11-22
# Author: Elton Boehnen · boehnenelton2024@gmail.com · github.com/boehnenelton
# License: PolyForm Noncommercial License 1.0.0 (PolyForm-Noncommercial-1.0.0)
# RELATIONAL_ID: MGR_ASSET_MANAGER_SERVER_V100
# ==============================================================================

import os
import sys
import time
import signal
import urllib.request
import subprocess
from typing import Optional, Tuple

SCRIPT_PATH = os.path.dirname(os.path.abspath(__file__))
PID_FILE = os.path.join(SCRIPT_PATH, ".server.pid")
LOG_FILE = os.path.join(SCRIPT_PATH, "server.log")
APP_FILE = os.path.join(SCRIPT_PATH, "app.py")
CONFIG_FILE = os.path.join(SCRIPT_PATH, "config", "config.json")

DIVIDER_57 = "=" * 57
SUBDIVIDER_57 = "-" * 57


def _ui(msg: str = "") -> None:
    """Standardized terminal UI writer (not logging)."""
    sys.stdout.write(msg + "\n")
    sys.stdout.flush()


def get_configured_port() -> int:
    """Read port from config.json or fallback to 5055."""
    try:
        import json
        if os.path.isfile(CONFIG_FILE):
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                return int(data.get("server_port", 5055))
    except Exception:
        pass
    return 5055




def _kill_process_group(pid: int) -> None:
    """Terminate an entire background process group cleanly on startup failure."""
    try:
        os.killpg(os.getpgid(pid), signal.SIGTERM)
    except Exception:
        try:
            os.kill(pid, signal.SIGTERM)
        except Exception:
            pass


def _pid_matches_app(pid: int) -> bool:
    """Guard against PID reuse by verifying /proc/{pid}/cmdline references this app."""
    try:
        cmdline_path = f"/proc/{pid}/cmdline"
        if os.path.isfile(cmdline_path):
            with open(cmdline_path, "rb") as f:
                raw = f.read().replace(b"\x00", b" ").decode("utf-8", errors="ignore")
            return "app.py" in raw or os.path.basename(SCRIPT_PATH) in raw
    except Exception:
        pass
    return True


def get_pid() -> Optional[int]:
    """Retrieve running process ID from .server.pid if valid."""
    if not os.path.isfile(PID_FILE):
        return None
    try:
        with open(PID_FILE, "r", encoding="utf-8") as f:
            pid = int(f.read().strip())
        # Check if process exists and matches python/app.py
        os.kill(pid, 0)
        if not _pid_matches_app(pid):
            try:
                os.remove(PID_FILE)
            except OSError:
                pass
            return None
        return pid
    except (ValueError, OSError, ProcessLookupError):
        # Process dead or stale file
        if os.path.isfile(PID_FILE):
            try:
                os.remove(PID_FILE)
            except OSError:
                pass
        return None


def is_server_healthy(port: int) -> bool:
    """Poll health endpoint to verify server is active and answering requests."""
    url = f"http://127.0.0.1:{port}/api/status"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "ServerManager/1.0"})
        with urllib.request.urlopen(req, timeout=1.5) as resp:
            return resp.status == 200
    except Exception:
        return False


def dispatch_browser(url: str) -> None:
    """Dispatch browser via Termux Chrome, termux-open-url, or xdg-open."""
    # 1. Termux clipboard
    try:
        subprocess.run(["termux-clipboard-set"], input=url.encode("utf-8"), timeout=2, capture_output=True)
    except Exception:
        pass

    # 2. Chrome via Android Activity Manager
    try:
        res = subprocess.run(
            ["am", "start", "-n", "com.android.chrome/com.google.android.apps.chrome.Main", "-d", url],
            timeout=3,
            capture_output=True
        )
        if res.returncode == 0:
            return
    except Exception:
        pass

    # 3. termux-open-url fallback
    try:
        res = subprocess.run(["termux-open-url", url], timeout=3, capture_output=True)
        if res.returncode == 0:
            return
    except Exception:
        pass

    # 4. xdg-open fallback
    try:
        subprocess.run(["xdg-open", url], timeout=3, capture_output=True)
    except Exception:
        pass


def start_server(port: Optional[int] = None, open_browser: bool = True) -> bool:
    """Spawn the Flask server in the background and verify startup."""
    active_port = port or get_configured_port()
    existing_pid = get_pid()

    if existing_pid:
        _ui(f"[INFO] Server is already running with PID {existing_pid}.")
        return True

    _ui(f"[START] Launching Asset Manager on 127.0.0.1:{active_port}...")
    
    log_handle = open(LOG_FILE, "a", encoding="utf-8")
    proc = subprocess.Popen(
        [sys.executable, APP_FILE, "--host", "127.0.0.1", "--port", str(active_port), "--no-browser"],
        stdout=log_handle,
        stderr=subprocess.STDOUT,
        cwd=SCRIPT_PATH,
        start_new_session=True if hasattr(os, "setsid") else None
    )

    with open(PID_FILE, "w", encoding="utf-8") as f:
        f.write(str(proc.pid))

    # Wait and verify health
    url = f"http://127.0.0.1:{active_port}"
    for _ in range(20):
        time.sleep(0.3)
        if is_server_healthy(active_port):
            _ui(f"[SUCCESS] Server active! PID: {proc.pid}")
            _ui(f"[URL] {url}")
            if open_browser:
                _ui("[DISPATCH] Launching browser...")
                dispatch_browser(url)
            return True

    _ui("[ERROR] Server failed to answer health check within timeout.")
    stop_server()
    _pid_fail = get_pid()
    if _pid_fail:
        _kill_process_group(_pid_fail)
    return False


def stop_server() -> bool:
    """Terminate the background server."""
    pid = get_pid()
    if not pid:
        _ui("[INFO] Server is not currently running.")
        if os.path.isfile(PID_FILE):
            os.remove(PID_FILE)
        return True

    _ui(f"[STOP] Terminating server PID {pid}...")
    try:
        os.kill(pid, signal.SIGTERM)
        for _ in range(15):
            time.sleep(0.2)
            try:
                os.kill(pid, 0)
            except OSError:
                break
        else:
            _ui("[WARN] Process did not exit gracefully; sending SIGKILL.")
            os.kill(pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    except Exception as err:
        _ui(f"[ERROR] Failed to stop process {pid}: {err}")

    if os.path.isfile(PID_FILE):
        try:
            os.remove(PID_FILE)
        except OSError:
            pass

    _ui("[SUCCESS] Server stopped.")
    return True


def show_status() -> None:
    """Print the current server status."""
    port = get_configured_port()
    pid = get_pid()
    healthy = is_server_healthy(port) if pid else False

    _ui(DIVIDER_57)
    _ui("   ASSET MANAGER STUDIO - LIFECYCLE CONTROLLER   ")
    _ui(DIVIDER_57)
    _ui(f"  Status:       {'RUNNING' if pid else 'STOPPED'}")
    _ui(f"  Process PID:  {pid if pid else 'None'}")
    _ui(f"  Loopback Port: {port}")
    _ui(f"  Health Check: {'HEALTHY (200 OK)' if healthy else ('DOWN' if pid else 'OFFLINE')}")
    _ui(f"  Log File:     {LOG_FILE}")
    _ui(DIVIDER_57)


def tail_logs(lines: int = 25) -> None:
    """Print the last lines from server.log."""
    if not os.path.isfile(LOG_FILE):
        _ui("[INFO] No log file exists yet.")
        return
    _ui(DIVIDER_57)
    _ui(f"  SERVER LOG TAIL (LAST {lines} LINES)")
    _ui(SUBDIVIDER_57)
    try:
        with open(LOG_FILE, "r", encoding="utf-8") as f:
            all_lines = f.readlines()
            for l in all_lines[-lines:]:
                sys.stdout.write(l)
    except Exception as err:
        _ui(f"[ERROR] Reading log file: {err}")
    _ui(DIVIDER_57)


def interactive_menu() -> None:
    """57-Column portrait terminal interactive control menu."""
    while True:
        show_status()
        _ui("  [1] Start Server & Launch Browser")
        _ui("  [2] Stop Server")
        _ui("  [3] Restart Server")
        _ui("  [4] View Server Logs")
        _ui("  [5] Open Browser URL Directly")
        _ui("  [0] Exit Menu")
        _ui(SUBDIVIDER_57)
        try:
            choice = input("Select an option [0-5]: ").strip()
        except (KeyboardInterrupt, EOFError):
            _ui("\nExiting.")
            break

        if choice == "1":
            start_server()
        elif choice == "2":
            stop_server()
        elif choice == "3":
            stop_server()
            time.sleep(0.5)
            start_server()
        elif choice == "4":
            tail_logs()
        elif choice == "5":
            port = get_configured_port()
            dispatch_browser(f"http://127.0.0.1:{port}")
        elif choice == "0":
            _ui("Exiting.")
            break
        else:
            _ui("[ERROR] Invalid selection.")
        _ui()


def main():
    if len(sys.argv) > 1:
        cmd = sys.argv[1].lower()
        if cmd in ["--start", "start"]:
            start_server()
        elif cmd in ["--stop", "stop"]:
            stop_server()
        elif cmd in ["--restart", "restart"]:
            stop_server()
            time.sleep(0.5)
            start_server()
        elif cmd in ["--status", "status"]:
            show_status()
        elif cmd in ["--logs", "logs"]:
            tail_logs()
        elif cmd in ["--help", "-h"]:
            _ui("Usage: python3 server_manager.py [start|stop|restart|status|logs]")
        else:
            _ui(f"Unknown argument: {cmd}")
    else:
        interactive_menu()


if __name__ == "__main__":
    main()
