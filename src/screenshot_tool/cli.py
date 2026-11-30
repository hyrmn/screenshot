"""Command-line interface for the screenshot utility."""

import argparse
from datetime import datetime
from pathlib import Path
import re

from . import ScreenshotError, __version__
from .desktop import capture_desktop
from .web import capture_web


def _nonnegative(value: str) -> float:
    number = float(value)
    if number < 0:
        raise argparse.ArgumentTypeError("must be zero or greater")
    return number


def _positive(value: str) -> float:
    number = float(value)
    if number <= 0:
        raise argparse.ArgumentTypeError("must be greater than zero")
    return number


def _viewport(value: str) -> tuple[int, int]:
    match = re.fullmatch(r"(\d+)[x,](\d+)", value)
    if not match or int(match.group(1)) == 0 or int(match.group(2)) == 0:
        raise argparse.ArgumentTypeError("use WIDTHxHEIGHT, for example 1440x1000")
    return int(match.group(1)), int(match.group(2))


def _output(value: str | None, kind: str) -> Path:
    if value:
        path = Path(value).expanduser()
    else:
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
        path = Path.cwd() / f"{kind}-{timestamp}.png"
    if path.suffix.casefold() != ".png":
        raise ScreenshotError("The output filename must end in .png.")
    path = path.resolve()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        raise ScreenshotError(f"Could not create the output directory: {exc}") from exc
    return path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="shot", description="Capture Hyprland desktops, windows, terminals, and web pages."
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    subparsers = parser.add_subparsers(dest="command", required=True)

    for kind, help_text in (
        ("terminal", "capture the focused terminal"),
        ("window", "capture the focused window"),
        ("screen", "capture the full desktop"),
    ):
        subparser = subparsers.add_parser(kind, help=help_text)
        subparser.add_argument("output", nargs="?", help="output PNG (default: unique file in cwd)")
        subparser.add_argument("--delay", type=_nonnegative, default=0, help="seconds to wait first")
        subparser.add_argument("--timeout", type=_positive, default=30, help="capture timeout in seconds")

    web = subparsers.add_parser("web", help="capture a web page with Playwright")
    web.add_argument("url", help="http(s) URL or local HTML file")
    web.add_argument("output", nargs="?", help="output PNG (default: unique file in cwd)")
    web.add_argument("--full-page", action="store_true", help="capture the full scrollable page")
    web.add_argument("--viewport", type=_viewport, default=(1440, 1000), metavar="WIDTHxHEIGHT")
    web.add_argument("--delay", type=_nonnegative, default=0, help="seconds to wait after loading")
    web.add_argument("--wait-for", metavar="CSS_SELECTOR", help="wait for a visible element")
    web.add_argument(
        "--browser", choices=("chromium", "firefox", "webkit"), default="chromium"
    )
    web.add_argument(
        "--color-scheme",
        choices=("no-preference", "light", "dark"),
        default="no-preference",
    )
    web.add_argument("--timeout", type=_positive, default=30, help="navigation/wait timeout")
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    try:
        output = _output(args.output, args.command)
        if args.command == "web":
            capture_web(
                args.url,
                output,
                browser_name=args.browser,
                viewport=args.viewport,
                full_page=args.full_page,
                delay=args.delay,
                wait_for=args.wait_for,
                color_scheme=args.color_scheme,
                timeout=args.timeout,
            )
        else:
            capture_desktop(args.command, output, delay=args.delay, timeout=args.timeout)
    except ScreenshotError as exc:
        parser.exit(1, f"shot: error: {exc}\n")
    except KeyboardInterrupt:
        parser.exit(130, "shot: cancelled\n")
    print(output)


if __name__ == "__main__":
    main()
