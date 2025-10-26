from datetime import datetime, timedelta
from typing import List, Dict, Any
import random
import uuid


def generate_alert_id() -> str:
    """Generate unique alert ID"""
    return f"ALERT-{uuid.uuid4().hex[:8].upper()}"


def generate_report_id() -> str:
    """Generate unique report ID"""
    return f"RPT-{uuid.uuid4().hex[:8].upper()}"


def generate_playbook_id() -> str:
    """Generate unique playbook ID"""
    return f"PB-{uuid.uuid4().hex[:8].upper()}"


def get_random_timestamp(hours_back: int = 24) -> datetime:
    """Generate random timestamp within specified hours"""
    now = datetime.utcnow()
    random_hours = random.randint(0, hours_back)
    return now - timedelta(hours=random_hours)


def get_severity_color(severity: str) -> str:
    """Get color code for severity level"""
    colors = {
        "Critical": "#ef4444",
        "High": "#f97316", 
        "Medium": "#f59e0b",
        "Low": "#10b981"
    }
    return colors.get(severity, "#6b7280")


def calculate_confidence_score(severity: str, user_risk: str) -> float:
    """Calculate AI confidence score based on severity and user risk"""
    base_scores = {
        "Critical": 0.9,
        "High": 0.7,
        "Medium": 0.5,
        "Low": 0.3
    }
    
    risk_multipliers = {
        "High": 1.1,
        "Medium": 1.0,
        "Low": 0.9
    }
    
    base_score = base_scores.get(severity, 0.5)
    multiplier = risk_multipliers.get(user_risk, 1.0)
    
    return min(1.0, base_score * multiplier)


def generate_demo_alert_data() -> List[Dict[str, Any]]:
    """Generate demo alert data"""
    alert_types = [
        "Unauthorized Access Attempt",
        "Suspicious Login Pattern", 
        "Data Exfiltration Attempt",
        "Privilege Escalation",
        "Malware Detection",
        "Policy Violation",
        "Anomalous Network Traffic",
        "Failed Authentication"
    ]
    
    users = [
        "admin@healthcare.com",
        "user@retail.com", 
        "analyst@techstartup.com",
        "guest@finance.com",
        "system@manufacturing.com"
    ]
    
    severities = ["Critical", "High", "Medium", "Low"]
    statuses = ["active", "investigating", "resolved", "false_positive"]
    
    alerts = []
    for i in range(50):
        alert = {
            "id": generate_alert_id(),
            "type": random.choice(alert_types),
            "severity": random.choice(severities),
            "user": random.choice(users),
            "timestamp": get_random_timestamp(168),  # Last 7 days
            "confidence": calculate_confidence_score(
                random.choice(severities), 
                random.choice(["High", "Medium", "Low"])
            ),
            "status": random.choice(statuses),
            "client_id": random.randint(1, 5),
            "description": f"Detected {random.choice(alert_types).lower()} for user {random.choice(users)}"
        }
        alerts.append(alert)
    
    return sorted(alerts, key=lambda x: x["timestamp"], reverse=True)


def generate_demo_analytics_data() -> Dict[str, Any]:
    """Generate demo analytics data"""
    # Trend data for last 7 days
    trend_data = []
    for i in range(7):
        date = datetime.utcnow() - timedelta(days=6-i)
        trend_data.append({
            "date": date.strftime("%Y-%m-%d"),
            "alerts": random.randint(10, 50),
            "threats": random.randint(2, 15),
            "resolved": random.randint(5, 30)
        })
    
    # Severity distribution
    severity_data = [
        {"name": "Critical", "value": random.randint(5, 15), "color": "#ef4444"},
        {"name": "High", "value": random.randint(15, 30), "color": "#f97316"},
        {"name": "Medium", "value": random.randint(20, 40), "color": "#f59e0b"},
        {"name": "Low", "value": random.randint(10, 25), "color": "#10b981"}
    ]
    
    # Top users
    top_users = [
        {"user": "admin@healthcare.com", "alerts": random.randint(20, 50), "risk": "High"},
        {"user": "user@retail.com", "alerts": random.randint(15, 35), "risk": "Medium"},
        {"user": "analyst@techstartup.com", "alerts": random.randint(10, 25), "risk": "Critical"},
        {"user": "guest@finance.com", "alerts": random.randint(5, 15), "risk": "Low"},
        {"user": "system@manufacturing.com", "alerts": random.randint(8, 20), "risk": "Medium"}
    ]
    
    return {
        "trends": trend_data,
        "severity_distribution": severity_data,
        "top_users": top_users
    }
