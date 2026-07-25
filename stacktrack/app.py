from contextlib import asynccontextmanager

from fastapi import FastAPI

from .api.routes import router
from .db.session import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Stacktrack API", lifespan=lifespan)
app.include_router(router)


@app.get("/")
def root():
    return {"name": "Stacktrack API", "status": "ok"}
