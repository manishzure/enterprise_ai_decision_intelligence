
import logging
import time

from fastapi import (
    FastAPI,
    Depends,
    HTTPException,
    Request
)

from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.api.routers.analytics import router as analytics_router
from app.core.logging_config import setup_logging
from app.api.routers.auth import router as auth_router

from app.api.routers.users import router as users_router
from app.api.routers.audit import router as audit_router


# Initialize logging
setup_logging()

logger = logging.getLogger("app.main")


# Create FastAPI application
app = FastAPI(
    title="Enterprise AI Decision Intelligence Platform",
    description=(
        "An AI-powered platform for insurance claim analytics, "
        "policy intelligence, and business decision support."
    ),
    version="1.0.0"
)


# Register analytics router
app.include_router(analytics_router)

# Register authentication router
app.include_router(auth_router)

app.include_router(users_router)
app.include_router(audit_router)


# --------------------------------------------------
# 1. REQUEST LOGGING MIDDLEWARE
# --------------------------------------------------

@app.middleware("http")
async def log_requests(request: Request, call_next):

    start_time = time.perf_counter()

    try:
        response = await call_next(request)

        process_time = time.perf_counter() - start_time

        logger.info(
            "method=%s path=%s status=%s duration=%.4fs",
            request.method,
            request.url.path,
            response.status_code,
            process_time
        )

        return response

    except Exception:
        process_time = time.perf_counter() - start_time

        logger.error(
            "Request failed: method=%s path=%s duration=%.4fs",
            request.method,
            request.url.path,
            process_time
        )

        raise


# --------------------------------------------------
# 2. CENTRALIZED HTTP EXCEPTION HANDLER
# --------------------------------------------------

@app.exception_handler(HTTPException)
async def http_exception_handler(
    request: Request,
    exc: HTTPException
):

    logger.warning(
        "HTTP exception: method=%s path=%s status=%s",
        request.method,
        request.url.path,
        exc.status_code
    )

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "detail": exc.detail
        },
        headers=exc.headers
    )


# --------------------------------------------------
# 3. CENTRALIZED UNEXPECTED EXCEPTION HANDLER
# --------------------------------------------------

@app.exception_handler(Exception)
async def general_exception_handler(
    request: Request,
    exc: Exception
):

    logger.exception(
        "Unexpected application error: method=%s path=%s",
        request.method,
        request.url.path
    )

    return JSONResponse(
        status_code=500,
        content={
            "detail": {
                "error": "INTERNAL_SERVER_ERROR",
                "message": "An unexpected error occurred."
            }
        }
    )


# --------------------------------------------------
# 4. ROOT ENDPOINT
# --------------------------------------------------

@app.get("/")
def root():

    return {
        "message": "Welcome to Enterprise AI Decision Intelligence Platform",
        "status": "running"
    }


# --------------------------------------------------
# 5. APPLICATION HEALTH CHECK
# --------------------------------------------------

@app.get("/health")
def health_check():

    return {
        "status": "healthy",
        "application": "Enterprise AI Decision Intelligence Platform"
    }


# --------------------------------------------------
# 6. DATABASE HEALTH CHECK
# --------------------------------------------------

@app.get("/health/database")
def database_health(db: Session = Depends(get_db)):

    try:
        db.execute(text("SELECT 1"))

        return {
            "status": "healthy",
            "database": "connected",
            "message": "PostgreSQL connection successful"
        }

    except SQLAlchemyError:

        raise HTTPException(
            status_code=503,
            detail={
                "error": "DATABASE_CONNECTION_FAILED",
                "message": "Database connection failed."
            }
        )
