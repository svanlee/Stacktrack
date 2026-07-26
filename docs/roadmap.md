# Roadmap

## Phase 1 — Foundation ✅ (this pass)

- Professional README, architecture doc, repo scaffolding
- GitHub Actions CI (pytest)
- Unit tests

## Phase 2 — Data & pricing (partial ✅ this pass, rest upcoming)

- ✅ Live spot prices (multi-source waterfall + fallback)
- ✅ SQLite persistence for holdings/collection/transactions/spot prices
- ✅ Melt/premium calculations via `preciousmetal_coin_calc`
- ⬜ eBay / Reddit / dealer-website collectors
- ⬜ Portfolio analytics beyond basic CRUD

## Phase 3 — AI (upcoming)

- AI market summaries
- Coin recognition (Claude Vision)
- Fake listing detection

## Phase 4 — Dashboard & alerts (partial ✅ this pass, rest upcoming)

- ✅ Dashboard UI (static single-page app served at `/`: spot ticker, portfolio summary, holdings CRUD, melt calculator, sale history)
- ⬜ Historical charts
- ⬜ Discord / Telegram / email / SMS alerts
- ⬜ Mobile support

## Phase 5 — Platform (upcoming)

- Docker deployment
- User accounts / cloud sync
- Multi-user support
- Rewire `index.html` (or a new frontend) to consume this API instead of localStorage
