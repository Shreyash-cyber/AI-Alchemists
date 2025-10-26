from fastapi import APIRouter, Depends, HTTPException
from typing import List
from models.client import Client, ClientStats
from core.auth import get_current_user
from core.config import settings
from datetime import datetime, timedelta
import random

router = APIRouter()


@router.get("/", response_model=List[Client])
async def get_clients(current_user: dict = Depends(get_current_user)):
    """Get list of all clients"""
    clients = []
    for client_data in settings.demo_clients:
        client = Client(
            id=client_data["id"],
            name=client_data["name"],
            domain=client_data["domain"],
            status=client_data["status"],
            created_at=datetime.utcnow() - timedelta(days=random.randint(30, 365)),
            last_seen=datetime.utcnow() - timedelta(hours=random.randint(1, 24))
        )
        clients.append(client)
    
    return clients


@router.get("/{client_id}/stats", response_model=ClientStats)
async def get_client_stats(client_id: int, current_user: dict = Depends(get_current_user)):
    """Get client statistics for dashboard widgets"""
    
    # Check if client exists
    client_exists = any(c["id"] == client_id for c in settings.demo_clients)
    if not client_exists:
        raise HTTPException(status_code=404, detail="Client not found")
    
    # Generate demo stats
    total_alerts = random.randint(50, 200)
    critical_alerts = random.randint(5, 25)
    active_playbooks = random.randint(1, 5)
    risk_score = round(random.uniform(0.3, 0.9), 2)
    
    return ClientStats(
        client_id=client_id,
        total_alerts=total_alerts,
        critical_alerts=critical_alerts,
        active_playbooks=active_playbooks,
        last_seen=datetime.utcnow() - timedelta(hours=random.randint(1, 12)),
        risk_score=risk_score,
        status="active" if risk_score < 0.7 else "high_risk"
    )


@router.get("/{client_id}")
async def get_client(client_id: int, current_user: dict = Depends(get_current_user)):
    """Get specific client details"""
    
    # Find client
    client_data = next((c for c in settings.demo_clients if c["id"] == client_id), None)
    if not client_data:
        raise HTTPException(status_code=404, detail="Client not found")
    
    return Client(
        id=client_data["id"],
        name=client_data["name"],
        domain=client_data["domain"],
        status=client_data["status"],
        created_at=datetime.utcnow() - timedelta(days=random.randint(30, 365)),
        last_seen=datetime.utcnow() - timedelta(hours=random.randint(1, 24))
    )
