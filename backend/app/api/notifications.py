from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect
from typing import List, Dict, Any
from pydantic import BaseModel
from core.auth import get_current_user
from datetime import datetime, timedelta
import json
import asyncio
import random

router = APIRouter()

# In-memory storage for notifications
notifications_store = []
active_connections: List[WebSocket] = []


class Notification(BaseModel):
    id: str
    type: str  # alert, playbook, traffic, system
    title: str
    message: str
    severity: str  # info, warning, error, success
    timestamp: datetime
    read: bool = False
    user_id: int = None
    metadata: Dict[str, Any] = {}


# Generate some initial demo notifications
def generate_demo_notifications():
    demo_notifications = [
        {
            "id": f"NOTIF-{i:06d}",
            "type": random.choice(["alert", "playbook", "traffic", "system"]),
            "title": random.choice([
                "New Security Alert",
                "Playbook Execution Complete",
                "Traffic Simulation Started",
                "System Update Available",
                "Critical Threat Detected",
                "User Account Locked",
                "Backup Completed Successfully"
            ]),
            "message": random.choice([
                "A new high-severity security alert has been detected",
                "Incident response playbook executed successfully",
                "Traffic simulation generated 150 events",
                "System maintenance scheduled for tonight",
                "Suspicious login attempt blocked",
                "User account locked due to multiple failed attempts",
                "Daily backup completed without errors"
            ]),
            "severity": random.choice(["info", "warning", "error", "success"]),
            "timestamp": datetime.utcnow() - timedelta(hours=random.randint(1, 72)),
            "read": random.choice([True, False]),
            "user_id": random.randint(1, 5),
            "metadata": {
                "source": random.choice(["ai_engine", "playbook_runner", "traffic_sim", "system"]),
                "client_id": random.randint(1, 3)
            }
        }
        for i in range(1, 21)
    ]
    return demo_notifications


# Initialize with demo data
notifications_store.extend(generate_demo_notifications())


@router.get("/", response_model=List[Notification])
async def get_notifications(
    limit: int = 50,
    unread_only: bool = False,
    notification_type: str = None,
    current_user: dict = Depends(get_current_user)
):
    """Get recent notifications for the user"""
    
    filtered_notifications = notifications_store.copy()
    
    # Filter by read status
    if unread_only:
        filtered_notifications = [n for n in filtered_notifications if not n["read"]]
    
    # Filter by type
    if notification_type:
        filtered_notifications = [n for n in filtered_notifications if n["type"] == notification_type]
    
    # Sort by timestamp (newest first)
    filtered_notifications.sort(key=lambda x: x["timestamp"], reverse=True)
    
    # Limit results
    filtered_notifications = filtered_notifications[:limit]
    
    # Convert to Notification models
    notifications = []
    for notif_data in filtered_notifications:
        notification = Notification(
            id=notif_data["id"],
            type=notif_data["type"],
            title=notif_data["title"],
            message=notif_data["message"],
            severity=notif_data["severity"],
            timestamp=notif_data["timestamp"],
            read=notif_data["read"],
            user_id=notif_data["user_id"],
            metadata=notif_data["metadata"]
        )
        notifications.append(notification)
    
    return notifications


