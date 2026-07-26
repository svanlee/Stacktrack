@echo off
REM Builds a standalone Windows executable (dist\stacktrack.exe).
REM Must be run ON Windows -- PyInstaller does not cross-compile.
REM Run from the repo root, with a sibling checkout of PreciousMetal_Coin_Calc
REM at ..\PreciousMetal_Coin_Calc (same layout as build_linux.sh expects).
setlocal
cd /d "%~dp0\.."

python -m venv .pkg-venv
.pkg-venv\Scripts\pip install -q --upgrade pip
.pkg-venv\Scripts\pip install -q ..\PreciousMetal_Coin_Calc
.pkg-venv\Scripts\pip install -q .
.pkg-venv\Scripts\pip install -q pyinstaller

if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist stacktrack.spec del stacktrack.spec

.pkg-venv\Scripts\pyinstaller --onefile --name stacktrack ^
  --add-data "stacktrack\dashboard\static;stacktrack\dashboard\static" ^
  --hidden-import uvicorn.logging ^
  --hidden-import uvicorn.loops ^
  --hidden-import uvicorn.loops.auto ^
  --hidden-import uvicorn.protocols ^
  --hidden-import uvicorn.protocols.http ^
  --hidden-import uvicorn.protocols.http.auto ^
  --hidden-import uvicorn.protocols.websockets ^
  --hidden-import uvicorn.protocols.websockets.auto ^
  --hidden-import uvicorn.lifespan ^
  --hidden-import uvicorn.lifespan.on ^
  stacktrack\launcher.py

echo.
echo Built: dist\stacktrack.exe
echo Run it, then open http://127.0.0.1:8756/ (it also opens automatically).
