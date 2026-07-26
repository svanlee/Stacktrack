# Architecture

```
                Spot Price API (gold-api / goldprice.org / metals.live)
                      │
                      ▼
              pricing/spot.py  (waterfall + sanity checks + fallback)
                      │
                      ▼
           collectors/spot_price_collector.py
                      │
                      ▼
             db/models.py — SpotPrice (SQLite)
                      │
                      ▼
              api/routes.py (FastAPI)
                      │
        ┌─────────────┼───────────────────┬───────────────────────────────┐
        │             │                   │                               │
   /spot-prices     /melt   /portfolio, /collection, /transactions   dashboard/static/index.html ("/")
```

## Component responsibilities

- **pricing/** — melt/premium math (via the `preciousmetal_coin_calc` package) and the live spot price waterfall.
- **collectors/** — fetch external data and persist it. Currently just spot prices; dealer/eBay/Reddit collectors are future phases.
- **db/** — SQLAlchemy models + SQLite session management. Schema mirrors the original HTML app's localStorage shape (`Holding` = `assay_holdings`, `CollectionCoin` = `assay_collection`, `Transaction` = `assay_flips`) so a data migration path is direct.
- **api/** — FastAPI routes and Pydantic schemas, including `/coins` (the `preciousmetal_coin_calc` reference table) for populating pickers.
- **ai/** — stub only. Coin recognition, market summaries (roadmap Phase 3).
- **dashboard/** — a static single-page dashboard (`dashboard/static/index.html`) served by the FastAPI app itself at `/` — spot ticker, portfolio summary/breakdown, holdings CRUD, melt calculator, sale history. No separate process or build step, same zero-dependency approach as `index.html`. (The original roadmap doc suggested Streamlit; this uses a static page instead to avoid the extra dependency and process.)

## Current scope

This is the Phase 1 backend skeleton plus the pricing/db slice of Phase 2, plus a working dashboard UI: melt/premium calculations, live spot prices with fallback, CRUD persistence for portfolio/collection/transactions, and a browser UI for all of it. The existing `index.html` frontend is untouched and still works standalone (localStorage + direct Claude API calls) — it does not call this backend; the new dashboard at `/` is a separate, parallel UI backed by this API.

Deferred to later phases: dealer/eBay/Reddit collectors, AI coin recognition and market summaries, alerts (Discord/Telegram/email/SMS), Docker packaging, user accounts/cloud sync, and rewiring `index.html` to consume this API instead of localStorage.
