import resend
from typing import Dict, Any, List
from core.config import settings
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class EmailService:
    def __init__(self):
        if settings.resend_api_key:
            resend.api_key = settings.resend_api_key

    async def send_playbook_notification(self, 
                                       playbook_name: str, 
                                       alert_id: str, 
                                       client_name: str,
                                       execution_status: str,
                                       recipients: List[str]) -> bool:
        """Send playbook execution notification"""
        try:
            if not settings.resend_api_key:
                logger.warning("Resend API key not configured")
                return False

            subject = f"⚠️ Automated Incident Response Executed - {client_name}"
            
            html_content = f"""
            <html>
            <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                    <h2 style="color: #e74c3c;">🚨 Security Incident Response</h2>
                    
                    <div style="background: #f8f9fa; padding: 15px; border-radius: 5px; margin: 20px 0;">
                        <h3>Playbook Execution Details</h3>
                        <ul>
                            <li><strong>Client:</strong> {client_name}</li>
                            <li><strong>Playbook:</strong> {playbook_name}</li>
                            <li><strong>Alert ID:</strong> {alert_id}</li>
                            <li><strong>Status:</strong> {execution_status}</li>
                            <li><strong>Timestamp:</strong> {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}</li>
                        </ul>
                    </div>
                    
                    <div style="background: #fff3cd; padding: 15px; border-radius: 5px; border-left: 4px solid #ffc107;">
                        <h4>Actions Taken:</h4>
                        <ul>
                            <li>Automated threat response initiated</li>
                            <li>Security measures implemented</li>
                            <li>Incident logged for review</li>
                            <li>Monitoring enhanced for affected systems</li>
                        </ul>
                    </div>
                    
                    <p style="margin-top: 20px;">
                        <strong>Next Steps:</strong> Please review the incident details in the AI Alchemist dashboard 
                        and verify that all security measures are functioning correctly.
                    </p>
                    
                    <hr style="margin: 30px 0;">
                    <p style="font-size: 12px; color: #666;">
                        This is an automated notification from AI Alchemist MSP Security Co-Pilot.
                    </p>
                </div>
            </body>
            </html>
            """

            params = {
                "from": "AI Alchemist <noreply@ai-alchemist.com>",
                "to": recipients,
                "subject": subject,
                "html": html_content,
            }

            email = resend.Emails.send(params)
            logger.info(f"Playbook notification sent: {email}")
            return True

        except Exception as e:
            logger.error(f"Failed to send playbook notification: {e}")
            return False

    async def send_critical_alert_notification(self,
                                             alert_data: Dict[str, Any],
                                             client_name: str,
                                             recipients: List[str]) -> bool:
        """Send critical alert notification"""
        try:
            if not settings.resend_api_key:
                logger.warning("Resend API key not configured")
                return False

            subject = f"🚨 CRITICAL Security Alert - {client_name}"
            
            html_content = f"""
            <html>
            <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                    <h2 style="color: #dc3545;">🚨 CRITICAL SECURITY ALERT</h2>
                    
                    <div style="background: #f8d7da; padding: 15px; border-radius: 5px; border: 1px solid #f5c6cb; margin: 20px 0;">
                        <h3>Alert Details</h3>
                        <ul>
                            <li><strong>Client:</strong> {client_name}</li>
                            <li><strong>Alert Type:</strong> {alert_data.get('type', 'Unknown')}</li>
                            <li><strong>Severity:</strong> {alert_data.get('severity', 'Unknown')}</li>
                            <li><strong>User:</strong> {alert_data.get('user', 'Unknown')}</li>
                            <li><strong>Confidence:</strong> {alert_data.get('confidence', 0) * 100:.1f}%</li>
                            <li><strong>Timestamp:</strong> {alert_data.get('timestamp', 'Unknown')}</li>
                        </ul>
                    </div>
                    
                    <div style="background: #d1ecf1; padding: 15px; border-radius: 5px; border-left: 4px solid #17a2b8;">
                        <h4>Immediate Actions Required:</h4>
                        <ul>
                            <li>Review alert details in dashboard</li>
                            <li>Investigate user activity</li>
                            <li>Consider running incident response playbook</li>
                            <li>Monitor for additional indicators</li>
                        </ul>
                    </div>
                    
                    <p style="margin-top: 20px;">
                        <a href="http://localhost:5173" style="background: #007bff; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px;">
                            View in Dashboard
                        </a>
                    </p>
                    
                    <hr style="margin: 30px 0;">
                    <p style="font-size: 12px; color: #666;">
                        This is an automated notification from AI Alchemist MSP Security Co-Pilot.
                    </p>
                </div>
            </body>
            </html>
            """

            params = {
                "from": "AI Alchemist <alerts@ai-alchemist.com>",
                "to": recipients,
                "subject": subject,
                "html": html_content,
            }

            email = resend.Emails.send(params)
            logger.info(f"Critical alert notification sent: {email}")
            return True

        except Exception as e:
            logger.error(f"Failed to send critical alert notification: {e}")
            return False

# Global email service instance
email_service = EmailService()