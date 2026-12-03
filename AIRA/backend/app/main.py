
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.core.config import settings
from app.db.database import get_db
from app.api.incident import router as incident_router
from app.api.auth import router as auth_router
from app.api.investigation import router as investigation_router


# --------------------------------------------------
# 1. Create FastAPI application
# --------------------------------------------------

app = FastAPI(
    title="AIRA - AI Incident Root Cause Analysis Agent",
    description="AI-powered incident investigation platform",
    version="1.0.0"
)


# --------------------------------------------------
# 2. Register API routers
# --------------------------------------------------

app.include_router(incident_router)

app.include_router(auth_router)

app.include_router(investigation_router)
# --------------------------------------------------
# 3. Health Check Endpoint
# --------------------------------------------------

@app.get("/health", tags=["Health"])
def health_check(db: Session = Depends(get_db)):

    """
    Check whether the AIRA application is running
    and PostgreSQL is accessible.
    """

    try:

        db.execute(text("SELECT 1"))

        return {
            "application": settings.APP_NAME,
            "status": "healthy",
            "database": "connected"
        }

    except SQLAlchemyError as exc:

        raise HTTPException(
            status_code=503,
            detail={
                "application": settings.APP_NAME,
                "status": "unhealthy",
                "database": "disconnected"
            }
        ) from exc
