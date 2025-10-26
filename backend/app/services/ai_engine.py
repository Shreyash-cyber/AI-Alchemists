import openai
import anthropic
import google.generativeai as genai
from typing import Dict, Any, Optional, List
from core.config import settings
from tenacity import retry, stop_after_attempt, wait_exponential
import json
import logging

logger = logging.getLogger(__name__)

class AIEngine:
    def __init__(self):
        self.openai_client = None
        self.anthropic_client = None
        
        try:
            if settings.openai_api_key and settings.openai_api_key != "your-openai-api-key":
                self.openai_client = openai.OpenAI(api_key=settings.openai_api_key)
        except Exception as e:
            logger.warning(f"OpenAI client initialization failed: {e}")
        
        try:
            if settings.anthropic_api_key and settings.anthropic_api_key != "your-anthropic-api-key":
                self.anthropic_client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
        except Exception as e:
            logger.warning(f"Anthropic client initialization failed: {e}")
        
        try:
            if settings.google_api_key and settings.google_api_key != "your-google-api-key":
                genai.configure(api_key=settings.google_api_key)
        except Exception as e:
            logger.warning(f"Google AI client initialization failed: {e}")

    def smart_route_model(self, task_type: str) -> str:
        """Route to best model based on task type"""
        routing = {
            "summarization": "groq",
            "threat_analysis": "openai",
            "structured_response": "anthropic",
            "pattern_generation": "google"
        }
        return routing.get(task_type, "openai")

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def generate_security_report(self, alert_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate AI-powered security report"""
        try:
            prompt = f"""
            Generate a comprehensive security report for this alert:
            
            Alert ID: {alert_data.get('id')}
            Type: {alert_data.get('type')}
            Severity: {alert_data.get('severity')}
            User: {alert_data.get('user')}
            Confidence: {alert_data.get('confidence', 0) * 100}%
            
            Provide:
            1. Risk Assessment (2-3 sentences)
            2. Threat Analysis (detailed explanation)
            3. Recommended Actions (5 specific steps)
            4. Impact Assessment (business impact)
            5. Confidence Score (0-100)
            
            Format as JSON with keys: risk_assessment, threat_analysis, recommended_actions, impact_assessment, confidence_score
            """
            
            if self.openai_client:
                response = self.openai_client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.3,
                    max_tokens=1000
                )
                content = response.choices[0].message.content
                
                try:
                    return json.loads(content)
                except json.JSONDecodeError:
                    return self._fallback_report(alert_data)
            
            return self._fallback_report(alert_data)
            
        except Exception as e:
            logger.error(f"AI report generation failed: {e}")
            return self._fallback_report(alert_data)

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def generate_traffic_pattern(self, complexity: str, event_count: int) -> List[Dict[str, Any]]:
        """Generate realistic traffic patterns"""
        try:
            prompt = f"""
            Generate {event_count} realistic security event logs with {complexity} complexity.
            
            Include varied:
            - Event types: login_attempt, data_access, file_download, network_scan, privilege_escalation
            - Users: mix of normal and suspicious usernames
            - IP addresses: realistic ranges
            - Timestamps: recent timeframe
            - Risk levels: Critical, High, Medium, Low
            
            Return as JSON array with keys: event_type, user, ip_address, timestamp, severity, message
            """
            
            if settings.google_api_key:
                model = genai.GenerativeModel('gemini-1.5-flash')
                response = model.generate_content(prompt)
                
                try:
                    return json.loads(response.text)
                except json.JSONDecodeError:
                    return self._fallback_traffic_pattern(event_count)
            
            return self._fallback_traffic_pattern(event_count)
            
        except Exception as e:
            logger.error(f"Traffic pattern generation failed: {e}")
            return self._fallback_traffic_pattern(event_count)

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def suggest_playbook(self, alert_summary: str) -> Dict[str, Any]:
        """Suggest appropriate playbook for alert"""
        try:
            prompt = f"""
            Based on this security alert: {alert_summary}
            
            Suggest the most appropriate incident response playbook.
            
            Available playbooks:
            1. Incident Response - General security incidents
            2. User Account Lockdown - Compromised accounts
            3. Network Isolation - Network-based threats
            4. Malware Containment - Malware infections
            5. Data Breach Response - Data exfiltration
            
            Return JSON with: playbook_id, playbook_name, confidence, reasoning
            """
            
            if self.anthropic_client:
                response = self.anthropic_client.messages.create(
                    model="claude-3-5-sonnet-20241022",
                    max_tokens=500,
                    messages=[{"role": "user", "content": prompt}]
                )
                
                try:
                    return json.loads(response.content[0].text)
                except json.JSONDecodeError:
                    return self._fallback_playbook_suggestion()
            
            return self._fallback_playbook_suggestion()
            
        except Exception as e:
            logger.error(f"Playbook suggestion failed: {e}")
            return self._fallback_playbook_suggestion()

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def summarize_alerts(self, alerts: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate AI summary of recent alerts"""
        try:
            alert_summary = "\n".join([
                f"- {alert.get('type')} ({alert.get('severity')}) - {alert.get('user')}"
                for alert in alerts[:10]
            ])
            
            prompt = f"""
            Summarize these recent security alerts:
            {alert_summary}
            
            Provide:
            1. Overall threat level (Low/Medium/High/Critical)
            2. Key patterns identified
            3. Top 3 concerns
            4. Recommended focus areas
            
            Keep it concise for dashboard display.
            Return as JSON with keys: threat_level, patterns, concerns, recommendations
            """
            
            if self.openai_client:
                response = self.openai_client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.2,
                    max_tokens=400
                )
                
                try:
                    return json.loads(response.choices[0].message.content)
                except json.JSONDecodeError:
                    return self._fallback_summary(alerts)
            
            return self._fallback_summary(alerts)
            
        except Exception as e:
            logger.error(f"Alert summarization failed: {e}")
            return self._fallback_summary(alerts)

    def _fallback_report(self, alert_data: Dict[str, Any]) -> Dict[str, Any]:
        """Fallback report when AI fails"""
        return {
            "risk_assessment": f"Security alert detected with {alert_data.get('severity', 'unknown')} severity level.",
            "threat_analysis": f"Alert type '{alert_data.get('type')}' requires investigation for user {alert_data.get('user')}.",
            "recommended_actions": [
                "Investigate user activity logs",
                "Check for additional indicators",
                "Implement temporary access restrictions",
                "Monitor for lateral movement",
                "Document findings"
            ],
            "impact_assessment": "Potential security risk requiring immediate attention.",
            "confidence_score": 75
        }

    def _fallback_traffic_pattern(self, count: int) -> List[Dict[str, Any]]:
        """Fallback traffic pattern when AI fails"""
        import random
        from datetime import datetime, timedelta
        
        events = []
        event_types = ["login_attempt", "data_access", "file_download", "network_scan"]
        severities = ["Low", "Medium", "High", "Critical"]
        
        for i in range(min(count, 50)):
            events.append({
                "event_type": random.choice(event_types),
                "user": f"user{random.randint(1, 100)}@company.com",
                "ip_address": f"192.168.{random.randint(1, 255)}.{random.randint(1, 255)}",
                "timestamp": (datetime.utcnow() - timedelta(minutes=random.randint(1, 60))).isoformat(),
                "severity": random.choice(severities),
                "message": f"Simulated {random.choice(event_types)} event"
            })
        
        return events

    def _fallback_playbook_suggestion(self) -> Dict[str, Any]:
        """Fallback playbook suggestion when AI fails"""
        return {
            "playbook_id": 1,
            "playbook_name": "Incident Response",
            "confidence": 0.8,
            "reasoning": "General incident response playbook recommended for security alerts."
        }

    def _fallback_summary(self, alerts: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Fallback summary when AI fails"""
        critical_count = len([a for a in alerts if a.get('severity') == 'Critical'])
        
        return {
            "threat_level": "High" if critical_count > 3 else "Medium",
            "patterns": ["Multiple security events detected", "User activity anomalies"],
            "concerns": ["Critical alerts present", "Potential security breach", "User account compromise"],
            "recommendations": ["Investigate critical alerts", "Review user access", "Enhance monitoring"]
        }

# Global AI engine instance
ai_engine = AIEngine()