#!/usr/bin/env bash
# Builds a standalone macOS executable (dist/stacktrack).
# Must be run ON macOS -- PyInstaller does not cross-compile, and a Linux-built
# binary will not run on macOS (or vice versa).
set -euo pipefail
cd "$(dirname "$0")/.."

python3 -m venv .pkg-venv
.pkg-venv/bin/pip install -q --upgrade pip
.pkg-venv/bin/pip install -q ../PreciousMetal_Coin_Calc
.pkg-venv/bin/pip install -q .
.pkg-venv/bin/pip install -q pyinstaller

rm -rf build dist stacktrack.spec
.pkg-venv/bin/pyinstaller --onefile --name stacktrack \
  --add-data "stacktrack/dashboard/static:stacktrack/dashboard/static" \
  --hidden-import uvicorn.logging \
  --hidden-import uvicorn.loops \
  --hidden-import uvicorn.loops.auto \
  --hidden-import uvicorn.protocols \
  --hidden-import uvicorn.protocols.http \
  --hidden-import uvicorn.protocols.http.auto \
  --hidden-import uvicorn.protocols.websockets \
  --hidden-import uvicorn.protocols.websockets.auto \
  --hidden-import uvicorn.lifespan \
  --hidden-import uvicorn.lifespan.on \
  stacktrack/launcher.py

echo
echo "Built: dist/stacktrack"
echo "Run it, then open http://127.0.0.1:8756/ (it also opens automatically)."
echo "Note: an unsigned/unnotarized binary will be blocked by Gatekeeper on"
echo "first run. Either codesign+notarize it for distribution, or the user"
echo "can right-click > Open once to bypass the warning for personal use."
