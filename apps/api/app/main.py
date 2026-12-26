from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import inspect, text

from app.core.config import get_settings
from app.core.database import Base, SessionLocal, engine
from app.models import entities  # noqa: F401
from app.routers import (
    auth,
    charaka,
    content_ai,
    dashboard,
    ecosystem,
    fitness_yoga,
    health_card,
    mental_reflections,
    nutrition,
    routines,
)
from app.seed import seed_database

settings = get_settings()


def _ensure_profile_columns() -> None:
    """Safely add new optional columns on existing local databases."""
    inspector = inspect(engine)
    tables = set(inspector.get_table_names())
    with engine.begin() as conn:
        if "user_profiles" in tables:
            existing = {col["name"] for col in inspector.get_columns("user_profiles")}
            for col_name, col_type in [
                ("bio", "TEXT"),
                ("religion", "VARCHAR(80)"),
                ("avatar_storage_key", "VARCHAR(255)"),
                ("avatar_mime_type", "VARCHAR(60)"),
                ("monthly_food_budget_inr", "INTEGER"),
            ]:
                if col_name not in existing:
                    conn.execute(text(f"ALTER TABLE user_profiles ADD COLUMN {col_name} {col_type}"))
        if "recipes" in tables:
            r_existing = {col["name"] for col in inspector.get_columns("recipes")}
            if "image_url" not in r_existing:
                conn.execute(text("ALTER TABLE recipes ADD COLUMN image_url VARCHAR(300)"))
            if "created_by_user_id" not in r_existing:
                conn.execute(text("ALTER TABLE recipes ADD COLUMN created_by_user_id VARCHAR(36)"))


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    _ensure_profile_columns()
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="Swastha Assist API",
    description=(
        "REST API for Swastha Assist — personalized preventive healthcare and holistic wellness platform. "
        "Educational wellness guidance only; not a replacement for qualified healthcare professionals."
    ),
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def security_headers_middleware(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
    return response


prefix = settings.API_V1_PREFIX
app.include_router(auth.router, prefix=prefix)
app.include_router(dashboard.router, prefix=prefix)
app.include_router(routines.router, prefix=prefix)
app.include_router(nutrition.router, prefix=prefix)
app.include_router(fitness_yoga.router, prefix=prefix)
app.include_router(mental_reflections.router, prefix=prefix)
app.include_router(health_card.router, prefix=prefix)
app.include_router(content_ai.router, prefix=prefix)
app.include_router(charaka.router, prefix=prefix)
app.include_router(ecosystem.router, prefix=prefix)


@app.get("/")
def root():
    return {
        "name": settings.APP_NAME,
        "tagline": "Ancient wisdom. Modern wellness.",
        "api_prefix": prefix,
        "docs": "/docs",
    }
