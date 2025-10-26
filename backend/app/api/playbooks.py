from fastapi import APIRouter, Depends, HTTPException
from typing import List, Dict, Any
from pydantic import BaseModel
from models.playbook import Playbook, PlaybookExecution, PlaybookLog
from core.auth import get_current_user
from services.email_service import email_service
from datetime import datetime, timedelta
import random
import asyncio

router = APIRouter()

# Demo playbooks data
demo_playbooks = [
    {
        "id": 1,
        "name": "Incident Response",
        "description": "Automated incident response workflow for security alerts",
        "icon": "🚨",
        "steps": ["Isolate user", "Collect evidence", "Notify team", "Generate report"],
        "estimated_time": "5-10 minutes",
        "success_rate": 0.92
    },
    {
        "id": 2,
        "name": "User Account Lockdown",
        "description": "Secure compromised user accounts and reset credentials",
        "icon": "🔒",
        "steps": ["Disable account", "Reset password", "Revoke sessions", "Audit access"],
        "estimated_time": "2-5 minutes",
        "success_rate": 0.95
    },
    {
        "id": 3,
        "name": "Network Isolation",
        "description": "Isolate suspicious network traffic and block threats",
        "icon": "🌐",
        "steps": ["Block IP", "Update firewall", "Monitor traffic", "Generate logs"],
        "estimated_time": "3-7 minutes",
        "success_rate": 0.88
    },
    {
        "id": 4,
        "name": "Malware Containment",
        "description": "Contain and remove malware from infected systems",
        "icon": "🦠",
        "steps": ["Quarantine system", "Run scan", "Remove threats", "Update definitions"],
        "estimated_time": "10-20 minutes",
        "success_rate": 0.85
    },
    {
        "id": 5,
        "name": "Data Breach Response",
        "description": "Comprehensive response to data breach incidents",
        "icon": "📊",
        "steps": ["Assess scope", "Contain breach", "Notify stakeholders", "Legal compliance"],
        "estimated_time": "30-60 minutes",
        "success_rate": 0.78
    }
]

# In-memory storage for execution logs
execution_logs = []


class PlaybookRunRequest(BaseModel):
    alert_id: str
    playbook_id: int
    parameters: Dict[str, Any] = {}


@router.get("/", response_model=List[Playbook])
async def get_playbooks(current_user: dict = Depends(get_current_user)):
    """Get list of available playbooks"""
    
    playbooks = []
    for pb_data in demo_playbooks:
        playbook = Playbook(
            id=pb_data["id"],
            name=pb_data["name"],
            description=pb_data["description"],
            icon=pb_data["icon"],
            steps=pb_data["steps"],
            estimated_time=pb_data["estimated_time"],
            success_rate=pb_data["success_rate"],
            created_at=datetime.utcnow() - timedelta(days=random.randint(30, 365)),
            updated_at=datetime.utcnow() - timedelta(days=random.randint(1, 30)),
            is_active=True,
            category="Security Automation"
        )
        playbooks.append(playbook)
    
    return playbooks


@router.get("/{playbook_id}")
async def get_playbook(playbook_id: int, current_user: dict = Depends(get_current_user)):
    """Get specific playbook details"""
    
    pb_data = next((pb for pb in demo_playbooks if pb["id"] == playbook_id), None)
    if not pb_data:
        raise HTTPException(status_code=404, detail="Playbook not found")
    
    return Playbook(
        id=pb_data["id"],
        name=pb_data["name"],
        description=pb_data["description"],
        icon=pb_data["icon"],
        steps=pb_data["steps"],
        estimated_time=pb_data["estimated_time"],
        success_rate=pb_data["success_rate"],
        created_at=datetime.utcnow() - timedelta(days=random.randint(30, 365)),
        updated_at=datetime.utcnow() - timedelta(days=random.randint(1, 30)),
        is_active=True,
        category="Security Automation"
    )


