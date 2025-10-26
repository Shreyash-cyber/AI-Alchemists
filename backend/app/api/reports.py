from fastapi import APIRouter, Depends, HTTPException
from typing import List, Dict, Any, Optional
from pydantic import BaseModel
from models.report import Report, ReportSummary
from core.auth import get_current_user
from datetime import datetime, timedelta
import random
import asyncio

router = APIRouter()

# In-memory storage for demo reports
generated_reports = []


class ReportRequest(BaseModel):
    client_id: int
    time_range: str = "7d"  # 7d, 30d, 90d
    report_type: str = "security_summary"  # security_summary, compliance, incident
    include_recommendations: bool = True


@router.post("/generate", response_model=Report)
async def generate_report(
    request: ReportRequest,
    current_user: dict = Depends(get_current_user)
):
    """Generate a comprehensive security report"""
    
    report_id = f"RPT-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
    start_time = datetime.utcnow()
    
    # Simulate report generation time
    await asyncio.sleep(3)
    
    # Parse time range
    days = int(request.time_range.replace("d", ""))
    period_start = datetime.utcnow() - timedelta(days=days)
    
    # Generate report data
    total_alerts = random.randint(50, 200)
    critical_alerts = random.randint(5, 25)
    resolved_alerts = random.randint(30, 150)
    false_positives = random.randint(5, 30)
    
    # Generate summary
    summary = f"""
    SECURITY REPORT SUMMARY
    Period: {period_start.strftime('%Y-%m-%d')} to {datetime.utcnow().strftime('%Y-%m-%d')}
    
    ALERT OVERVIEW:
    • Total Alerts: {total_alerts}
    • Critical Alerts: {critical_alerts}
    • Resolved Alerts: {resolved_alerts}
    • False Positives: {false_positives}
    • Resolution Rate: {round((resolved_alerts/total_alerts)*100, 1)}%
    
    TOP THREATS DETECTED:
    • Suspicious Login Attempts: {random.randint(10, 50)}
    • Data Exfiltration Attempts: {random.randint(2, 15)}
    • Malware Detection: {random.randint(1, 10)}
    • Privilege Escalation: {random.randint(3, 20)}
    
    RISK ASSESSMENT:
    Overall Risk Level: {"High" if critical_alerts > 15 else "Medium" if critical_alerts > 8 else "Low"}
    Confidence Score: {round(random.uniform(0.7, 0.95), 2)}
    """
    
    # Generate recommendations
    recommendations = []
    if request.include_recommendations:
        recommendations = [
            "Implement multi-factor authentication for all admin accounts",
            "Update security policies and conduct staff training",
            "Increase monitoring frequency for high-risk users",
            "Review and update firewall rules",
            "Conduct penetration testing within next quarter",
            "Implement zero-trust network architecture",
            "Enhance endpoint detection and response capabilities"
        ]
    
    # Generate key findings
    key_findings = [
        f"Detected {critical_alerts} critical security incidents requiring immediate attention",
        f"Resolution rate of {round((resolved_alerts/total_alerts)*100, 1)}% indicates effective incident response",
        f"False positive rate of {round((false_positives/total_alerts)*100, 1)}% suggests well-tuned detection rules",
        "User behavior analytics identified 3 high-risk accounts",
        "Network traffic analysis revealed 2 potential data exfiltration attempts"
    ]
    
    # Create report object
    report = Report(
        id=report_id,
        client_id=request.client_id,
        report_type=request.report_type,
        title=f"Security Report - {request.time_range.upper()} Analysis",
        summary=summary.strip(),
        key_findings=key_findings,
        recommendations=recommendations,
        time_range=request.time_range,
        period_start=period_start,
        period_end=datetime.utcnow(),
        generated_at=datetime.utcnow(),
        generated_by=current_user.get("username", "system"),
        status="completed",
        file_url=f"/reports/download/{report_id}.pdf",
        metadata={
            "total_alerts": total_alerts,
            "critical_alerts": critical_alerts,
            "resolved_alerts": resolved_alerts,
            "false_positives": false_positives,
            "resolution_rate": round((resolved_alerts/total_alerts)*100, 1),
            "risk_level": "High" if critical_alerts > 15 else "Medium" if critical_alerts > 8 else "Low"
        }
    )
    
    # Store report
    generated_reports.append(report.dict())
    
    return report


