from sqlalchemy.orm import Session

from ..db.models import SpotPrice
from ..pricing.spot import fetch_spot_prices


def collect_spot_prices(session: Session) -> list[SpotPrice]:
    """Fetches current spot prices and persists a row per metal for history/charting."""
    prices, source = fetch_spot_prices()
    rows = [SpotPrice(metal=metal, price=price, source=source) for metal, price in prices.items()]
    session.add_all(rows)
    session.commit()
    return rows
