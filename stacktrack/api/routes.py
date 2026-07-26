from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from preciousmetal_coin_calc import COIN_REFERENCE, melt_for_coin, melt_from_weight

from ..collectors import collect_spot_prices
from ..config import settings
from ..db.models import CollectionCoin, Holding, SpotPrice, Transaction
from ..db.session import get_session
from ..pricing.spot import fetch_spot_prices
from . import schemas

router = APIRouter()

METAL_CODE = {"silver": "ag", "gold": "au", "platinum": "pt", "palladium": "pd"}


def _latest_prices(session: Session) -> dict[str, SpotPrice]:
    latest: dict[str, SpotPrice] = {}
    rows = session.execute(select(SpotPrice).order_by(SpotPrice.fetched_at.desc())).scalars()
    for row in rows:
        latest.setdefault(row.metal, row)
    return latest


def _is_stale(row: SpotPrice | None) -> bool:
    if row is None:
        return True
    age = (datetime.utcnow() - row.fetched_at).total_seconds()
    return age > settings.spot_price_cache_seconds


@router.get("/coins", response_model=list[schemas.CoinOut])
def list_coins():
    return [
        schemas.CoinOut(key=key, name=coin.name, metal=coin.metal, pure_troy_oz=coin.pure_troy_oz, purity=coin.purity)
        for key, coin in sorted(COIN_REFERENCE.items(), key=lambda kv: kv[1].name)
    ]


@router.get("/spot-prices", response_model=list[schemas.SpotPriceOut])
def get_spot_prices(session: Session = Depends(get_session)):
    latest = _latest_prices(session)
    if not latest or any(_is_stale(row) for row in latest.values()):
        collect_spot_prices(session)
        latest = _latest_prices(session)
    return list(latest.values())


@router.post("/melt", response_model=schemas.MeltResponse)
def calculate_melt_value(payload: schemas.MeltRequest, session: Session = Depends(get_session)):
    spot_price = payload.spot_price
    if payload.coin_key:
        coin = COIN_REFERENCE.get(payload.coin_key)
        if coin is None:
            raise HTTPException(404, f"Unknown coin_key: {payload.coin_key}")
        if spot_price is None:
            code = METAL_CODE[coin.metal]
            latest = _latest_prices(session).get(code)
            if latest is None:
                prices, _ = fetch_spot_prices()
                spot_price = prices[code]
            else:
                spot_price = latest.price
        melt_value = melt_for_coin(payload.coin_key, payload.qty, spot_price)
    elif payload.troy_oz is not None and payload.purity is not None:
        if spot_price is None:
            raise HTTPException(400, "spot_price is required when coin_key is not given")
        melt_value = melt_from_weight(payload.troy_oz, payload.purity, payload.qty, spot_price)
    else:
        raise HTTPException(400, "Provide either coin_key or troy_oz+purity")
    return schemas.MeltResponse(melt_value=melt_value, spot_price_used=spot_price)


# --- Holdings (portfolio) CRUD ---


@router.get("/portfolio", response_model=list[schemas.HoldingOut])
def list_holdings(session: Session = Depends(get_session)):
    return session.execute(select(Holding)).scalars().all()


@router.post("/portfolio", response_model=schemas.HoldingOut, status_code=201)
def create_holding(payload: schemas.HoldingIn, session: Session = Depends(get_session)):
    holding = Holding(**payload.model_dump())
    session.add(holding)
    session.commit()
    session.refresh(holding)
    return holding


@router.delete("/portfolio/{holding_id}", status_code=204)
def delete_holding(holding_id: int, session: Session = Depends(get_session)):
    holding = session.get(Holding, holding_id)
    if holding is None:
        raise HTTPException(404, "Holding not found")
    session.delete(holding)
    session.commit()


# --- Collection (numismatic registry) CRUD ---


@router.get("/collection", response_model=list[schemas.CollectionCoinOut])
def list_collection(session: Session = Depends(get_session)):
    return session.execute(select(CollectionCoin)).scalars().all()


@router.post("/collection", response_model=schemas.CollectionCoinOut, status_code=201)
def create_collection_coin(payload: schemas.CollectionCoinIn, session: Session = Depends(get_session)):
    coin = CollectionCoin(**payload.model_dump())
    session.add(coin)
    session.commit()
    session.refresh(coin)
    return coin


# --- Transactions (closed sales) CRUD ---


@router.get("/transactions", response_model=list[schemas.TransactionOut])
def list_transactions(session: Session = Depends(get_session)):
    return session.execute(select(Transaction)).scalars().all()


@router.post("/transactions", response_model=schemas.TransactionOut, status_code=201)
def create_transaction(payload: schemas.TransactionIn, session: Session = Depends(get_session)):
    transaction = Transaction(**payload.model_dump())
    session.add(transaction)
    session.commit()
    session.refresh(transaction)
    return transaction
