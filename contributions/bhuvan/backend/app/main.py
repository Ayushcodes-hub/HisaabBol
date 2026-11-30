
from fastapi import FastAPI
from pydantic import BaseModel
from datetime import datetime, timezone

from .api.reports import router as reports_router
from .api.transactions import router as transactions_router
from .api.customers import router as customers_router
from .api.reminders import router as reminders_router

# Application information
APP_NAME = "HisaabBol"
APP_VERSION = "1.0.0"


# Response structure for health checks
class HealthResponse(BaseModel):
    status: str
    application: str
    version: str
    message: str
    timestamp: datetime


# Initialize FastAPI application
app = FastAPI(
    title="HisaabBol API",
    description=(
        "Supporting APIs for HisaabBol, "
        "a voice-first digital khata and "
        "business assistant for Indian shopkeepers."
    ),
    version=APP_VERSION
)


# Register API routers
app.include_router(reports_router)
app.include_router(transactions_router)
app.include_router(customers_router)
app.include_router(reminders_router)

# Root endpoint
@app.get("/")
def home():
    return {
        "application": APP_NAME,
        "message": "Welcome to HisaabBol API",
        "version": APP_VERSION,
        "documentation": "/docs"
    }


# Health check endpoint
@app.get("/health", response_model=HealthResponse)
def health_check():
    return HealthResponse(
        status="healthy",
        application=APP_NAME,
        version=APP_VERSION,
        message="HisaabBol API is running successfully",
        timestamp=datetime.now(timezone.utc)
    )
