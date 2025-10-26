from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from core.auth import get_current_user
from services.cache_service import cache_service

router = APIRouter()

class UserPreferences(BaseModel):
    dark_mode: bool = False
    notifications_enabled: bool = True

class NotificationMarkRead(BaseModel):
    notification_ids: list[str]

@router.get("/preferences")
async def get_preferences(current_user: dict = Depends(get_current_user)):
    """Get user preferences from Redis"""
    user_id = current_user.get("sub", "demo_user")
    key = f"user_prefs:{user_id}"
    
    prefs = await cache_service.get(key)
    if not prefs:
        # Default preferences
        prefs = {"dark_mode": False, "notifications_enabled": True}
    
    return prefs

@router.post("/preferences")
async def save_preferences(
    preferences: UserPreferences,
    current_user: dict = Depends(get_current_user)
):
    """Save user preferences to Redis with 30-day expiration"""
    user_id = current_user.get("sub", "demo_user")
    key = f"user_prefs:{user_id}"
    
    # Save for 30 days (2592000 seconds)
    success = await cache_service.set(key, preferences.dict(), expire=2592000)
    
    if not success:
        raise HTTPException(status_code=500, detail="Failed to save preferences")
    
    return {"message": "Preferences saved successfully", "preferences": preferences}

@router.post("/notifications/mark-read")
async def mark_notifications_read(
    data: NotificationMarkRead,
    current_user: dict = Depends(get_current_user)
):
    """Mark notifications as read"""
    user_id = current_user.get("sub", "demo_user")
    
    for notif_id in data.notification_ids:
        key = f"notification_read:{user_id}:{notif_id}"
        await cache_service.set(key, True, expire=2592000)
    
    return {"message": "Notifications marked as read"}

@router.get("/ai-progress")
async def get_ai_progress(current_user: dict = Depends(get_current_user)):
    """Get AI learning progress metrics"""
    # Simulated AI progress data
    return {
        "days_learning": 15,
        "accuracy": 94.2,
        "improvement": 34.0,
        "threats_prevented_today": 12,
        "response_time_seconds": 8.3,
        "false_positive_reduction": 93,
        "events_processed": 2847,
        "daily_improvement": 0.8  # Daily improvement percentage
    }
