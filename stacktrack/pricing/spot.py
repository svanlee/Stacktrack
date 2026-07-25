"""Live spot price fetching, ported from the multi-source waterfall in
index.html's fetchPrices(): try each free source in order, sanity-check the
result, and fall back to hardcoded defaults if every source fails.

The Claude web-search fallback from the original app is intentionally not
ported here (AI features are a later roadmap phase) -- this waterfall stops
at the three unauthenticated HTTP sources, then hardcoded fallback prices.
"""

import httpx

FALLBACK_PRICES = {"au": 4015.60, "ag": 58.18, "pt": 1578.0, "pd": 980.0}
TIMEOUT_SECONDS = 5.0


def is_plausible(prices: dict[str, float]) -> bool:
    return prices.get("au", 0) > 1000 and prices.get("ag", 0) > 5


def _fetch_gold_api(client: httpx.Client) -> dict[str, float]:
    symbols = {"ag": "XAG", "au": "XAU", "pt": "XPT", "pd": "XPD"}
    prices = {}
    for metal, symbol in symbols.items():
        resp = client.get(f"https://api.gold-api.com/price/{symbol}", timeout=TIMEOUT_SECONDS)
        resp.raise_for_status()
        prices[metal] = float(resp.json()["price"])
    return prices


def _fetch_goldprice_org(client: httpx.Client) -> dict[str, float]:
    resp = client.get("https://data-asg.goldprice.org/dbXRates/USD", timeout=TIMEOUT_SECONDS)
    resp.raise_for_status()
    item = resp.json()["items"][0]
    return {"au": float(item["xauPrice"]), "ag": float(item["xagPrice"])}


def _fetch_metals_live(client: httpx.Client) -> dict[str, float]:
    resp = client.get(
        "https://api.metals.live/v1/spot/gold,silver,platinum,palladium", timeout=TIMEOUT_SECONDS
    )
    resp.raise_for_status()
    data = resp.json()
    entries = data if isinstance(data, list) else [data]
    prices: dict[str, float] = {}
    name_map = {"gold": "au", "silver": "ag", "platinum": "pt", "palladium": "pd"}
    for entry in entries:
        for name, key in name_map.items():
            if name in entry:
                prices[key] = float(entry[name])
    return prices


_SOURCES = [
    ("gold-api", _fetch_gold_api),
    ("goldprice.org", _fetch_goldprice_org),
    ("metals.live", _fetch_metals_live),
]


def fetch_spot_prices(client: httpx.Client | None = None) -> tuple[dict[str, float], str]:
    """Returns (prices, source_name). Falls back to FALLBACK_PRICES/"fallback"
    if every live source fails or returns an implausible result.
    """
    owns_client = client is None
    client = client or httpx.Client()
    try:
        for source_name, fetch in _SOURCES:
            try:
                prices = fetch(client)
            except Exception:
                continue
            merged = {**FALLBACK_PRICES, **prices}
            if is_plausible(merged):
                return merged, source_name
        return dict(FALLBACK_PRICES), "fallback"
    finally:
        if owns_client:
            client.close()