@router.get("/{report_id}", response_model=Report)
async def get_report(report_id: str, current_user: dict = Depends(get_current_user)):
    """Get specific report details"""
    
    report_data = next((r for r in generated_reports if r["id"] == report_id), None)
    if not report_data:
        raise HTTPException(status_code=404, detail="Report not found")
    
    return Report(**report_data)


@router.get("/", response_model=List[ReportSummary])
async def get_reports(
    client_id: Optional[int] = None,
    limit: int = 20,
    current_user: dict = Depends(get_current_user)
):
    """Get list of generated reports"""
    
    filtered_reports = generated_reports.copy()
    
    # Filter by client if specified
    if client_id:
        filtered_reports = [r for r in filtered_reports if r["client_id"] == client_id]
    
    # Limit results
    filtered_reports = filtered_reports[-limit:]
    
    # Convert to summary format
    summaries = []
    for report_data in filtered_reports:
        summary = ReportSummary(
            id=report_data["id"],
            title=report_data["title"],
            report_type=report_data["report_type"],
            client_id=report_data["client_id"],
            generated_at=report_data["generated_at"],
            generated_by=report_data["generated_by"],
            status=report_data["status"],
            file_url=report_data["file_url"],
            key_metrics=report_data["metadata"]
        )
        summaries.append(summary)
    
    return summaries


@router.get("/download/{report_id}")
async def download_report(report_id: str, current_user: dict = Depends(get_current_user)):
    """Download report as PDF (simulated)"""
    
    report_data = next((r for r in generated_reports if r["id"] == report_id), None)
    if not report_data:
        raise HTTPException(status_code=404, detail="Report not found")
    
    # In a real implementation, this would generate and return a PDF file
    # For demo purposes, return report data as JSON
    return {
        "message": "PDF download would start here",
        "report_id": report_id,
        "filename": f"{report_id}.pdf",
        "content_type": "application/pdf",
        "size": "2.3 MB",
        "download_url": f"/reports/files/{report_id}.pdf"
    }


@router.delete("/{report_id}")
async def delete_report(report_id: str, current_user: dict = Depends(get_current_user)):
    """Delete a report"""
    
    global generated_reports
    report_exists = any(r["id"] == report_id for r in generated_reports)
    
    if not report_exists:
        raise HTTPException(status_code=404, detail="Report not found")
    
    # Remove report from storage
    generated_reports = [r for r in generated_reports if r["id"] != report_id]
    
    return {"message": f"Report {report_id} deleted successfully"}


@router.get("/stats/summary")
async def get_report_stats(current_user: dict = Depends(get_current_user)):
    """Get report generation statistics"""
    
    if not generated_reports:
        return {
            "total_reports": 0,
            "reports_this_month": 0,
            "average_generation_time": 0,
            "most_common_type": None,
            "client_distribution": {}
        }
    
    # Calculate stats
    now = datetime.utcnow()
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    
    reports_this_month = len([
        r for r in generated_reports 
        if datetime.fromisoformat(r["generated_at"].replace("Z", "+00:00")) >= month_start
    ])
    
    # Report type distribution
    type_counts = {}
    for report in generated_reports:
        report_type = report["report_type"]
        type_counts[report_type] = type_counts.get(report_type, 0) + 1
    
    most_common_type = max(type_counts.items(), key=lambda x: x[1])[0] if type_counts else None
    
    # Client distribution
    client_counts = {}
    for report in generated_reports:
        client_id = report["client_id"]
        client_counts[f"Client {client_id}"] = client_counts.get(f"Client {client_id}", 0) + 1
    
    return {
        "total_reports": len(generated_reports),
        "reports_this_month": reports_this_month,
        "average_generation_time": "3.2 seconds",  # Simulated
        "most_common_type": most_common_type,
        "type_distribution": type_counts,
        "client_distribution": client_counts,
        "last_generated": generated_reports[-1]["generated_at"] if generated_reports else None
    }