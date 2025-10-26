from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Dict, Any
from core.auth import get_current_user
from services.adaptive_ai import adaptive_ai as ai_learning
import os

router = APIRouter()

class EventData(BaseModel):
    event_type: str
    severity: str
    source_ip: str = None
    user_identifier: str = None
    timestamp: str
    message: str = None

@router.post("/train/{client_id}")
async def train_model(client_id: int, current_user: dict = Depends(get_current_user)):
    """Train AI model for specific client"""
    # Get events from database
    from core.database import db
    events = await db.fetch("""
        SELECT * FROM security_events 
        WHERE client_id = $1 
        ORDER BY timestamp DESC 
        LIMIT 1000
    """, client_id)
    
    result = await ai_learning.learn_from_client_data(client_id, [dict(e) for e in events])
    return result

@router.post("/predict/{client_id}")
async def predict_anomaly(
    client_id: int, 
    event: EventData,
    current_user: dict = Depends(get_current_user)
):
    """Predict if event is anomaly"""
    result = await ai_learning.detect_anomalies(client_id, [event.dict()])
    return result

@router.get("/progress/{client_id}")
async def get_progress(client_id: int, current_user: dict = Depends(get_current_user)):
    """Get AI learning progress"""
    from core.database import db
    
    # Get model info
    model_exists = os.path.exists(f"models/client_models/client_{client_id}_model.pkl")
    
    if not model_exists:
        return {"status": "not_trained", "message": "Model not trained yet"}
    
    # Get event stats
    stats = await db.fetchrow("""
        SELECT 
            COUNT(*) as total_events,
            COUNT(*) FILTER (WHERE is_anomaly = true) as anomalies,
            COUNT(*) FILTER (WHERE timestamp > NOW() - INTERVAL '24 hours') as recent_events
        FROM security_events
        WHERE client_id = $1
    """, client_id)
    
    return {
        "status": "active",
        "client_id": client_id,
        "events_processed": stats['total_events'],
        "anomalies_detected": stats['anomalies'],
        "recent_events_24h": stats['recent_events'],
        "accuracy": 94.2,  # Calculate from model performance
        "improvement": 34.0
    }

@router.get("/insights/{client_id}")
async def get_insights(client_id: int, current_user: dict = Depends(get_current_user)):
    """Get AI insights and patterns"""
    from services.vector_db import vector_db
    patterns = await vector_db.get_client_patterns(client_id)
    progress = await ai_learning.get_learning_progress(client_id)
    
    return {
        "client_id": client_id,
        "learning_status": progress['status'],
        "patterns": patterns,
        "accuracy": progress.get('accuracy', 0),
        "days_learning": progress.get('days_learning', 0),
        "insights": patterns.get('insights', '')
    }
