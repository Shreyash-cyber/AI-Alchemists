import boto3
from botocore.exceptions import ClientError
from typing import Optional, Dict, Any
from core.config import settings
import logging
from io import BytesIO
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
import json

logger = logging.getLogger(__name__)

class StorageService:
    def __init__(self):
        self.s3_client = None
        if settings.aws_access_key_id and settings.aws_secret_access_key:
            try:
                self.s3_client = boto3.client(
                    's3',
                    aws_access_key_id=settings.aws_access_key_id,
                    aws_secret_access_key=settings.aws_secret_access_key,
                    region_name=settings.aws_region
                )
            except Exception as e:
                logger.warning(f"S3 client initialization failed: {e}")

    async def upload_report(self, report_data: Dict[str, Any], alert_id: str) -> Optional[str]:
        """Upload AI-generated report to S3"""
        try:
            if not self.s3_client:
                logger.warning("S3 client not configured")
                return None

            # Generate PDF report
            pdf_buffer = self._generate_pdf_report(report_data, alert_id)
            
            # Upload to S3
            key = f"reports/AI-{alert_id}.pdf"
            
            self.s3_client.upload_fileobj(
                pdf_buffer,
                settings.aws_bucket_name,
                key,
                ExtraArgs={'ContentType': 'application/pdf'}
            )
            
            # Generate presigned URL
            url = self.s3_client.generate_presigned_url(
                'get_object',
                Params={'Bucket': settings.aws_bucket_name, 'Key': key},
                ExpiresIn=3600  # 1 hour
            )
            
            logger.info(f"Report uploaded to S3: {key}")
            return url

        except ClientError as e:
            logger.error(f"S3 upload failed: {e}")
            return None
        except Exception as e:
            logger.error(f"Report upload failed: {e}")
            return None

    async def get_report_url(self, alert_id: str) -> Optional[str]:
        """Get presigned URL for existing report"""
        try:
            if not self.s3_client:
                return None

            key = f"reports/AI-{alert_id}.pdf"
            
            # Check if object exists
            try:
                self.s3_client.head_object(Bucket=settings.aws_bucket_name, Key=key)
            except ClientError:
                return None
            
            # Generate presigned URL
            url = self.s3_client.generate_presigned_url(
                'get_object',
                Params={'Bucket': settings.aws_bucket_name, 'Key': key},
                ExpiresIn=3600
            )
            
            return url

        except Exception as e:
            logger.error(f"Failed to get report URL: {e}")
            return None

    def _generate_pdf_report(self, report_data: Dict[str, Any], alert_id: str) -> BytesIO:
        """Generate PDF report from AI data"""
        buffer = BytesIO()
        p = canvas.Canvas(buffer, pagesize=letter)
        width, height = letter

        # Title
        p.setFont("Helvetica-Bold", 16)
        p.drawString(50, height - 50, f"AI Security Report - Alert {alert_id}")
        
        # Report content
        y_position = height - 100
        p.setFont("Helvetica", 12)
        
        sections = [
            ("Risk Assessment", report_data.get('risk_assessment', 'N/A')),
            ("Threat Analysis", report_data.get('threat_analysis', 'N/A')),
            ("Impact Assessment", report_data.get('impact_assessment', 'N/A'))
        ]
        
        for title, content in sections:
            p.setFont("Helvetica-Bold", 14)
            p.drawString(50, y_position, title)
            y_position -= 20
            
            p.setFont("Helvetica", 10)
            # Wrap text
            lines = self._wrap_text(content, 80)
            for line in lines:
                p.drawString(50, y_position, line)
                y_position -= 15
            
            y_position -= 10
        
        # Recommended Actions
        if 'recommended_actions' in report_data:
            p.setFont("Helvetica-Bold", 14)
            p.drawString(50, y_position, "Recommended Actions")
            y_position -= 20
            
            p.setFont("Helvetica", 10)
            for i, action in enumerate(report_data['recommended_actions'], 1):
                p.drawString(50, y_position, f"{i}. {action}")
                y_position -= 15
        
        # Confidence Score
        if 'confidence_score' in report_data:
            y_position -= 20
            p.setFont("Helvetica-Bold", 12)
            p.drawString(50, y_position, f"AI Confidence: {report_data['confidence_score']}%")
        
        p.save()
        buffer.seek(0)
        return buffer

    def _wrap_text(self, text: str, width: int) -> list:
        """Simple text wrapping"""
        words = text.split()
        lines = []
        current_line = []
        current_length = 0
        
        for word in words:
            if current_length + len(word) + 1 <= width:
                current_line.append(word)
                current_length += len(word) + 1
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                current_line = [word]
                current_length = len(word)
        
        if current_line:
            lines.append(' '.join(current_line))
        
        return lines

# Global storage service instance
storage_service = StorageService()