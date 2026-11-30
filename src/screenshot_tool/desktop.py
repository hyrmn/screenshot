"""Hyprland desktop, active-window, and terminal screenshots."""

import json
from pathlib import Path
import shutil
import subprocess
import time
from typing import Any

from . import ScreenshotError

_TERMINAL_MARKERS = (
    "alacritty",
    "foot",
    "ghostty",
    "kitty",
    "konsole",
    "terminal",
    "terminator",
    "tilix",
    "wezterm",
    "xterm",
    "rxvt",
)


def _hyprctl_active_window() -> dict[str, Any]:
    try:
        result = subprocess.run(
            ["hyprctl", "activewindow", "-j"],
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
    except FileNotFoundError as exc:
        raise ScreenshotError("Window capture requires hyprctl from Hyprland.") from exc
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as exc:
        details = getattr(exc, "stderr", "") or str(exc)
        raise ScreenshotError(f"hyprctl activewindow failed: {details.strip()}") from exc

    try:
        window = json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        raise ScreenshotError("hyprctl activewindow returned invalid JSON.") from exc
    if not window:
        raise ScreenshotError("There is no focused window to capture.")
    return window


def is_terminal(window: dict[str, Any]) -> bool:
    names = f"{window.get('class', '')} {window.get('initialClass', '')}".casefold()
    return any(marker in names for marker in _TERMINAL_MARKERS)


def _grim() -> str:
    executable = shutil.which("grim")
    if not executable:
        raise ScreenshotError(
            "Desktop capture requires grim. Install it or follow the project-local setup in README.md."
        )
    return executable


def capture_desktop(kind: str, output: Path, delay: float = 0, timeout: float = 30) -> Path:
    if delay:
        time.sleep(delay)

    command = [_grim(), "-t", "png"]
    if kind in ("terminal", "window"):
        window = _hyprctl_active_window()
        if kind == "terminal" and not is_terminal(window):
            name = window.get("class") or window.get("title") or "unknown"
            raise ScreenshotError(
                f"The focused window ({name!r}) is not recognized as a terminal. "
                "Focus a terminal or use 'shot window'."
            )
        window_id = window.get("stableId")
        if not window_id:
            raise ScreenshotError(
                "The focused window has no Hyprland stableId; direct capture requires "
                "Hyprland's foreign-toplevel identifier support."
            )
        command.extend(["-T", str(window_id)])
    command.append(str(output))

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired as exc:
        raise ScreenshotError(f"grim timed out after {timeout:g} seconds.") from exc
    except OSError as exc:
        raise ScreenshotError(f"Could not run grim: {exc}") from exc
    if result.returncode != 0:
        details = result.stderr.strip() or result.stdout.strip() or "unknown error"
        raise ScreenshotError(f"grim failed: {details}")
    return output
