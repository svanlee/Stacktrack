import httpx

from stacktrack.pricing.spot import FALLBACK_PRICES, fetch_spot_prices, is_plausible


def test_is_plausible():
    assert is_plausible({"au": 4000, "ag": 32})
    assert not is_plausible({"au": 4000, "ag": 1})
    assert not is_plausible({"au": 5, "ag": 32})


def test_gold_api_success():
    prices = {"XAG": 32.5, "XAU": 4000.0, "XPT": 1500.0, "XPD": 1000.0}

    def handler(request: httpx.Request) -> httpx.Response:
        symbol = request.url.path.rsplit("/", 1)[-1]
        return httpx.Response(200, json={"price": prices[symbol]})

    client = httpx.Client(transport=httpx.MockTransport(handler))
    result, source = fetch_spot_prices(client)
    assert source == "gold-api"
    assert result["au"] == 4000.0
    assert result["ag"] == 32.5


def test_falls_back_to_second_source_when_first_fails():
    def handler(request: httpx.Request) -> httpx.Response:
        if "gold-api.com" in request.url.host:
            return httpx.Response(500)
        if "goldprice.org" in request.url.host:
            return httpx.Response(200, json={"items": [{"xauPrice": 4100.0, "xagPrice": 33.0}]})
        return httpx.Response(500)

    client = httpx.Client(transport=httpx.MockTransport(handler))
    result, source = fetch_spot_prices(client)
    assert source == "goldprice.org"
    assert result["au"] == 4100.0
    assert result["ag"] == 33.0
    # platinum/palladium not provided by this source -- fallback values retained
    assert result["pt"] == FALLBACK_PRICES["pt"]


def test_falls_back_to_hardcoded_when_all_sources_fail():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(500)

    client = httpx.Client(transport=httpx.MockTransport(handler))
    result, source = fetch_spot_prices(client)
    assert source == "fallback"
    assert result == FALLBACK_PRICES
