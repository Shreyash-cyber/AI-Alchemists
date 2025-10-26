from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import uvicorn

from api import auth, clients, alerts, traffic, playbooks, analytics, reports, notifications, system, dashboard, learning, preferences, log_ingestion, ai_learning_api
from core.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("🚀 AI Alchemist MSP Security Co-Pilot starting up...")
    from core.database import db
    from services.vector_db import vector_db
    await db.connect()
    await vector_db.connect()
    yield
    # Shutdown
    print("🛑 Shutting down AI Alchemist...")
    await db.disconnect()


app = FastAPI(
    title="AI Alchemist - MSP Security Co-Pilot",
    description="Advanced security monitoring and automation platform for MSPs",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
app.include_router(clients.router, prefix="/clients", tags=["Client Management"])
app.include_router(alerts.router, prefix="/alerts", tags=["Alerts & Anomalies"])
app.include_router(traffic.router, prefix="/traffic", tags=["Traffic Simulation"])
app.include_router(playbooks.router, prefix="/playbooks", tags=["Playbooks"])
app.include_router(analytics.router, prefix="/analytics", tags=["Analytics"])
app.include_router(reports.router, prefix="/reports", tags=["Reports"])
app.include_router(notifications.router, prefix="/notifications", tags=["Notifications"])
app.include_router(system.router, prefix="/system", tags=["System"])
app.include_router(dashboard.router, prefix="/dashboard", tags=["Dashboard"])
app.include_router(learning.router, prefix="/learning", tags=["AI Learning"])
app.include_router(preferences.router, prefix="/api", tags=["User Preferences"])
app.include_router(log_ingestion.router, prefix="/api/v1/logs", tags=["Log Ingestion"])
app.include_router(ai_learning_api.router, prefix="/api/v1/ai", tags=["AI Learning"])

# Health check endpoint
@app.get("/")
async def root():
    return {
        "message": "AI Alchemist MSP Security Co-Pilot API",
        "version": "1.0.0",
        "status": "operational"
    }

# Mount static files for frontend (if available)
import os
if os.path.exists("../frontend/dist"):
    app.mount("/static", StaticFiles(directory="../frontend/dist"), name="static")

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
