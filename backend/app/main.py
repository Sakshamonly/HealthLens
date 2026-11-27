from contextlib import asynccontextmanager
import os
from pathlib import Path
import sys

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import httpx

BACKEND_ROOT = Path(__file__).resolve().parents[2]
AIML_ROOT = Path(
    os.environ.get("HEALTHLENS_AIML_PATH", str(BACKEND_ROOT / "aiml"))
).resolve()
if str(AIML_ROOT) not in sys.path:
    sys.path.insert(0, str(AIML_ROOT))

from app.routes.reports import router as reports_router
from app.routes.auth import router as auth_router
from app.services.report_store import ReportStore
from app.services.aiml_bridge import AIML_ROOT
from app.schemas import HealthResponse
from app.services.local_auth import DEFAULT_DATABASE_PATH, LocalAuthStore


@asynccontextmanager
async def lifespan(app: FastAPI):
    production = (
        os.getenv("APP_ENV", "development").lower() == "production"
        or os.getenv("RENDER", "").lower() == "true"
    )
    auth_mode = os.getenv("HEALTHLENS_AUTH_MODE", "local").lower()
    if auth_mode not in ("local", "supabase"):
        raise RuntimeError("HEALTHLENS_AUTH_MODE must be 'local' or 'supabase'.")
    if production and auth_mode != "supabase":
        raise RuntimeError("Production deployments must use Supabase authentication.")

    database_url = os.getenv("DATABASE_URL")
    supabase_url = os.getenv("SUPABASE_URL")
    publishable_key = os.getenv("SUPABASE_PUBLISHABLE_KEY")
    if production and not all((database_url, supabase_url, publishable_key)):
        raise RuntimeError(
            "Production requires DATABASE_URL, SUPABASE_URL, and "
            "SUPABASE_PUBLISHABLE_KEY."
        )
    if production and not os.getenv("HEALTHLENS_CORS_ORIGINS"):
        raise RuntimeError("Production requires HEALTHLENS_CORS_ORIGINS.")

    database_path = Path(
        os.getenv("HEALTHLENS_DB_PATH", str(DEFAULT_DATABASE_PATH))
    ).expanduser().resolve()
    app.state.auth_mode = auth_mode
    app.state.auth_store = (
        LocalAuthStore(database_path) if auth_mode == "local" else None
    )
    store = (
        ReportStore(sqlite_path=database_path)
        if auth_mode == "local"
        else ReportStore(database_url=database_url)
    )
    app.state.report_store = store
    app.state.auth_http_client = httpx.AsyncClient(timeout=8)
    try:
        yield
    finally:
        await app.state.auth_http_client.aclose()
        store.close()


app = FastAPI(
    title="HealthLens API",
    description="Account-scoped API for HealthLens laboratory report processing.",
    version="0.1.0",
    lifespan=lifespan,
)

origins = [
    origin.strip()
    for origin in os.getenv(
        "HEALTHLENS_CORS_ORIGINS",
        "http://localhost:3000,http://127.0.0.1:3000",
    ).split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["DELETE", "GET", "POST"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.get("/health", response_model=HealthResponse)
def health():
    return HealthResponse(
        aiml_available=(AIML_ROOT / "src" / "pipeline.py").is_file(),
        database_available=bool(
            getattr(app.state, "report_store", None)
            and (
                app.state.report_store.pool
                or app.state.report_store.sqlite_path
            )
        ),
    )


app.include_router(reports_router)
app.include_router(auth_router)
