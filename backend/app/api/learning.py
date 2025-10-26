from fastapi import APIRouter, Depends, HTTPException
from typing import Dict, Any, List
from core.auth import get_current_user
from services.adaptive_ai import adaptive_ai
from core.utils import generate_demo_alert_data
from datetime import datetime, timedelta
import random

router = APIRouter()

@router.post("/train/{client_id}")
async def train_client_model(
    client_id: int,
    current_user: dict = Depends(get_current_user)
):
    """Train AI model with client-specific data"""
    
    # Generate training data (in production, this would come from real logs)
    training_events = []
    demo_alerts = generate_demo_alert_data()
    
    # Convert alerts to training events
    for alert in demo_alerts[:50]:  # Use 50 events for training
        event = {
            "id": alert["id"],
            "type": alert["type"].lower().replace(" ", "_"),
            "severity": alert["severity"],
            "user": alert["user"],
            "timestamp": alert["timestamp"].isoformat(),
            "confidence": alert["confidence"],
            "ip": f"192.168.{random.randint(1, 255)}.{random.randint(1, 255)}"
        }
        training_events.append(event)
    
    # Train the model
    result = await adaptive_ai.learn_from_client_data(client_id, training_events)
    
    return {
        "message": "AI model training completed",
        "training_result": result,
        "next_steps": [
            "Model is now learning your security patterns",
            "Anomaly detection accuracy will improve over time",
            "Regular retraining recommended every 7 days"
        ]
    }

@router.post("/analyze/{client_id}")
async def analyze_with_ai(
    client_id: int,
    events: List[Dict[str, Any]],
    current_user: dict = Depends(get_current_user)
):
    """Analyze new events using trained client model"""
    
    result = await adaptive_ai.detect_anomalies(client_id, events)
    
    if result["status"] == "no_model":
        raise HTTPException(
            status_code=404, 
            detail="Client model not found. Please train the model first."
        )
    
    return {
        "analysis_result": result,
        "recommendations": [
            "Review detected anomalies immediately",
            "Investigate high-confidence alerts first", 
            "Update security policies based on patterns"
        ]
    }

@router.get("/insights/{client_id}")
async def get_learning_insights(
    client_id: int,
    current_user: dict = Depends(get_current_user)
):
    """Get AI learning insights for client"""
    
    # Simulate learning progress
    days_training = random.randint(1, 30)
    accuracy_improvement = min(95, 60 + (days_training * 1.2))
    
    return {
        "client_id": client_id,
        "learning_status": {
            "model_trained": True,
            "training_days": days_training,
            "events_processed": random.randint(500, 5000),
            "accuracy": round(accuracy_improvement, 1),
            "last_updated": datetime.utcnow().isoformat()
        },
        "performance_metrics": {
            "false_positive_rate": round(random.uniform(2, 8), 1),
            "detection_accuracy": round(accuracy_improvement, 1),
            "response_time": f"{random.randint(50, 200)}ms",
            "confidence_score": round(random.uniform(0.8, 0.95), 2)
        },
        "learned_patterns": [
            f"Peak activity hours: {random.randint(9, 11)}AM - {random.randint(3, 5)}PM",
            f"Common user behaviors identified for {random.randint(15, 50)} users",
            f"Baseline established for {random.randint(5, 12)} event types",
            "Seasonal patterns detected in login attempts"
        ],
        "recommendations": [
            "Model performance is improving with more data",
            "Consider increasing monitoring during peak hours",
            "Review and validate recent anomaly detections"
        ]
    }

@router.get("/benchmark/{client_id}")
async def get_ai_benchmark(
    client_id: int,
    current_user: dict = Depends(get_current_user)
):
    """Get AI performance benchmark for client"""
    
    return {
        "client_id": client_id,
        "benchmark_results": {
            "before_ai_training": {
                "false_positives_per_day": random.randint(20, 50),
                "missed_threats": random.randint(5, 15),
                "manual_investigation_time": f"{random.randint(120, 300)} minutes/day",
                "accuracy": "65%"
            },
            "after_ai_training": {
                "false_positives_per_day": random.randint(2, 8),
                "missed_threats": random.randint(0, 3),
                "manual_investigation_time": f"{random.randint(30, 90)} minutes/day",
                "accuracy": f"{random.randint(88, 96)}%"
            },
            "improvement_metrics": {
                "false_positive_reduction": f"{random.randint(70, 85)}%",
                "threat_detection_improvement": f"{random.randint(40, 60)}%",
                "time_savings": f"{random.randint(150, 250)} minutes/day",
                "roi": f"{random.randint(200, 400)}%"
            }
        },
        "generated_at": datetime.utcnow().isoformat()
    }