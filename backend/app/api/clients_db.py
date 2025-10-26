from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional
from core.database import db
from core.auth import get_current_user

router = APIRouter()

class Client(BaseModel):
    id: int
    name: str
    domain: Optional[str]
    status: str
    plan: str

@router.get("/", response_model=List[Client])
async def get_clients(current_user: dict = Depends(get_current_user)):
    """Get all clients"""
    clients = await db.fetch("SELECT id, name, domain, status, plan FROM clients WHERE status = 'active'")
    return clients

@router.get("/{client_id}")
async def get_client(client_id: int, current_user: dict = Depends(get_current_user)):
    """Get client by ID"""
    client = await db.fetchrow("SELECT * FROM clients WHERE id = $1", client_id)
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")
    return client

@router.get("/{client_id}/stats")
async def get_client_stats(client_id: int, current_user: dict = Depends(get_current_user)):
    """Get client statistics"""
    stats = await db.fetchrow("""
        SELECT 
            COUNT(*) as total_events,
            COUNT(*) FILTER (WHERE severity = 'critical') as critical_events,
            COUNT(*) FILTER (WHERE is_anomaly = true) as anomalies,
            COUNT(DISTINCT user_identifier) as unique_users
        FROM security_events
        WHERE client_id = $1 AND timestamp > NOW() - INTERVAL '24 hours'
    """, client_id)
    
    return dict(stats)
