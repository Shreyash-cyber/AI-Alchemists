"""
Default anomaly detection rules - work immediately for new clients
These run BEFORE client-specific ML models are trained
"""
from typing import Dict, Any, List
from datetime import datetime
import re

class DefaultAnomalyRules:
    """Rule-based anomaly detection that works from day 1"""
    
    def check_event(self, event: Dict[str, Any]) -> Dict[str, Any]:
        """Check event against default rules"""
        anomalies = []
        risk_score = 0
        
        # Rule 1: Critical severity = automatic flag
        if event.get('severity') in ['critical', 'Critical']:
            anomalies.append("Critical severity event")
            risk_score += 40
        
        # Rule 2: Failed login attempts
        if 'fail' in str(event.get('message', '')).lower() and 'login' in str(event.get('message', '')).lower():
            anomalies.append("Failed login attempt")
            risk_score += 30
        
        # Rule 3: Admin/root user activity
        user = str(event.get('user', '')).lower()
        if any(u in user for u in ['admin', 'root', 'administrator']):
            anomalies.append("Privileged user activity")
            risk_score += 20
        
        # Rule 4: Suspicious IPs (public ranges, known bad)
        ip = event.get('source_ip', '')
        if ip and self._is_suspicious_ip(ip):
            anomalies.append("Suspicious IP address")
            risk_score += 35
        
        # Rule 5: Off-hours activity (midnight to 5 AM)
        try:
            timestamp = datetime.fromisoformat(str(event.get('timestamp', '')).replace('Z', '+00:00'))
            if 0 <= timestamp.hour < 5:
                anomalies.append("Off-hours activity")
                risk_score += 15
        except:
            pass
        
        # Rule 6: High-risk event types
        event_type = event.get('event_type', '')
        if event_type in ['security_threat', 'data_exfiltration', 'privilege_escalation']:
            anomalies.append(f"High-risk event type: {event_type}")
            risk_score += 50
        
        # Rule 7: Multiple rapid events (if provided)
        if event.get('rapid_events', 0) > 10:
            anomalies.append("Rapid event burst detected")
            risk_score += 25
        
        is_anomaly = risk_score >= 50  # Threshold
        
        return {
            "is_anomaly": is_anomaly,
            "confidence": min(risk_score / 100, 0.99),
            "risk_score": risk_score,
            "rules_triggered": anomalies,
            "detection_method": "default_rules"
        }
    
    def _is_suspicious_ip(self, ip: str) -> bool:
        """Check if IP is suspicious"""
        # Known bad ranges (simplified)
        suspicious_patterns = [
            r'^0\.', r'^10\.', r'^127\.', r'^169\.254\.',  # Private/local
            r'^192\.168\.', r'^172\.(1[6-9]|2[0-9]|3[01])\.',  # Private
        ]
        
        for pattern in suspicious_patterns:
            if re.match(pattern, ip):
                return False  # Private IPs not suspicious
        
        # Public IPs from unusual locations could be flagged
        # This is simplified - in production, use GeoIP database
        return False

default_rules = DefaultAnomalyRules()
