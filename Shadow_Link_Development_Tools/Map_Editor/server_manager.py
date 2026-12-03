#!/usr/bin/env python3
# ==============================================================================
# Map Editor Studio Server Manager | Law 13 Background Lifecycle Controller
# Version 1.0.0 | Date Created: 2026-11-25
# Author: Elton Boehnen · boehnenelton2024@gmail.com · github.com/boehnenelton
# License: PolyForm Noncommercial License 1.0.0 (PolyForm-Noncommercial-1.0.0)
# RELATIONAL_ID: MGR_MAP_EDITOR_SERVER_V100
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
    """Read port from config.json or fallback to 5056."""
    try:
        import json
        if os.path.isfile(CONFIG_FILE):
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                return int(data.get("server_port", 5056))
    except Exception:
        pass
    return 5056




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
        os.kill(pid, 0)
        if not _pid_matches_app(pid):
            try:
                os.remove(PID_FILE)
            except OSError:
                pass
            return None
        return pid
    except (ValueError, OSError, ProcessLookupError):
        if os.path.isfile(PID_FILE):
            try:
                os.remove(PID_FILE)
            except OSError:
                pass
        return None


def is_server_healthy(port: int, timeout: float = 1.0) -> bool:
    return is_server_responding(port, timeout=timeout)


def is_server_responding(port: int, timeout: float = 1.0) -> bool:
    """Verify HTTP responsiveness of the server health endpoint."""
    url = f"http://127.0.0.1:{port}/api/status"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "MapEditorServerManager/1.0"})
        with urllib.request.urlopen(req, timeout=timeout) as response:
            return response.status == 200
    except Exception:
        return False