@router.post("/run", response_model=PlaybookExecution)
async def run_playbook(
    request: PlaybookRunRequest,
    current_user: dict = Depends(get_current_user)
):
    """Execute a playbook for a specific alert"""
    
    # Find playbook
    pb_data = next((pb for pb in demo_playbooks if pb["id"] == request.playbook_id), None)
    if not pb_data:
        raise HTTPException(status_code=404, detail="Playbook not found")
    
    execution_id = f"EXEC-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}-{request.playbook_id}"
    start_time = datetime.utcnow()
    
    # Simulate playbook execution
    await asyncio.sleep(2)  # Simulate processing time
    
    # Determine success based on success rate
    success = random.random() < pb_data["success_rate"]
    status = "completed" if success else "failed"
    
    # Create execution log
    log_entry = {
        "execution_id": execution_id,
        "playbook_id": request.playbook_id,
        "playbook_name": pb_data["name"],
        "alert_id": request.alert_id,
        "status": status,
        "started_at": start_time,
        "completed_at": datetime.utcnow(),
        "executed_by": current_user.get("username", "system"),
        "steps_completed": len(pb_data["steps"]) if success else random.randint(1, len(pb_data["steps"])-1),
        "total_steps": len(pb_data["steps"]),
        "error_message": None if success else "Simulated execution failure"
    }
    
    execution_logs.append(log_entry)
    
    # Send email notification
    await email_service.send_playbook_notification(
        playbook_name=pb_data["name"],
        alert_id=request.alert_id,
        client_name="Demo Client",
        execution_status=status,
        recipients=["admin@company.com"]
    )
    
    return PlaybookExecution(
        execution_id=execution_id,
        playbook_id=request.playbook_id,
        playbook_name=pb_data["name"],
        alert_id=request.alert_id,
        status=status,
        started_at=start_time,
        completed_at=datetime.utcnow(),
        executed_by=current_user.get("username", "system"),
        steps_completed=log_entry["steps_completed"],
        total_steps=log_entry["total_steps"],
        success_rate=pb_data["success_rate"],
        message="Playbook executed successfully" if success else "Playbook execution failed",
        error_message=log_entry["error_message"]
    )


@router.get("/logs", response_model=List[PlaybookLog])
async def get_playbook_logs(
    limit: int = 50,
    current_user: dict = Depends(get_current_user)
):
    """Get recent playbook execution logs"""
    
    # Return recent logs
    recent_logs = execution_logs[-limit:] if execution_logs else []
    
    logs = []
    for log_data in recent_logs:
        log = PlaybookLog(
            execution_id=log_data["execution_id"],
            playbook_name=log_data["playbook_name"],
            alert_id=log_data["alert_id"],
            status=log_data["status"],
            executed_at=log_data["started_at"],
            executed_by=log_data["executed_by"],
            duration=(log_data["completed_at"] - log_data["started_at"]).total_seconds(),
            steps_completed=log_data["steps_completed"],
            total_steps=log_data["total_steps"],
            error_message=log_data["error_message"]
        )
        logs.append(log)
    
    return logs


@router.get("/stats")
async def get_playbook_stats(current_user: dict = Depends(get_current_user)):
    """Get playbook execution statistics"""
    
    if not execution_logs:
        return {
            "total_executions": 0,
            "successful_executions": 0,
            "failed_executions": 0,
            "success_rate": 0.0,
            "average_duration": 0.0,
            "most_used_playbook": None
        }
    
    successful = len([log for log in execution_logs if log["status"] == "completed"])
    failed = len([log for log in execution_logs if log["status"] == "failed"])
    
    # Calculate average duration
    durations = [(log["completed_at"] - log["started_at"]).total_seconds() for log in execution_logs]
    avg_duration = sum(durations) / len(durations) if durations else 0
    
    # Find most used playbook
    playbook_usage = {}
    for log in execution_logs:
        pb_name = log["playbook_name"]
        playbook_usage[pb_name] = playbook_usage.get(pb_name, 0) + 1
    
    most_used = max(playbook_usage.items(), key=lambda x: x[1])[0] if playbook_usage else None
    
    return {
        "total_executions": len(execution_logs),
        "successful_executions": successful,
        "failed_executions": failed,
        "success_rate": round(successful / len(execution_logs), 2) if execution_logs else 0.0,
        "average_duration": round(avg_duration, 2),
        "most_used_playbook": most_used,
        "playbook_usage": playbook_usage
    }