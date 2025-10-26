from fastapi import APIRouter, Depends, HTTPException, Query, WebSocket, WebSocketDisconnect
from typing import List, Optional
from models.alert import Alert, AlertReport, AlertFilters, SeverityLevel, AlertStatus
from core.auth import get_current_user
from core.utils import generate_alert_id, generate_demo_alert_data, calculate_confidence_score
from services.ai_engine import ai_engine
from services.cache_service import cache_service
from services.storage_service import storage_service
from services.email_service import email_service
from datetime import datetime, timedelta
import json
import asyncio

router = APIRouter()

# In-memory storage for demo
demo_alerts = generate_demo_alert_data()
active_connections: List[WebSocket] = []


@router.get("/", response_model=List[Alert])
async def get_alerts(
    client_id: Optional[int] = Query(None),
    severity: Optional[SeverityLevel] = Query(None),
    date_range: str = Query("7d"),
    limit: int = Query(50),
    status: Optional[AlertStatus] = Query(None),
    current_user: dict = Depends(get_current_user)
):
    """Get alerts with filtering options"""
    
    filtered_alerts = demo_alerts.copy()
    
    # Apply filters
    if client_id:
        filtered_alerts = [a for a in filtered_alerts if a["client_id"] == client_id]
    
    if severity:
        filtered_alerts = [a for a in filtered_alerts if a["severity"] == severity]
    
    if status:
        filtered_alerts = [a for a in filtered_alerts if a["status"] == status]
    
    # Apply date range filter
    if date_range != "all":
        days = int(date_range.replace("d", ""))
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        filtered_alerts = [a for a in filtered_alerts if a["timestamp"] >= cutoff_date]
    
    # Limit results
    filtered_alerts = filtered_alerts[:limit]
    
    # Convert to Alert models
    alerts = []
    for alert_data in filtered_alerts:
        alert = Alert(
            id=alert_data["id"],
            type=alert_data["type"],
            severity=alert_data["severity"],
            user=alert_data["user"],
            description=alert_data["description"],
            client_id=alert_data["client_id"],
            timestamp=alert_data["timestamp"],
            confidence=alert_data["confidence"],
            status=alert_data["status"],
            event_log=[
                {"timestamp": alert_data["timestamp"], "event": "Alert created", "source": "AI Engine"},
                {"timestamp": alert_data["timestamp"], "event": "Initial analysis", "source": "ML Model"},
                {"timestamp": alert_data["timestamp"], "event": "Risk assessment", "source": "Security AI"}
            ],
            ai_summary=f"AI detected {alert_data['type'].lower()} with {alert_data['confidence']:.1%} confidence. User {alert_data['user']} shows {alert_data['severity'].lower()} risk indicators."
        )
        alerts.append(alert)
    
    return alerts


@router.get("/{alert_id}", response_model=Alert)
async def get_alert(alert_id: str, current_user: dict = Depends(get_current_user)):
    """Get detailed alert information"""
    
    alert_data = next((a for a in demo_alerts if a["id"] == alert_id), None)
    if not alert_data:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    return Alert(
        id=alert_data["id"],
        type=alert_data["type"],
        severity=alert_data["severity"],
        user=alert_data["user"],
        description=alert_data["description"],
        client_id=alert_data["client_id"],
        timestamp=alert_data["timestamp"],
        confidence=alert_data["confidence"],
        status=alert_data["status"],
        event_log=[
            {"timestamp": alert_data["timestamp"], "event": "Alert created", "source": "AI Engine"},
            {"timestamp": alert_data["timestamp"], "event": "Initial analysis", "source": "ML Model"},
            {"timestamp": alert_data["timestamp"], "event": "Risk assessment", "source": "Security AI"},
            {"timestamp": alert_data["timestamp"], "event": "Pattern analysis", "source": "Behavioral AI"},
            {"timestamp": alert_data["timestamp"], "event": "Threat correlation", "source": "Threat Intelligence"}
        ],
        ai_summary=f"Comprehensive AI analysis reveals {alert_data['type'].lower()} with {alert_data['confidence']:.1%} confidence. User {alert_data['user']} exhibits {alert_data['severity'].lower()} risk patterns consistent with known attack vectors. Immediate investigation recommended."
    )


@router.post("/{alert_id}/report", response_model=AlertReport)
async def generate_alert_report(alert_id: str, current_user: dict = Depends(get_current_user)):
    """Generate AI report for specific alert"""
    
    alert_data = next((a for a in demo_alerts if a["id"] == alert_id), None)
    if not alert_data:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    # Check cache first
    cache_key = cache_service.get_report_key(alert_id)
    cached_report = await cache_service.get(cache_key)
    if cached_report:
        return AlertReport(**cached_report)
    
    # Generate AI report
    ai_report = await ai_engine.generate_security_report(alert_data)
    
    # Upload to S3 if configured
    file_url = await storage_service.upload_report(ai_report, alert_id)
    
    # Send email for critical alerts
    if alert_data.get('severity') == 'Critical':
        await email_service.send_critical_alert_notification(
            alert_data, 
            "Demo Client", 
            ["admin@company.com"]
        )
    
    report = AlertReport(
        alert_id=alert_id,
        risk_assessment=ai_report.get('risk_assessment', ''),
        recommendations=ai_report.get('recommended_actions', []),
        recommended_actions=ai_report.get('recommended_actions', []),
        generated_at=datetime.utcnow(),
        confidence_score=ai_report.get('confidence_score', 75) / 100,
        file_url=file_url
    )
    
    # Cache the report
    await cache_service.set(cache_key, report.dict(), expire=86400)  # 24 hours
    
    return report


@router.post("/{alert_id}/suggest-playbook")
async def suggest_playbook_for_alert(alert_id: str, current_user: dict = Depends(get_current_user)):
    """Get AI-powered playbook suggestion for alert"""
    
    alert_data = next((a for a in demo_alerts if a["id"] == alert_id), None)
    if not alert_data:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    alert_summary = f"{alert_data['type']} - {alert_data['severity']} - {alert_data['user']}"
    suggestion = await ai_engine.suggest_playbook(alert_summary)
    
    return {
        "alert_id": alert_id,
        "suggested_playbook": suggestion,
        "generated_at": datetime.utcnow().isoformat()
    }

@router.websocket("/live")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for live alert notifications"""
    await websocket.accept()
    active_connections.append(websocket)
    
    try:
        while True:
            # Send periodic updates (simulate new alerts)
            await asyncio.sleep(30)  # Send update every 30 seconds
            
            # Generate random new alert
            new_alert = {
                "id": generate_alert_id(),
                "type": "New Security Alert",
                "severity": "High",
                "user": "system@ai-alchemist.com",
                "timestamp": datetime.utcnow().isoformat(),
                "message": "New security event detected"
            }
            
            await websocket.send_text(json.dumps(new_alert))
            
    except WebSocketDisconnect:
        active_connections.remove(websocket)
