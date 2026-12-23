from fastapi import FastAPI

from contextlib import asynccontextmanager

from app.api.estimate import router as estimate_router
from app.api.inventory import router as inventory_router
from app.api.repair import router
from app.core.config import Settings
from app.core.database import initialize


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = Settings()
    initialize(settings.db_path)
    app.state.settings = settings
    yield


app = FastAPI(
    lifespan=lifespan,
    title="AutoCare Connect API",
    description=(
        "External business tools for the AutoCare AI "
        "automotive service assistant."
    ),
    version="1.0.0",
)


app.include_router(router)
app.include_router(estimate_router)
app.include_router(inventory_router)


@app.get("/", tags=["General"])
def root():
    return {
        "service": "AutoCare Connect API",
        "version": app.version,
        "documentation": "/docs",
    }


@app.get("/health", tags=["Health"])
def health_check():
    return {
        "status": "healthy",
        "service": "autocare-connect",
    }