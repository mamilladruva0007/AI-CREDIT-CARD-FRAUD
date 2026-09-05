from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.database.connection import test_connection

from app.routers.auth import router as auth_router
from app.routers.dashboard import router as dashboard_router
from app.routers.predictions import router as prediction_router
from app.routers.transactions import router as transaction_router
from app.routers.profile import router as profile_router
from app.routers.websocket import router as websocket_router

from app.routers.alerts import router as alerts_router
from app.routers.fraud import router as fraud_router
from app.routers.reports import router as reports_router


# ==========================================================
# APPLICATION LIFESPAN
# ==========================================================

@asynccontextmanager
async def lifespan(app: FastAPI):

    print("========================================")
    print("SecureGuard AI Backend Starting...")
    print("========================================")

    try:

        test_connection()

        print("Database connection successful.")

    except Exception as error:

        print(
            "Database connection failed:",
            error
        )

    yield

    print("========================================")
    print("SecureGuard AI Backend Shutdown")
    print("========================================")


# ==========================================================
# FASTAPI APPLICATION
# ==========================================================

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.PROJECT_VERSION,
    debug=settings.DEBUG,
    lifespan=lifespan,
)


# ==========================================================
# CORS CONFIGURATION
# ==========================================================

CORS_ORIGINS = [
    "http://127.0.0.1:5500",
    "http://localhost:5500",

    "http://127.0.0.1:8000",
    "http://localhost:8000",
]


# Add origins from settings if they exist
if getattr(settings, "CORS_ORIGINS", None):

    for origin in settings.CORS_ORIGINS:

        if origin and origin not in CORS_ORIGINS:

            CORS_ORIGINS.append(origin)


print("========================================")
print("CORS Origins:")
for origin in CORS_ORIGINS:
    print(" -", origin)
print("========================================")


app.add_middleware(
    CORSMiddleware,

    allow_origins=CORS_ORIGINS,

    allow_credentials=True,

    allow_methods=[
        "*"
    ],

    allow_headers=[
        "*"
    ],
)


# ==========================================================
# AUTH ROUTER
# ==========================================================

app.include_router(
    auth_router,
    prefix=settings.API_V1_PREFIX,
)


# ==========================================================
# DASHBOARD ROUTER
# ==========================================================

app.include_router(
    dashboard_router,
    prefix=settings.API_V1_PREFIX,
)


# ==========================================================
# PREDICTIONS ROUTER
# ==========================================================

app.include_router(
    prediction_router,
    prefix=settings.API_V1_PREFIX,
)


# ==========================================================
# TRANSACTIONS ROUTER
# ==========================================================

app.include_router(
    transaction_router,
    prefix=settings.API_V1_PREFIX,
)


# ==========================================================
# PROFILE ROUTER
# ==========================================================

app.include_router(
    profile_router,
    prefix=settings.API_V1_PREFIX,
)


# ==========================================================
# ALERTS ROUTER
# ==========================================================

app.include_router(
    alerts_router,
    prefix=settings.API_V1_PREFIX,
)


# ==========================================================
# FRAUD ROUTER
# ==========================================================

app.include_router(
    fraud_router,
    prefix=settings.API_V1_PREFIX,
)


# ==========================================================
# REPORTS ROUTER
# ==========================================================

app.include_router(
    reports_router,
    prefix=settings.API_V1_PREFIX,
)


# ==========================================================
# WEBSOCKET ROUTER
# ==========================================================

app.include_router(
    websocket_router,
)


# ==========================================================
# ROOT
# ==========================================================

@app.get("/")
def root():

    return {
        "application": settings.PROJECT_NAME,
        "version": settings.PROJECT_VERSION,
        "status": "Running",
    }


# ==========================================================
# HEALTH CHECK
# ==========================================================

@app.get("/health")
def health():

    return {
        "status": "Healthy",
        "application": settings.PROJECT_NAME,
    }