def copy_to_termux_clipboard(text: str) -> bool:
    """Copy URL to Termux clipboard using termux-clipboard-set."""
    try:
        proc = subprocess.Popen(
            ["termux-clipboard-set"],
            stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        proc.communicate(input=text.encode("utf-8"), timeout=2.0)
        return proc.returncode == 0
    except Exception:
        return False


def launch_chrome_tab(url: str) -> bool:
    """Launch URL directly into Chrome via Android Intent."""
    chrome_cmd = [
        "am", "start",
        "-n", "com.android.chrome/com.google.android.apps.chrome.Main",
        "-d", url
    ]
    try:
        res = subprocess.run(chrome_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=4.0)
        if res.returncode == 0:
            return True
    except Exception:
        pass

    # Secondary fallback to termux-open-url
    try:
        res2 = subprocess.run(["termux-open-url", url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=4.0)
        return res2.returncode == 0
    except Exception:
        return False


def start_server(open_browser: bool = True) -> Tuple[bool, str]:
    """Spawn the Flask app asynchronously, track PID, and launch browser."""
    pid = get_pid()
    port = get_configured_port()

    if pid:
        if is_server_responding(port):
            msg = f"Server is already running (PID: {pid}) on http://127.0.0.1:{port}"
            if open_browser:
                copy_to_termux_clipboard(f"http://127.0.0.1:{port}")
                launch_chrome_tab(f"http://127.0.0.1:{port}")
            return True, msg
        else:
            _ui(f"Stale PID {pid} found (not responding). Cleaning up...")
            stop_server()

    # Ensure log file exists
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    log_fd = open(LOG_FILE, "a", encoding="utf-8")

    cmd = [sys.executable, APP_FILE, "--port", str(port)]
    try:
        proc = subprocess.Popen(
            cmd,
            stdout=log_fd,
            stderr=subprocess.STDOUT,
            cwd=SCRIPT_PATH,
            start_new_session=True
        )
    except Exception as exc:
        return False, f"Failed to spawn server process: {exc}"

    # Write PID immediately
    with open(PID_FILE, "w", encoding="utf-8") as f:
        f.write(str(proc.pid))

    # Await server readiness (up to 6 seconds)
    _ui(f"Spawning Map Editor Studio backend (PID: {proc.pid})...")
    ready = False
    for _ in range(12):
        time.sleep(0.5)
        if is_server_responding(port):
            ready = True
            break
        if proc.poll() is not None:
            return False, f"Server process died immediately with code {proc.returncode}. See {LOG_FILE}"

    url = f"http://127.0.0.1:{port}"
    if ready:
        copied = copy_to_termux_clipboard(url)
        launched = False
        if open_browser:
            launched = launch_chrome_tab(url)
        status_note = []
        if copied: status_note.append("URL copied to clipboard")
        if launched: status_note.append("opened in Chrome")
        note_str = f" ({', '.join(status_note)})" if status_note else ""
        return True, f"Map Editor Studio live at {url}{note_str}"
    else:
        _kill_process_group(proc.pid)
        if os.path.isfile(PID_FILE):
            try:
                os.remove(PID_FILE)
            except OSError:
                pass
        return False, f"Server health probe timed out (PID: {proc.pid} terminated). Check {LOG_FILE}"


def stop_server() -> Tuple[bool, str]:
    """Gracefully terminate running server process."""
    pid = get_pid()
    if not pid:
        if os.path.isfile(PID_FILE):
            try: os.remove(PID_FILE)
            except OSError: pass
        return True, "No active server process detected."

    try:
        os.kill(pid, signal.SIGTERM)
        for _ in range(10):
            time.sleep(0.2)
            try:
                os.kill(pid, 0)
            except (OSError, ProcessLookupError):
                break
        else:
            os.kill(pid, signal.SIGKILL)
    except (OSError, ProcessLookupError):
        pass

    if os.path.isfile(PID_FILE):
        try: os.remove(PID_FILE)
        except OSError: pass

    return True, f"Server process (PID: {pid}) stopped."


def print_status() -> None:
    """Print standard 57-column status block."""
    pid = get_pid()
    port = get_configured_port()
    alive = is_server_responding(port) if pid else False

    _ui(DIVIDER_57)
    _ui("   MAP EDITOR STUDIO · LIFECYCLE CONTROLLER")
    _ui(SUBDIVIDER_57)
    _ui(f" Status   : {'ONLINE (Responding)' if alive else ('RUNNING (Unresponsive)' if pid else 'OFFLINE')}")
    _ui(f" PID      : {pid if pid else 'None'}")
    _ui(f" Port     : {port}")
    _ui(f" Local URL: http://127.0.0.1:{port}")
    _ui(f" Log File : {LOG_FILE}")
    _ui(DIVIDER_57)


def view_logs(lines: int = 30) -> None:
    """Display the last N lines of server.log."""
    if not os.path.isfile(LOG_FILE):
        _ui("No log file found.")
        return
    _ui(DIVIDER_57)
    _ui(f"   SERVER LOG TAIL (Last {lines} lines)")
    _ui(SUBDIVIDER_57)
    try:
        with open(LOG_FILE, "r", encoding="utf-8", errors="replace") as f:
            all_lines = f.readlines()
            for line in all_lines[-lines:]:
                sys.stdout.write(line)
    except Exception as exc:
        _ui(f"Error reading log: {exc}")
    _ui(DIVIDER_57)


def interactive_menu() -> None:
    """57-column terminal management menu."""
    while True:
        print_status()
        _ui(" [1] Start Server & Launch Chrome")
        _ui(" [2] Stop Server")
        _ui(" [3] Restart Server")
        _ui(" [4] View Recent Server Logs")
        _ui(" [5] Launch Chrome to Editor URL")
        _ui(" [Q] Quit Controller")
        _ui(SUBDIVIDER_57)
        try:
            choice = input(" Select option [1-5, Q]: ").strip().upper()
        except (KeyboardInterrupt, EOFError):
            _ui()
            break

        if choice == "1":
            ok, msg = start_server(open_browser=True)
            _ui(msg)
        elif choice == "2":
            ok, msg = stop_server()
            _ui(msg)
        elif choice == "3":
            stop_server()
            time.sleep(1)
            ok, msg = start_server(open_browser=True)
            _ui(msg)
        elif choice == "4":
            view_logs()
        elif choice == "5":
            port = get_configured_port()
            url = f"http://127.0.0.1:{port}"
            copy_to_termux_clipboard(url)
            launch_chrome_tab(url)
            _ui(f"Launched {url} in Chrome")
        elif choice in ("Q", "QUIT", "EXIT"):
            _ui("Exiting controller. Server state preserved.")
            break
        else:
            _ui("Invalid selection.")
        time.sleep(0.5)


def main():
    args = sys.argv[1:]
    if not args or args[0] in ("--menu", "-m"):
        interactive_menu()
    elif args[0] in ("--start", "start"):
        no_browser = "--no-browser" in args
        ok, msg = start_server(open_browser=not no_browser)
        _ui(msg)
        sys.exit(0 if ok else 1)
    elif args[0] in ("--stop", "stop"):
        ok, msg = stop_server()
        _ui(msg)
        sys.exit(0 if ok else 1)
    elif args[0] in ("--restart", "restart"):
        stop_server()
        time.sleep(1)
        ok, msg = start_server(open_browser=True)
        _ui(msg)
        sys.exit(0 if ok else 1)
    elif args[0] in ("--status", "status"):
        print_status()
    elif args[0] in ("--logs", "logs"):
        view_logs()
    else:
        _ui(f"Unknown argument: {args[0]}")
        _ui("Usage: server_manager.py [--start|--stop|--restart|--status|--logs|--menu]")
        sys.exit(1)


if __name__ == "__main__":
    main()
