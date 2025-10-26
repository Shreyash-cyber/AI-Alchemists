from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from typing import List, Dict, Any
from pydantic import BaseModel
from core.auth import get_current_user
from core.utils import generate_alert_id
from services.ai_engine import ai_engine
from datetime import datetime, timedelta
import json
import asyncio
import random

router = APIRouter()

# In-memory storage for demo
simulation_logs = []
active_connections: List[WebSocket] = []


class TrafficSimulation(BaseModel):
    complexity: str = "medium"
    event_count: int = 50
    duration: int = 60
    event_types: List[str] = ["login_attempt", "data_access", "file_download"]


class SimulationResult(BaseModel):
    simulation_id: str
    total_events: int
    alerts_generated: int
    severity_mix: Dict[str, int]
    duration: float
    status: str
    started_at: datetime
    completed_at: datetime


@router.post("/simulate", response_model=SimulationResult)
async def simulate_traffic(
    simulation: TrafficSimulation,
    current_user: dict = Depends(get_current_user)
):
    """Simulate traffic and generate fake anomalies"""
    
    simulation_id = f"SIM-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
    start_time = datetime.utcnow()
    
    # Simulate processing time
    await asyncio.sleep(2)
    
    # Use AI to generate realistic traffic patterns
    try:
        ai_events = await ai_engine.generate_traffic_pattern(simulation.complexity, simulation.event_count)
        
        # Process AI-generated events
        severities = ["Critical", "High", "Medium", "Low"]
        severity_mix = {s: 0 for s in severities}
        alerts_generated = 0
        
        for i, ai_event in enumerate(ai_events[:simulation.event_count]):
            severity = ai_event.get('severity', random.choice(severities))
            severity_mix[severity] += 1
            
            # Create log entry
            log_entry = {
                "id": f"LOG-{i+1:06d}",
                "timestamp": ai_event.get('timestamp', (start_time + timedelta(seconds=i)).isoformat()),
                "event_type": ai_event.get('event_type', 'login_attempt'),
                "user": ai_event.get('user', f"user{random.randint(1, 100)}@company.com"),
                "ip": ai_event.get('ip_address', f"192.168.{random.randint(1, 255)}.{random.randint(1, 255)}"),
                "severity": severity,
                "message": ai_event.get('message', f"AI-generated {ai_event.get('event_type', 'event')}"),
                "details": {
                    "complexity": simulation.complexity,
                    "duration": simulation.duration,
                    "confidence": round(random.uniform(0.3, 0.95), 2),
                    "ai_generated": True
                }
            }
            
            simulation_logs.append(log_entry)
            
            # Generate alert for high severity events
            if severity in ["Critical", "High"] and random.random() > 0.3:
                alert = {
                    "id": generate_alert_id(),
                    "type": f"AI-Generated {log_entry['event_type'].title()} Alert",
                    "severity": severity,
                    "user": log_entry["user"],
                    "timestamp": log_entry["timestamp"],
                    "confidence": log_entry["details"]["confidence"],
                    "status": "active",
                    "client_id": 1,
                    "description": f"AI-generated alert for {log_entry['event_type']} event"
                }
                alerts_generated += 1
                
    except Exception as e:
        # Fallback to simple generation if AI fails
        event_types = ["login_attempt", "data_access", "file_download", "email_send"]
        severities = ["Critical", "High", "Medium", "Low"]
        severity_mix = {s: 0 for s in severities}
        alerts_generated = 0
        
        for i in range(simulation.event_count):
            event_type = random.choice(event_types)
            severity = random.choice(severities)
            severity_mix[severity] += 1
            
            log_entry = {
                "id": f"LOG-{i+1:06d}",
                "timestamp": (start_time + timedelta(seconds=i)).isoformat(),
                "event_type": event_type,
                "user": f"user{random.randint(1, 100)}@company.com",
                "ip": f"192.168.{random.randint(1, 255)}.{random.randint(1, 255)}",
                "severity": severity,
                "message": f"Fallback {event_type} event",
                "details": {
                    "complexity": simulation.complexity,
                    "duration": simulation.duration,
                    "confidence": round(random.uniform(0.3, 0.95), 2)
                }
            }
            
            simulation_logs.append(log_entry)
            
            if severity in ["Critical", "High"] and random.random() > 0.3:
                alerts_generated += 1
    
    # Calculate duration
    duration = (datetime.utcnow() - start_time).total_seconds()
    
    result = SimulationResult(
        simulation_id=simulation_id,
        total_events=simulation.event_count,
        alerts_generated=alerts_generated,
        severity_mix=severity_mix,
        duration=duration,
        status="completed",
        started_at=start_time,
        completed_at=datetime.utcnow()
    )
    
    return result


@router.get("/logs")
async def get_traffic_logs(
    limit: int = 100,
    current_user: dict = Depends(get_current_user)
):
    """Get recent traffic simulation logs"""
    
    # Return recent logs
    recent_logs = simulation_logs[-limit:] if simulation_logs else []
    
    return {
        "logs": recent_logs,
        "total_logs": len(simulation_logs),
        "last_updated": datetime.utcnow().isoformat()
    }


@router.websocket("/logs/live")
async def websocket_traffic_logs(websocket: WebSocket):
    """WebSocket endpoint for live traffic log updates"""
    await websocket.accept()
    active_connections.append(websocket)
    
    try:
        while True:
            # Send periodic log updates
            await asyncio.sleep(5)  # Send update every 5 seconds
            
            # Generate random log entry
            log_entry = {
                "id": f"LIVE-{datetime.utcnow().strftime('%H%M%S')}",
                "timestamp": datetime.utcnow().isoformat(),
                "event_type": random.choice(["login_attempt", "data_access", "file_download"]),
                "user": f"user{random.randint(1, 100)}@company.com",
                "ip": f"192.168.{random.randint(1, 255)}.{random.randint(1, 255)}",
                "severity": random.choice(["Low", "Medium", "High"]),
                "message": "Live traffic simulation event",
                "details": {
                    "confidence": round(random.uniform(0.3, 0.95), 2),
                    "source": "live_simulation"
                }
            }
            
            await websocket.send_text(json.dumps(log_entry))
            
    except WebSocketDisconnect:
        active_connections.remove(websocket)


@router.get("/stats")
async def get_traffic_stats(current_user: dict = Depends(get_current_user)):
    """Get traffic simulation statistics"""
    
    if not simulation_logs:
        return {
            "total_simulations": 0,
            "total_events": 0,
            "alerts_generated": 0,
            "average_events_per_simulation": 0
        }
    
    # Calculate stats
    total_events = len(simulation_logs)
    alerts_generated = len([log for log in simulation_logs if log.get("severity") in ["Critical", "High"]])
    
    return {
        "total_simulations": len(set(log.get("simulation_id", "unknown") for log in simulation_logs)),
        "total_events": total_events,
        "alerts_generated": alerts_generated,
        "average_events_per_simulation": round(total_events / max(1, len(set(log.get("simulation_id", "unknown") for log in simulation_logs))), 2),
        "severity_breakdown": {
            "Critical": len([log for log in simulation_logs if log.get("severity") == "Critical"]),
            "High": len([log for log in simulation_logs if log.get("severity") == "High"]),
            "Medium": len([log for log in simulation_logs if log.get("severity") == "Medium"]),
            "Low": len([log for log in simulation_logs if log.get("severity") == "Low"])
        },
        "last_simulation": simulation_logs[-1]["timestamp"] if simulation_logs else None
    }
