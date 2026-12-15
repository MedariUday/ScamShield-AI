"""
ScamShield AI — FastAPI Application Entry Point.

Configures CORS, MongoDB lifecycle, ML model preloading, centralized error
handling, Swagger/OpenAPI documentation, and all REST API routers.
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pymongo.errors import PyMongoError

from app.config.settings import settings
from app.database.mongodb import close_mongo_connection, connect_to_mongo
from app.routes import admin, auth, dashboard, history, reports, scan
from app.services.scanner_service import ml_service

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("scamshield.main")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize MongoDB connection and preload trained ML models at startup."""
    connect_to_mongo()
    try:
        ml_service.load_models()
        logger.info("ML prediction models loaded successfully from %s", settings.ML_MODELS_DIR)
    except FileNotFoundError as exc:
        logger.warning("ML models not preloaded: %s", exc)
    yield
    close_mongo_connection()


app = FastAPI(
    title="ScamShield AI API",
    description=(
        "AI-Powered Online Scam, Phishing Message, Fraudulent Email & Malicious URL "
        "Detection Platform REST API."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# Configure CORS strictly for allowed frontend origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- Centralized Exception Handlers ---
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = []
    for err in exc.errors():
        field = ".".join(str(loc) for loc in err["loc"] if loc != "body")
        msg = err.get("msg", "Invalid input")
        if msg.startswith("Value error, "):
            msg = msg.replace("Value error, ", "", 1)
        errors.append({"field": field, "message": msg})
    first_msg = errors[0]["message"] if errors else "Validation error"
    return JSONResponse(
        status_code=422,
        content={"detail": first_msg, "errors": errors},
    )


@app.exception_handler(PyMongoError)
async def mongo_exception_handler(request: Request, exc: PyMongoError):
    logger.exception("Database operation error: %s", exc)
    return JSONResponse(
        status_code=503,
        content={"detail": "Database service error. Please verify MongoDB is running."},
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled server exception: %s", exc)
    return JSONResponse(
        status_code=500,
        content={"detail": "An internal server error occurred."},
    )


# --- Register Routers ---
app.include_router(auth.router)
app.include_router(scan.router)
app.include_router(history.router)
app.include_router(reports.router)
app.include_router(dashboard.router)
app.include_router(admin.router)


@app.get("/", tags=["Health"])
def root():
    return {
        "application": settings.APP_NAME,
        "status": "operational",
        "docs": "/docs",
        "ml_models_loaded": ml_service.is_ready(),
    }


@app.get("/api/health", tags=["Health"])
def health_check():
    return {
        "status": "ok",
        "ml_ready": ml_service.is_ready(),
        "database": settings.MONGODB_DB_NAME,
    }
