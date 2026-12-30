from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.admin_routes import router as admin_router
from app.api.public_routes import router as public_router
from app.core.config import get_settings
from app.core.database import Base, SessionLocal, engine
from app.core.rate_limit import RateLimitMiddleware
from app.seed import seed_database

settings = get_settings()
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("census_mitra")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_database(db)
        logger.info("Census Mitra AI initialized (%s mode, pilot=%s)", settings.effective_llm_mode, settings.pilot_region)
    finally:
        db.close()
    yield


app = FastAPI(
    title="Census Mitra AI API",
    description=(
        "Independent multilingual (Malayalam, English, Kannada) civic-awareness prototype API "
        "piloted for Kasaragod, Kerala. Does NOT collect household census responses, Aadhaar, OTPs, "
        "or confidential census data."
    ),
    version=settings.app_version,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(RateLimitMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {
        "name": settings.app_name,
        "pilot": settings.pilot_region,
        "docs": "/docs",
        "health": "/api/v1/health",
        "notice": "Independent awareness prototype — not an official Census of India service unless authorised.",
    }


@app.get("/health")
def root_health():
    return {"status": "ok", "service": settings.app_name}


app.include_router(public_router, prefix="/api/v1")
app.include_router(admin_router, prefix="/api/v1")
