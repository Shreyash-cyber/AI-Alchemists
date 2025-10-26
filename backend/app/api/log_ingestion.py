from fastapi import APIRouter, HTTPException, Header, Depends
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime
from core.database import db
from services.log_parser import log_parser
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

class LogEntry(BaseModel):
    timestamp: str
    raw_log: str
    source: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = {}

class LogBatch(BaseModel):
    logs: List[LogEntry]

async def verify_api_key(x_api_key: str = Header(...)):
    """Verify client API key"""
    client = await db.fetchrow(
        "SELECT * FROM clients WHERE api_key = $1 AND status = 'active'",
        x_api_key
    )
    if not client:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return client

@router.post("/ingest")
async def ingest_logs(batch: LogBatch, client = Depends(verify_api_key)):
    """Ingest logs from client systems"""
    processed = 0
    errors = []
    
    for log_entry in batch.logs:
        try:
            parsed = await log_parser.parse(log_entry.raw_log, log_entry.source)
            
            # Store in database
            event_id = await db.fetchval("""
                INSERT INTO security_events 
                (client_id, event_type, severity, source_ip, user_identifier, 
                 timestamp, raw_log, parsed_data, created_at)
                VALUES ($1, $2, $3, $4, $5, $6, $7, $8, NOW())
                RETURNING id
            """, 
                client['id'],
                parsed['event_type'],
                parsed['severity'],
                parsed.get('source_ip'),
                parsed.get('user'),
                parsed['timestamp'],
                log_entry.raw_log,
                parsed['parsed_data']
            )
            
            # Store in vector DB for AI learning
            from services.vector_db import vector_db
            await vector_db.store_event(client['id'], event_id, parsed)
            
            # Check for anomalies with AI
            from services.adaptive_ai import adaptive_ai
            prediction = await adaptive_ai.detect_anomalies(client['id'], [parsed])
            
            if prediction.get('anomalies_detected', 0) > 0:
                anomaly = prediction['anomalies'][0]
                # Create alert
                await db.execute("""
                    INSERT INTO alerts 
                    (client_id, event_id, alert_type, severity, confidence, status, title, description)
                    VALUES ($1, $2, $3, $4, $5, 'open', $6, $7)
                """,
                    client['id'],
                    event_id,
                    parsed['event_type'],
                    anomaly['risk_level'],
                    anomaly['confidence'],
                    f"AI Detected: {parsed['event_type']}",
                    anomaly.get('explanation', 'Anomaly detected by AI')
                )
            
            processed += 1
        except Exception as e:
            logger.error(f"Failed to process log: {e}")
            errors.append(str(e))
    
    return {
        "status": "success",
        "processed": processed,
        "total": len(batch.logs),
        "errors": errors[:5] if errors else []
    }

@router.get("/stats")
async def get_ingestion_stats(client = Depends(verify_api_key)):
    """Get log ingestion statistics"""
    stats = await db.fetchrow("""
        SELECT 
            COUNT(*) as total_events,
            COUNT(*) FILTER (WHERE timestamp > NOW() - INTERVAL '24 hours') as last_24h,
            COUNT(*) FILTER (WHERE timestamp > NOW() - INTERVAL '1 hour') as last_hour
        FROM security_events
        WHERE client_id = $1
    """, client['id'])
    
    return dict(stats)
