# Packaging Stacktrack as a standalone executable

`stacktrack/launcher.py` starts the FastAPI+SQLite backend on
`127.0.0.1:8756`, opens it in the default browser, and stores its database
in `~/.stacktrack/stacktrack.db` (not next to the binary, so it survives
re-runs regardless of where the executable is launched from).

PyInstaller does not cross-compile: it only produces a binary for the OS
and architecture it's run on. There is no way to build a Windows `.exe` or
a macOS `.app` from this Linux sandbox -- each script below must be run on
its target OS.

| Script | Run on | Produces | Built/verified here? |
|---|---|---|---|
| `build_linux.sh` | Linux | `dist/stacktrack` | Yes -- built and smoke-tested end-to-end (health check, `/coins`, dashboard HTML, DB persistence) |
| `build_windows.bat` | Windows | `dist\stacktrack.exe` | No -- needs a Windows machine/CI runner |
| `build_macos.sh` | macOS | `dist/stacktrack` | No -- needs a macOS machine/CI runner |

## Requirements

All three expect a sibling checkout of `PreciousMetal_Coin_Calc` next to
this repo (`../PreciousMetal_Coin_Calc`), same as the dev setup in the main
README -- and install it as a **real** (non-editable) package into a fresh
venv. An editable (`pip install -e`) install uses a `.pth`-based import
hook that PyInstaller's static analysis can't see through, which silently
produces a broken binary (`ModuleNotFoundError: No module named
'preciousmetal_coin_calc'` at runtime, not at build time) -- this bit us
once already; don't reintroduce `-e` here.

## Distribution notes (not yet done)

- **Windows**: an unsigned `.exe` will trigger a SmartScreen warning.
  Needs a code-signing certificate to distribute without that friction.
- **macOS**: an unsigned/unnotarized binary is blocked by Gatekeeper on
  first run. Needs an Apple Developer ID to codesign + notarize for
  smooth distribution; until then, users must right-click → Open once.
- Neither signing/notarization step is set up yet -- these scripts produce
  a working but unsigned binary on each platform.
