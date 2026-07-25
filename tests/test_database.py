from datetime import date

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from stacktrack.db.models import Base, CollectionCoin, Holding, SpotPrice, Transaction


@pytest.fixture
def session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    with Session(engine) as s:
        yield s


def test_holding_roundtrip(session):
    holding = Holding(metal="ag", name="Morgan Dollar", ozt=0.7735, purity=0.900, qty=5, cost=25.0, date=date.today())
    session.add(holding)
    session.commit()
    fetched = session.get(Holding, holding.id)
    assert fetched.name == "Morgan Dollar"
    assert fetched.qty == 5


def test_collection_coin_links_to_holding(session):
    holding = Holding(metal="au", name="Gold Eagle", ozt=1.0909, purity=0.9167, qty=1, cost=4000, date=date.today())
    session.add(holding)
    session.commit()

    coin = CollectionCoin(
        name="Gold Eagle", metal="au", grade="MS70", date=date.today(), owned_holding_id=holding.id
    )
    session.add(coin)
    session.commit()

    fetched = session.get(CollectionCoin, coin.id)
    assert fetched.owned_holding_id == holding.id


def test_transaction_roundtrip(session):
    txn = Transaction(name="Morgan Dollar", metal="ag", qty=1, buy=25.0, sell=32.0, date=date.today())
    session.add(txn)
    session.commit()
    fetched = session.get(Transaction, txn.id)
    assert fetched.sell == 32.0


def test_spot_price_roundtrip(session):
    price = SpotPrice(metal="ag", price=32.5, source="gold-api")
    session.add(price)
    session.commit()
    fetched = session.get(SpotPrice, price.id)
    assert fetched.price == 32.5
    assert fetched.fetched_at is not None
