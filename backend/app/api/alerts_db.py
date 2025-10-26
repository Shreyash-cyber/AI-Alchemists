from fastapi import APIRouter, Depends
from typing import List, Optional
from core.database import db
from core.auth import get_current_user
from datetime import datetime

router = APIRouter()

@router.get("/")
async def get_alerts(
    limit: int = 50,
    severity: Optional[str] = None,
    status: Optional[str] = None,
    current_user: dict = Depends(get_current_user)
):
    """Get security alerts"""
    query = "SELECT * FROM alerts WHERE 1=1"
    params = []
    
    if severity:
        params.append(severity)
        query += f" AND severity = ${len(params)}"
    
    if status:
        params.append(status)
        query += f" AND status = ${len(params)}"
    
    params.append(limit)
    query += f" ORDER BY created_at DESC LIMIT ${len(params)}"
    
    alerts = await db.fetch(query, *params)
    return alerts

@router.get("/recent")
async def get_recent_alerts(limit: int = 5, current_user: dict = Depends(get_current_user)):
    """Get recent alerts"""
    alerts = await db.fetch("""
        SELECT a.*, c.name as client_name
        FROM alerts a
        JOIN clients c ON a.client_id = c.id
        ORDER BY a.created_at DESC
        LIMIT $1
    """, limit)
    return alerts

@router.post("/{alert_id}/resolve")
async def resolve_alert(alert_id: int, notes: str, current_user: dict = Depends(get_current_user)):
    """Resolve an alert"""
    await db.execute("""
        UPDATE alerts 
        SET status = 'resolved', resolved_at = NOW(), resolution_notes = $1
        WHERE id = $2
    """, notes, alert_id)
    
    return {"message": "Alert resolved", "alert_id": alert_id}
