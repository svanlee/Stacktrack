#!/usr/bin/env bash
# Builds a standalone Linux executable (dist/stacktrack). Run from the repo root.
# Produces a binary for the OS/architecture you run this ON -- PyInstaller does
# not cross-compile. Run this script on Linux to get a Linux binary.
set -euo pipefail
cd "$(dirname "$0")/.."

python3 -m venv .pkg-venv
.pkg-venv/bin/pip install -q --upgrade pip
.pkg-venv/bin/pip install -q ../PreciousMetal_Coin_Calc  # sibling checkout, real (non-editable) install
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
