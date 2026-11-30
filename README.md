# shot

A small, reusable screenshot CLI for this machine:

- `terminal`: capture the focused terminal directly by its Hyprland toplevel identifier.
- `window`: capture any focused Hyprland window.
- `screen`: capture the full desktop.
- `web`: capture a web page or local HTML file with headless Playwright.

All commands write PNG files, create missing output directories, and print the resulting absolute path. If no output path is supplied, a uniquely named PNG is written in the current directory.

## Setup

Python dependencies, browser binaries, and the optional local `grim` binary stay inside this project. No global Python packages are needed.

```sh
cd /home/ben/Projects/screenshot
python3 -m venv .venv
.venv/bin/python -m pip install -e .
PLAYWRIGHT_BROWSERS_PATH="$PWD/.playwright-browsers" \
  .venv/bin/python -m playwright install chromium --only-shell
chmod +x shot
```

Desktop capture requires `grim` in `PATH`; window capture uses its `-T` option and Hyprland's `stableId`. On an Arch-based system, the following installs `grim` under this project instead of globally:

```sh
cd /home/ben/Projects/screenshot
mkdir -p .local .cache/pacman
package_url=$(pacman -Sp extra/grim | head -n 1)
curl --fail --location "$package_url" --output .cache/pacman/grim.pkg.tar.zst
bsdtar -xf .cache/pacman/grim.pkg.tar.zst -C .local usr/bin/grim
```

The `shot` launcher automatically uses `.local/usr/bin` and the project-local Playwright browser directory.

## Usage

```sh
./shot terminal /tmp/opencode/screenshots/terminal.png
./shot terminal /tmp/opencode/screenshots/other-terminal.png --delay 3
./shot window /tmp/opencode/screenshots/window.png
./shot screen /tmp/opencode/screenshots/screen.png

./shot web https://example.com /tmp/opencode/screenshots/example.png
./shot web http://localhost:3000 /tmp/opencode/screenshots/app.png \
  --full-page --viewport 1440x1000 --delay 1
./shot web ./index.html /tmp/opencode/screenshots/local.png
./shot web https://example.com /tmp/opencode/screenshots/dark.png \
  --color-scheme dark --wait-for 'main'
```

Run `./shot --help` or `./shot <command> --help` for every option.

## Notes

- `terminal` captures the currently focused terminal. Its class check rejects obvious non-terminals; use `window` for an unrecognized terminal.
- Direct toplevel capture avoids desktop cropping and works correctly with scaled or multiple monitors. Full-screen capture uses `grim` without window selection and should work on compositors supporting `zwlr_screencopy`.
- Playwright waits for page load, then applies `--wait-for` and `--delay` in that order. It does not wait indefinitely for background network activity.

## Tests

```sh
cd /home/ben/Projects/screenshot
.venv/bin/python -m unittest discover -s tests -v
```

## License

This project is released into the public domain under the [Unlicense](LICENSE).
