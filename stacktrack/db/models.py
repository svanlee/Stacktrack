"""SQLAlchemy models mirroring the data currently kept in the HTML app's
localStorage (assay_holdings, assay_collection, assay_flips, assay_prices),
so migrating existing exported JSON is a straightforward mapping later.
"""

from datetime import date as date_, datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Holding(Base):
    __tablename__ = "holdings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    metal: Mapped[str] = mapped_column(String(2))
    name: Mapped[str] = mapped_column(String(255))
    ozt: Mapped[float] = mapped_column(Float)
    purity: Mapped[float] = mapped_column(Float)
    qty: Mapped[int] = mapped_column(Integer, default=1)
    cost: Mapped[float] = mapped_column(Float, default=0.0)
    date: Mapped[date_] = mapped_column(default=date_.today)
    notes: Mapped[str] = mapped_column(Text, default="")


class CollectionCoin(Base):
    __tablename__ = "collection_coins"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255))
    year: Mapped[str] = mapped_column(String(16), default="")
    mint: Mapped[str] = mapped_column(String(16), default="")
    metal: Mapped[str] = mapped_column(String(2))
    denom: Mapped[str] = mapped_column(String(64), default="")
    grade: Mapped[str] = mapped_column(String(16), default="")
    service: Mapped[str] = mapped_column(String(16), default="raw")
    cert: Mapped[str] = mapped_column(String(64), default="")
    variety: Mapped[str] = mapped_column(String(255), default="")
    notes: Mapped[str] = mapped_column(Text, default="")
    cost: Mapped[float] = mapped_column(Float, default=0.0)
    ask: Mapped[float] = mapped_column(Float, default=0.0)
    date: Mapped[date_] = mapped_column(default=date_.today)
    obv_photo: Mapped[str | None] = mapped_column(Text, nullable=True)
    rev_photo: Mapped[str | None] = mapped_column(Text, nullable=True)
    slab_photo: Mapped[str | None] = mapped_column(Text, nullable=True)
    ai_val_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    ai_value: Mapped[float | None] = mapped_column(Float, nullable=True)
    owned_holding_id: Mapped[int | None] = mapped_column(ForeignKey("holdings.id"), nullable=True)


class Transaction(Base):
    """A closed sale (the HTML app's 'flips' ledger)."""

    __tablename__ = "transactions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255))
    metal: Mapped[str] = mapped_column(String(2))
    qty: Mapped[int] = mapped_column(Integer, default=1)
    buy: Mapped[float] = mapped_column(Float)
    sell: Mapped[float | None] = mapped_column(Float, nullable=True)
    date: Mapped[date_] = mapped_column(default=date_.today)


class SpotPrice(Base):
    __tablename__ = "spot_prices"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    metal: Mapped[str] = mapped_column(String(2))
    price: Mapped[float] = mapped_column(Float)
    source: Mapped[str] = mapped_column(String(32), default="unknown")
    fetched_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
