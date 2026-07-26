# Stacktrack

AI-powered precious metals and coin intelligence platform — scan, value,
and track your stack.

This repo now has two things in it:

1. **`index.html`** — the original single-file HTML/JS app (zero backend,
   localStorage, calls Claude Vision directly from the browser). Still
   fully working standalone; open it in any modern browser or host it on
   GitHub Pages / Netlify. Untouched by the backend work below.
2. **`stacktrack/`** — a new Python backend (FastAPI + SQLite) being built
   out per `docs/roadmap.md`, reusing the melt/premium/purity logic from
   `preciousmetal_coin_calc` instead of duplicating it. See
   `docs/architecture.md` for the current scope and what's still deferred.

## Features (index.html, deployed today)
- AI coin scanner (Claude Vision) — ID, grade, melt value, retail range
- Live spot price tracking (gold, silver, platinum)
- Portfolio tracker with cost basis and P&L
- Coin collection registry with photo storage
- Sell/flip tracker for buy/sell tracking

## Backend quick start

Requires a sibling checkout of `svanlee/PreciousMetal_Coin_Calc` (the
`preciousmetal_coin_calc` package isn't published to PyPI yet):

```bash
git clone https://github.com/svanlee/PreciousMetal_Coin_Calc
git clone https://github.com/svanlee/Stacktrack
cd Stacktrack
pip install -r requirements.txt
pytest
uvicorn stacktrack.app:app --reload
```

Open `http://localhost:8000/` for the dashboard (spot ticker, portfolio
summary, holdings, melt calculator, sale history). The API itself is at
`GET /spot-prices`, `POST /melt`, `GET /coins`, and CRUD endpoints for
`/portfolio`, `/collection`, `/transactions` — see `stacktrack/api/routes.py`.

## Deploy the standalone app
Open `index.html` in any modern browser, or host on GitHub Pages /
Netlify for mobile access via "Add to Home Screen."

## Standalone executable

`packaging/` builds the backend + dashboard into a single double-click
executable (no Python install needed) via PyInstaller. PyInstaller doesn't
cross-compile, so each script must run on its target OS -- see
`packaging/README.md` for what's actually been built/tested vs. what
still needs a Windows/macOS machine to build, plus code-signing notes for
distribution.

Built and maintained by [Scott Van Leeuwen](https://github.com/svanlee).
