from fastapi import APIRouter, Depends, Query
from typing import List, Dict, Any
from core.auth import get_current_user
from core.utils import generate_demo_analytics_data
from datetime import datetime, timedelta
import random

router = APIRouter()


@router.get("/trends")
async def get_alert_trends(
    client_id: int = Query(None),
    days: int = Query(7),
    current_user: dict = Depends(get_current_user)
):
    """Get alert trend data for line chart"""
    
    # Generate trend data for specified days
    trend_data = []
    for i in range(days):
        date = datetime.utcnow() - timedelta(days=days-1-i)
        trend_data.append({
            "date": date.strftime("%Y-%m-%d"),
            "time": date.strftime("%H:%M"),
            "alerts": random.randint(10, 50),
            "threats": random.randint(2, 15),
            "resolved": random.randint(5, 30),
            "false_positives": random.randint(1, 8)
        })
    
    return {
        "trends": trend_data,
        "summary": {
            "total_alerts": sum(t["alerts"] for t in trend_data),
            "total_threats": sum(t["threats"] for t in trend_data),
            "resolution_rate": round(random.uniform(0.6, 0.9), 2),
            "false_positive_rate": round(random.uniform(0.1, 0.3), 2)
        }
    }


@router.get("/severity")
async def get_severity_distribution(
    client_id: int = Query(None),
    current_user: dict = Depends(get_current_user)
):
    """Get severity distribution for pie chart"""
    
    severity_data = [
        {
            "name": "Critical",
            "value": random.randint(5, 15),
            "color": "#ef4444",
            "percentage": 0
        },
        {
            "name": "High", 
            "value": random.randint(15, 30),
            "color": "#f97316",
            "percentage": 0
        },
        {
            "name": "Medium",
            "value": random.randint(20, 40),
            "color": "#f59e0b", 
            "percentage": 0
        },
        {
            "name": "Low",
            "value": random.randint(10, 25),
            "color": "#10b981",
            "percentage": 0
        }
    ]
    
    # Calculate percentages
    total = sum(item["value"] for item in severity_data)
    for item in severity_data:
        item["percentage"] = round((item["value"] / total) * 100, 1)
    
    return {
        "distribution": severity_data,
        "total_alerts": total,
        "generated_at": datetime.utcnow().isoformat()
    }


@router.get("/top-users")
async def get_top_users(
    client_id: int = Query(None),
    limit: int = Query(5),
    current_user: dict = Depends(get_current_user)
):
    """Get top users by alert count for bar chart"""
    
    users = [
        "admin@healthcare.com",
        "user@retail.com",
        "analyst@techstartup.com", 
        "guest@finance.com",
        "system@manufacturing.com",
        "support@healthcare.com",
        "manager@retail.com",
        "developer@techstartup.com"
    ]
    
    risk_levels = ["Critical", "High", "Medium", "Low"]
    
    top_users = []
    for i in range(min(limit, len(users))):
        user = {
            "user": users[i],
            "alerts": random.randint(5, 50),
            "risk": random.choice(risk_levels),
            "last_activity": (datetime.utcnow() - timedelta(hours=random.randint(1, 72))).isoformat(),
            "confidence": round(random.uniform(0.3, 0.95), 2)
        }
        top_users.append(user)
    
    # Sort by alert count
    top_users.sort(key=lambda x: x["alerts"], reverse=True)
    
    return {
        "top_users": top_users,
        "total_users": len(users),
        "generated_at": datetime.utcnow().isoformat()
    }


@router.get("/summary")
async def get_analytics_summary(
    client_id: int = Query(None),
    current_user: dict = Depends(get_current_user)
):
    """Get comprehensive analytics summary"""
    
    return {
        "total_alerts": random.randint(100, 500),
        "critical_alerts": random.randint(10, 50),
        "resolved_alerts": random.randint(80, 400),
        "active_investigations": random.randint(5, 25),
        "risk_score": round(random.uniform(0.3, 0.8), 2),
        "threat_level": random.choice(["Low", "Medium", "High", "Critical"]),
        "last_updated": datetime.utcnow().isoformat(),
        "trend": random.choice(["increasing", "decreasing", "stable"]),
        "recommendations": [
            "Review high-risk user accounts",
            "Implement additional monitoring",
            "Update security policies",
            "Run security awareness training"
        ]
    }
