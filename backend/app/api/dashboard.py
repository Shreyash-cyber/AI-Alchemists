from fastapi import APIRouter, Depends, Query
from typing import Dict, Any, Optional
from core.auth import get_current_user
from services.ai_engine import ai_engine
from services.cache_service import cache_service
from core.utils import generate_demo_alert_data
from datetime import datetime, timedelta
import random

router = APIRouter()

@router.get("/summary")
async def get_ai_dashboard_summary(
    client_id: Optional[int] = Query(None),
    current_user: dict = Depends(get_current_user)
):
    """Get AI-powered dashboard summary"""
    
    # Check cache first
    cache_key = cache_service.get_summary_key(client_id or 0)
    cached_summary = await cache_service.get(cache_key)
    if cached_summary:
        return cached_summary
    
    # Get recent alerts for AI analysis
    demo_alerts = generate_demo_alert_data()
    recent_alerts = [
        {
            "type": alert["type"],
            "severity": alert["severity"],
            "user": alert["user"],
            "timestamp": alert["timestamp"].isoformat()
        }
        for alert in demo_alerts[:20]
    ]
    
    # Generate AI summary
    ai_summary = await ai_engine.summarize_alerts(recent_alerts)
    
    # Add additional dashboard metrics
    summary = {
        "ai_insights": ai_summary,
        "metrics": {
            "total_alerts_24h": len([a for a in recent_alerts if 
                datetime.fromisoformat(a["timestamp"].replace("Z", "+00:00")) > 
                datetime.utcnow() - timedelta(hours=24)]),
            "critical_alerts": len([a for a in recent_alerts if a["severity"] == "Critical"]),
            "active_investigations": random.randint(2, 8),
            "resolved_today": random.randint(15, 45),
            "system_health": "Operational",
            "last_updated": datetime.utcnow().isoformat()
        },
        "top_threats": [
            {
                "type": "Suspicious Login Pattern",
                "count": random.randint(5, 15),
                "severity": "High"
            },
            {
                "type": "Data Exfiltration Attempt", 
                "count": random.randint(2, 8),
                "severity": "Critical"
            },
            {
                "type": "Privilege Escalation",
                "count": random.randint(3, 10),
                "severity": "High"
            }
        ],
        "client_id": client_id,
        "generated_at": datetime.utcnow().isoformat()
    }
    
    # Cache for 5 minutes
    await cache_service.set(cache_key, summary, expire=300)
    
    return summary

@router.get("/ai-insights")
async def get_ai_insights(
    client_id: Optional[int] = Query(None),
    current_user: dict = Depends(get_current_user)
):
    """Get detailed AI insights and recommendations"""
    
    demo_alerts = generate_demo_alert_data()
    recent_alerts = demo_alerts[:10]
    
    # Generate comprehensive AI analysis
    ai_summary = await ai_engine.summarize_alerts(recent_alerts)
    
    insights = {
        "threat_landscape": ai_summary,
        "security_score": random.randint(65, 95),
        "risk_factors": [
            {
                "factor": "User Behavior Anomalies",
                "risk_level": "Medium",
                "description": "Unusual login patterns detected for 3 users"
            },
            {
                "factor": "Network Traffic Spikes", 
                "risk_level": "Low",
                "description": "Increased data transfer during off-hours"
            },
            {
                "factor": "Failed Authentication Attempts",
                "risk_level": "High", 
                "description": "Multiple failed logins from external IPs"
            }
        ],
        "recommendations": [
            {
                "priority": "High",
                "action": "Implement MFA for all admin accounts",
                "impact": "Reduces account compromise risk by 90%"
            },
            {
                "priority": "Medium",
                "action": "Update firewall rules for external access",
                "impact": "Blocks 80% of unauthorized access attempts"
            },
            {
                "priority": "Low",
                "action": "Schedule security awareness training",
                "impact": "Improves user security behavior"
            }
        ],
        "confidence_score": random.randint(75, 95),
        "generated_at": datetime.utcnow().isoformat()
    }
    
    return insights

@router.get("/health")
async def get_system_health():
    """Get system health with AI confidence metrics"""
    
    return {
        "status": "healthy",
        "components": {
            "ai_engine": {
                "status": "operational",
                "response_time": f"{random.randint(150, 500)}ms",
                "confidence": random.randint(85, 98)
            },
            "alert_processor": {
                "status": "operational", 
                "processed_today": random.randint(100, 500),
                "accuracy": random.randint(92, 99)
            },
            "threat_detection": {
                "status": "operational",
                "models_active": 5,
                "detection_rate": random.randint(94, 99)
            }
        },
        "performance": {
            "avg_response_time": f"{random.randint(50, 200)}ms",
            "uptime": "99.9%",
            "alerts_per_hour": random.randint(10, 50)
        },
        "last_check": datetime.utcnow().isoformat()
    }