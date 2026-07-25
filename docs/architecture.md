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
        ┌─────────────┼──────────────┐
        │             │              │
   /spot-prices     /melt      /portfolio, /collection, /transactions
```

## Component responsibilities

- **pricing/** — melt/premium math (via the `preciousmetal_coin_calc` package) and the live spot price waterfall.
- **collectors/** — fetch external data and persist it. Currently just spot prices; dealer/eBay/Reddit collectors are future phases.
- **db/** — SQLAlchemy models + SQLite session management. Schema mirrors the original HTML app's localStorage shape (`Holding` = `assay_holdings`, `CollectionCoin` = `assay_collection`, `Transaction` = `assay_flips`) so a data migration path is direct.
- **api/** — FastAPI routes and Pydantic schemas.
- **ai/** — stub only. Coin recognition, market summaries (roadmap Phase 3).
- **dashboard/** — stub only. Streamlit UI (roadmap Phase 4).

## Current scope

This is the Phase 1 backend skeleton plus the pricing/db slice of Phase 2: melt/premium calculations, live spot prices with fallback, and CRUD persistence for portfolio/collection/transactions. The existing `index.html` frontend is untouched and still works standalone (localStorage + direct Claude API calls) — it does not yet call this backend.

Deferred to later phases: dealer/eBay/Reddit collectors, AI coin recognition and market summaries, alerts (Discord/Telegram/email/SMS), the Streamlit dashboard UI, Docker packaging, user accounts/cloud sync, and rewiring `index.html` to consume this API instead of localStorage.
