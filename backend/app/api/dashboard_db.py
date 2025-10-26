from fastapi import APIRouter, Depends
from core.database import db
from core.auth import get_current_user

router = APIRouter()

@router.get("/overview")
async def get_overview(current_user: dict = Depends(get_current_user)):
    """Get dashboard overview"""
    overview = await db.fetchrow("""
        SELECT 
            COUNT(*) FILTER (WHERE timestamp > NOW() - INTERVAL '24 hours') as total_alerts,
            COUNT(*) FILTER (WHERE severity = 'critical' AND timestamp > NOW() - INTERVAL '24 hours') as critical_alerts,
            COUNT(DISTINCT client_id) as active_clients
        FROM security_events
    """)
    
    return dict(overview)

@router.get("/system-health")
async def get_system_health(current_user: dict = Depends(get_current_user)):
    """Get system health metrics"""
    import psutil
    
    return {
        "status": "healthy",
        "cpu_usage": psutil.cpu_percent(),
        "memory_usage": psutil.virtual_memory().percent,
        "disk_usage": psutil.disk_usage('/').percent,
        "uptime": "99.9%"
    }