@router.post("/{notification_id}/read")
async def mark_notification_read(
    notification_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Mark a notification as read"""
    
    # Find and update notification
    for notif in notifications_store:
        if notif["id"] == notification_id:
            notif["read"] = True
            return {"message": "Notification marked as read", "id": notification_id}
    
    return {"error": "Notification not found"}, 404


@router.post("/mark-all-read")
async def mark_all_notifications_read(current_user: dict = Depends(get_current_user)):
    """Mark all notifications as read for the current user"""
    
    user_id = current_user.get("user_id", 1)
    updated_count = 0
    
    for notif in notifications_store:
        if notif["user_id"] == user_id and not notif["read"]:
            notif["read"] = True
            updated_count += 1
    
    return {
        "message": f"Marked {updated_count} notifications as read",
        "updated_count": updated_count
    }


@router.delete("/{notification_id}")
async def delete_notification(
    notification_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Delete a notification"""
    
    global notifications_store
    initial_count = len(notifications_store)
    notifications_store = [n for n in notifications_store if n["id"] != notification_id]
    
    if len(notifications_store) < initial_count:
        return {"message": "Notification deleted successfully", "id": notification_id}
    else:
        return {"error": "Notification not found"}, 404


@router.get("/stats")
async def get_notification_stats(current_user: dict = Depends(get_current_user)):
    """Get notification statistics"""
    
    user_id = current_user.get("user_id", 1)
    user_notifications = [n for n in notifications_store if n["user_id"] == user_id]
    
    if not user_notifications:
        return {
            "total_notifications": 0,
            "unread_count": 0,
            "by_type": {},
            "by_severity": {},
            "recent_count": 0
        }
    
    unread_count = len([n for n in user_notifications if not n["read"]])
    
    # Count by type
    type_counts = {}
    for notif in user_notifications:
        notif_type = notif["type"]
        type_counts[notif_type] = type_counts.get(notif_type, 0) + 1
    
    # Count by severity
    severity_counts = {}
    for notif in user_notifications:
        severity = notif["severity"]
        severity_counts[severity] = severity_counts.get(severity, 0) + 1
    
    # Recent notifications (last 24 hours)
    recent_cutoff = datetime.utcnow() - timedelta(hours=24)
    recent_count = len([n for n in user_notifications if n["timestamp"] >= recent_cutoff])
    
    return {
        "total_notifications": len(user_notifications),
        "unread_count": unread_count,
        "by_type": type_counts,
        "by_severity": severity_counts,
        "recent_count": recent_count,
        "last_notification": max(user_notifications, key=lambda x: x["timestamp"])["timestamp"] if user_notifications else None
    }


@router.websocket("/live")
async def websocket_notifications(websocket: WebSocket):
    """WebSocket endpoint for live notification updates"""
    await websocket.accept()
    active_connections.append(websocket)
    
    try:
        while True:
            # Send periodic notification updates
            await asyncio.sleep(30)  # Send update every 30 seconds
            
            # Generate random notification
            notification_types = ["alert", "playbook", "traffic", "system"]
            severities = ["info", "warning", "error", "success"]
            
            new_notification = {
                "id": f"LIVE-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}",
                "type": random.choice(notification_types),
                "title": "Live Notification",
                "message": "This is a live notification from the system",
                "severity": random.choice(severities),
                "timestamp": datetime.utcnow().isoformat(),
                "read": False,
                "user_id": 1,
                "metadata": {
                    "source": "live_system",
                    "live": True
                }
            }
            
            # Add to store
            notifications_store.append(new_notification)
            
            # Send to all connected clients
            await websocket.send_text(json.dumps(new_notification, default=str))
            
    except WebSocketDisconnect:
        active_connections.remove(websocket)


async def broadcast_notification(notification: dict):
    """Broadcast notification to all connected WebSocket clients"""
    if active_connections:
        message = json.dumps(notification, default=str)
        for connection in active_connections:
            try:
                await connection.send_text(message)
            except:
                # Remove disconnected clients
                active_connections.remove(connection)


@router.post("/send")
async def send_notification(
    notification_data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Send a new notification (for system use)"""
    
    notification = {
        "id": f"NOTIF-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}",
        "type": notification_data.get("type", "system"),
        "title": notification_data.get("title", "System Notification"),
        "message": notification_data.get("message", ""),
        "severity": notification_data.get("severity", "info"),
        "timestamp": datetime.utcnow(),
        "read": False,
        "user_id": notification_data.get("user_id", current_user.get("user_id", 1)),
        "metadata": notification_data.get("metadata", {})
    }
    
    # Add to store
    notifications_store.append(notification)
    
    # Broadcast to connected clients
    await broadcast_notification(notification)
    
    return {
        "message": "Notification sent successfully",
        "notification_id": notification["id"]
    }