"""Web page screenshots using Playwright."""

from pathlib import Path

from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import sync_playwright

from . import ScreenshotError


def normalize_url(value: str) -> str:
    path = Path(value).expanduser()
    if path.is_file():
        return path.resolve().as_uri()
    if value.startswith(("http://", "https://", "file://", "data:", "about:")):
        return value
    if value.startswith(("localhost", "127.0.0.1", "[::1]")):
        return f"http://{value}"
    return f"https://{value}"


def capture_web(
    url: str,
    output: Path,
    *,
    browser_name: str = "chromium",
    viewport: tuple[int, int] = (1440, 1000),
    full_page: bool = False,
    delay: float = 0,
    wait_for: str | None = None,
    color_scheme: str = "no-preference",
    timeout: float = 30,
) -> Path:
    try:
        with sync_playwright() as playwright:
            browser_type = getattr(playwright, browser_name)
            browser = browser_type.launch(headless=True)
            try:
                context = browser.new_context(
                    viewport={"width": viewport[0], "height": viewport[1]},
                    color_scheme=color_scheme,
                )
                page = context.new_page()
                page.goto(
                    normalize_url(url),
                    wait_until="load",
                    timeout=timeout * 1000,
                )
                if wait_for:
                    page.locator(wait_for).first.wait_for(
                        state="visible", timeout=timeout * 1000
                    )
                if delay:
                    page.wait_for_timeout(delay * 1000)
                page.screenshot(path=str(output), full_page=full_page, type="png")
            finally:
                browser.close()
    except PlaywrightError as exc:
        hint = ""
        if "Executable doesn't exist" in str(exc):
            hint = (
                "\nInstall the project-local browser with: "
                "cd /home/ben/Projects/screenshot && "
                "PLAYWRIGHT_BROWSERS_PATH=\"$PWD/.playwright-browsers\" "
                ".venv/bin/python -m playwright install chromium"
            )
        raise ScreenshotError(f"Web capture failed: {exc}{hint}") from exc
    return output
