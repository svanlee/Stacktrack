"""Entry point for the packaged desktop app: starts the API+dashboard on
localhost and opens it in the default browser. Used by PyInstaller builds
(see packaging/) -- not needed for normal `uvicorn stacktrack.app:app` dev use.
"""

import os
import threading
import webbrowser
from pathlib import Path

HOST = "127.0.0.1"
PORT = 8756


def _data_dir() -> Path:
    data_dir = Path.home() / ".stacktrack"
    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir


def main() -> None:
    # Must happen before importing the app: config.py reads this env var at
    # import time, and a packaged binary's cwd is not a place to keep a DB.
    os.environ.setdefault("STACKTRACK_DATABASE_URL", f"sqlite:///{_data_dir() / 'stacktrack.db'}")

    import uvicorn

    # Absolute import, not relative: PyInstaller runs this file as a
    # top-level __main__ script with no parent package, so `from .app`
    # would fail with "attempted relative import with no known parent package".
    from stacktrack.app import app

    url = f"http://{HOST}:{PORT}/"
    threading.Timer(1.2, lambda: webbrowser.open(url)).start()
    print(f"Stacktrack running at {url} (Ctrl+C to stop)")
    uvicorn.run(app, host=HOST, port=PORT, log_level="warning")


if __name__ == "__main__":
    main()
