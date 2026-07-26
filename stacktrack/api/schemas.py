from datetime import date, datetime

from pydantic import BaseModel, ConfigDict


class HoldingIn(BaseModel):
    metal: str
    name: str
    ozt: float
    purity: float
    qty: int = 1
    cost: float = 0.0
    date: date
    notes: str = ""


class HoldingOut(HoldingIn):
    model_config = ConfigDict(from_attributes=True)
    id: int


class CollectionCoinIn(BaseModel):
    name: str
    year: str = ""
    mint: str = ""
    metal: str
    denom: str = ""
    grade: str = ""
    service: str = "raw"
    cert: str = ""
    variety: str = ""
    notes: str = ""
    cost: float = 0.0
    ask: float = 0.0
    date: date
    owned_holding_id: int | None = None


class CollectionCoinOut(CollectionCoinIn):
    model_config = ConfigDict(from_attributes=True)
    id: int


class TransactionIn(BaseModel):
    name: str
    metal: str
    qty: int = 1
    buy: float
    sell: float | None = None
    date: date


class TransactionOut(TransactionIn):
    model_config = ConfigDict(from_attributes=True)
    id: int


class SpotPriceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    metal: str
    price: float
    source: str
    fetched_at: datetime


class MeltRequest(BaseModel):
    coin_key: str | None = None
    troy_oz: float | None = None
    purity: float | None = None
    qty: int = 1
    spot_price: float | None = None


class MeltResponse(BaseModel):
    melt_value: float
    spot_price_used: float


class CoinOut(BaseModel):
    key: str
    name: str
    metal: str
    pure_troy_oz: float
    purity: float
