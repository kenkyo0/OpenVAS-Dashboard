from fastapi import APIRouter, Request, Depends, Query
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.db import get_db
from app.models import Finding, Report

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


@router.get("/findings", response_class=HTMLResponse)
def findings(
    request: Request,
    severity: str = Query(default=""),
    host_query: str = Query(default=""),
    report_query: str = Query(default=""),
    include_logs: bool = Query(default=False),
    db: Session = Depends(get_db),
):
    query = (
        db.query(Finding, Report)
        .join(Report, Finding.report_id == Report.report_id)
    )

    severity_lower = severity.lower().strip() if severity else ""
    show_logs = include_logs or severity_lower == "log"

    if not show_logs:
        query = query.filter(
            or_(Finding.threat.is_(None), Finding.threat != "Log")
        )

    if severity_lower == "critical":
        query = query.filter(Finding.severity >= 9.0)
    elif severity_lower == "high":
        query = query.filter(Finding.severity >= 7.0, Finding.severity < 9.0)
    elif severity_lower == "medium":
        query = query.filter(Finding.severity >= 4.0, Finding.severity < 7.0)
    elif severity_lower == "low":
        query = query.filter(Finding.severity > 0.0, Finding.severity < 4.0)
    elif severity_lower == "log":
        query = query.filter(Finding.threat == "Log")

    if host_query:
        like_value = f"%{host_query.strip()}%"
        query = query.filter(
            or_(
                Finding.host.ilike(like_value),
                Finding.ip.ilike(like_value),
            )
        )

    if report_query:
        like_value = f"%{report_query.strip()}%"
        query = query.filter(
            or_(
                Report.report_id.ilike(like_value),
                Report.task_name.ilike(like_value),
                Report.task_id.ilike(like_value),
            )
        )

    findings = query.order_by(
        Finding.severity.desc(),
        Finding.created_at.desc()
    ).all()

    return templates.TemplateResponse(
        request,
        "findings.html",
        {
            "request": request,
            "findings": findings,
            "selected_severity": severity_lower,
            "host_query": host_query,
            "report_query": report_query,
            "include_logs": show_logs if severity_lower == "log" else include_logs,
        },
    )
