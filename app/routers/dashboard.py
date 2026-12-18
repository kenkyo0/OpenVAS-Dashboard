from fastapi import APIRouter, Request, Depends
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from sqlalchemy import func, or_

from app.db import get_db
from app.models import Finding, Report

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


@router.get("/", response_class=HTMLResponse)
def dashboard_page(request: Request, db: Session = Depends(get_db)):
    base_query = db.query(Finding).filter(
        or_(Finding.threat.is_(None), Finding.threat != "Log")
    )

    critical_count = base_query.filter(Finding.severity >= 9.0).count()
    high_count = base_query.filter(Finding.severity >= 7.0, Finding.severity < 9.0).count()
    medium_count = base_query.filter(Finding.severity >= 4.0, Finding.severity < 7.0).count()
    low_count = base_query.filter(Finding.severity > 0.0, Finding.severity < 4.0).count()

    total_findings = critical_count + high_count + medium_count + low_count
    total_reports = db.query(Report).count()

    severity_buckets = {
        "critical": critical_count,
        "high": high_count,
        "medium": medium_count,
        "low": low_count,
    }

    top_hosts = (
        db.query(Finding.ip, func.count(Finding.id).label("count"))
        .filter(Finding.ip.isnot(None))
        .filter(Finding.ip != "")
        .filter(or_(Finding.threat.is_(None), Finding.threat != "Log"))
        .group_by(Finding.ip)
        .order_by(func.count(Finding.id).desc())
        .limit(10)
        .all()
    )

    recent_findings = (
        db.query(Finding, Report)
        .join(Report, Finding.report_id == Report.report_id)
        .filter(or_(Finding.threat.is_(None), Finding.threat != "Log"))
        .order_by(Finding.created_at.desc(), Finding.severity.desc())
        .limit(10)
        .all()
    )

    return templates.TemplateResponse(
        request,
        "dashboard.html",
        {
            "request": request,
            "total_findings": total_findings,
            "total_reports": total_reports,
            "critical_count": critical_count,
            "high_count": high_count,
            "medium_count": medium_count,
            "low_count": low_count,
            "severity_buckets": severity_buckets,
            "severity_data": severity_buckets,
            "top_hosts": top_hosts,
            "recent_findings": recent_findings,
        },
    )
