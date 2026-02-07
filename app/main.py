from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.core.config import settings
from app.api import collect
from app.db.init_db import init_db

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize DB on startup
    await init_db()
    yield
    # Cleanup if needed

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan
)

app.include_router(collect.router, prefix=settings.API_V1_STR, tags=["collect"])

@app.get("/")
def root():
    return {"message": "Facebook Reels Winning Pattern Detector API is running"}
