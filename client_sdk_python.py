"""
AI Alchemist Client SDK for Python
Send logs to AI Alchemist MSP Security Co-Pilot
"""

import requests
import json
from datetime import datetime
from typing import List, Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

class AIAlchemistClient:
    """Client SDK for sending logs to AI Alchemist"""
    
    def __init__(self, api_key: str, endpoint: str = "http://localhost:8000"):
        self.api_key = api_key
        self.endpoint = endpoint
        self.buffer = []
        self.buffer_size = 100
    
    def log(self, message: str, level: str = "info", **metadata):
        """Log a message"""
        log_entry = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "raw_log": json.dumps({
                "level": level,
                "message": message,
                **metadata
            }),
            "source": "python_sdk"
        }
        
        self.buffer.append(log_entry)
        
        if len(self.buffer) >= self.buffer_size:
            self.flush()
    
    def send_log(self, log_entry: str, source: str = "application"):
        """Send single log entry"""
        payload = {
            "logs": [{
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "raw_log": log_entry,
                "source": source
            }]
        }
        
        return self._send(payload)
    
    def send_logs_batch(self, logs: List[str], source: str = "application"):
        """Send multiple logs"""
        payload = {
            "logs": [
                {
                    "timestamp": datetime.utcnow().isoformat() + "Z",
                    "raw_log": log,
                    "source": source
                }
                for log in logs
            ]
        }
        
        return self._send(payload)
    
    def flush(self):
        """Flush buffered logs"""
        if not self.buffer:
            return
        
        payload = {"logs": self.buffer.copy()}
        self.buffer.clear()
        
        return self._send(payload)
    
    def _send(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Send payload to API"""
        try:
            response = requests.post(
                f"{self.endpoint}/api/v1/logs/ingest",
                headers={
                    "X-API-Key": self.api_key,
                    "Content-Type": "application/json"
                },
                json=payload,
                timeout=10
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Failed to send logs: {e}")
            return {"status": "error", "message": str(e)}
    
    def __del__(self):
        """Flush on cleanup"""
        self.flush()


# Usage Examples
if __name__ == "__main__":
    # Initialize client
    client = AIAlchemistClient(
        api_key="demo_api_key_12345",
        endpoint="http://localhost:8000"
    )
    
    # Example 1: Simple log
    client.log("User logged in", level="info", user="john@example.com", ip="192.168.1.1")
    
    # Example 2: Send single log
    result = client.send_log("User john@example.com logged in from 192.168.1.1")
    print(result)
    
    # Example 3: Send batch
    logs = [
        "User login attempt from 192.168.1.1",
        "Failed authentication for user admin",
        "Successful login for user john@example.com"
    ]
    result = client.send_logs_batch(logs)
    print(result)
    
    # Example 4: Structured logging
    client.log(
        "Database query executed",
        level="info",
        query_time_ms=45,
        table="users",
        operation="SELECT"
    )
    
    # Flush remaining logs
    client.flush()
