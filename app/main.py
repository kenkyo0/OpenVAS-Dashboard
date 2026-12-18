from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.config import Settings
from app.db import Base, engine
from app.routers import admin, dashboard, findings, reports


settings = Settings.from_env()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # The router imports above also load the SQLAlchemy models.
    # Creates missing tables, does not migrate existing tables.
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title=settings.app_name,
    lifespan=lifespan,
)

app.mount(
    "/static",
    StaticFiles(directory="app/static"),
    name="static",
)

app.include_router(dashboard.router)
app.include_router(findings.router)
#app.include_router(reports.router)
app.include_router(admin.router)
