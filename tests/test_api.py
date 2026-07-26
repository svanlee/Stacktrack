import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import stacktrack.api.routes as routes_module
import stacktrack.collectors.spot_price_collector as collector_module
from stacktrack.app import app
from stacktrack.db.models import Base
from stacktrack.db.session import get_session


@pytest.fixture
def client(monkeypatch):
    # StaticPool keeps one shared connection alive across threads -- FastAPI runs
    # sync routes in a worker thread pool, and a plain :memory: DB is otherwise
    # per-connection, so each thread would see a separate empty database.
    engine = create_engine(
        "sqlite:///:memory:", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    test_session = sessionmaker(bind=engine)

    def override_get_session():
        session = test_session()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_session] = override_get_session
    fake_prices = lambda: ({"au": 4000.0, "ag": 32.0, "pt": 1500.0, "pd": 1000.0}, "test")
    monkeypatch.setattr(routes_module, "fetch_spot_prices", fake_prices)
    monkeypatch.setattr(collector_module, "fetch_spot_prices", fake_prices)
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_root_serves_dashboard_html(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert "text/html" in resp.headers["content-type"]


def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_list_coins(client):
    resp = client.get("/coins")
    assert resp.status_code == 200
    keys = {c["key"] for c in resp.json()}
    assert "american_silver_eagle" in keys
    assert "morgan_dollar" in keys


def test_spot_prices_populates_from_source(client):
    resp = client.get("/spot-prices")
    assert resp.status_code == 200
    metals = {row["metal"] for row in resp.json()}
    assert metals == {"au", "ag", "pt", "pd"}


def test_melt_by_coin_key(client):
    client.get("/spot-prices")  # seed prices
    resp = client.post("/melt", json={"coin_key": "american_silver_eagle", "qty": 1})
    assert resp.status_code == 200
    assert resp.json()["melt_value"] == pytest.approx(32.0)


def test_melt_unknown_coin(client):
    resp = client.post("/melt", json={"coin_key": "not_a_coin", "qty": 1})
    assert resp.status_code == 404


def test_melt_by_weight_requires_spot_price(client):
    resp = client.post("/melt", json={"troy_oz": 1.0, "purity": 0.999, "qty": 1})
    assert resp.status_code == 400


def test_portfolio_crud(client):
    resp = client.post(
        "/portfolio",
        json={
            "metal": "ag",
            "name": "Morgan Dollar",
            "ozt": 0.7735,
            "purity": 0.9,
            "qty": 1,
            "cost": 25.0,
            "date": "2026-01-01",
            "notes": "",
        },
    )
    assert resp.status_code == 201
    holding_id = resp.json()["id"]

    resp = client.get("/portfolio")
    assert len(resp.json()) == 1

    resp = client.delete(f"/portfolio/{holding_id}")
    assert resp.status_code == 204
