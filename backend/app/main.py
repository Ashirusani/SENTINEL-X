from datetime import datetime, timezone

from fastapi import FastAPI
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from app.core.limiter import limiter

from app.core.config import settings
from app.api.auth import router as auth_router
from app.api.integrity_notifications import router as integrity_notifications_router
from app.api.access_control import router as access_control_router
from app.api.admin import router as admin_router


app = FastAPI(
    title=settings.app_name,
    description=(
        "Global Financial Cybersecurity, Fraud Intelligence "
        "and National Security Collaboration Platform"
    ),
    version="0.2.0",
    docs_url="/docs" if settings.app_env == "development" else None,
    redoc_url="/redoc" if settings.app_env == "development" else None,
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=settings.trusted_hosts,
)

app.include_router(auth_router)
app.include_router(access_control_router)
app.include_router(admin_router)
app.include_router(integrity_notifications_router)


@app.get("/", tags=["System"])
async def root():
    return {
        "project": settings.app_name,
        "status": "operational",
        "environment": settings.app_env,
        "version": "0.2.0",
    }


@app.get("/api/v1/health", tags=["System"])
async def health_check():
    return {
        "status": "healthy",
        "service": settings.app_name,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
