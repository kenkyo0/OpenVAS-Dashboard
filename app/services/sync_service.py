import logging

from app.models import Report, Finding
from app.services.gmp_service import GmpService
from datetime import datetime


#logger = logging.getLogger(__name__)
#
#            findings_data = parsed["findings"]
#            logger.info(
#                "GMP sync: task=%s report=%s status=%s parsed_findings=%d",
#                task.get("name"),
#                report_id,
#                report_data.get("status"),
#                len(findings_data),
#            )
#
#            for item in findings_data:
#                logger.info(
#                    "GMP finding: host=%s severity=%s threat=%s qod=%s title=%s",
#                    item.get("ip"),
#                    item.get("severity"),
#                    item.get("threat"),
#                    item.get("qod"),
#                    item.get("title"),
#                )

def parse_gmp_datetime(value:str | None):
    if not value:
        return None
    return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")

class SyncService:
    def __init__(self, gmp_service: GmpService) -> None:
        self.gmp_service = gmp_service

    def sync_latest_reports(self, db) -> dict:
        tasks = self.gmp_service.get_tasks_parsed()

        synced_reports = 0
        synced_findings = 0

        for task in tasks:
            report_id = task.get("report_id")
            if not report_id:
                continue

            parsed = self.gmp_service.get_report_parsed(report_id)
            report_data = parsed["report"]
            findings_data = parsed["findings"]

            report = (
                db.query(Report)
                .filter(Report.report_id == report_data["report_id"])
                .first()
            )

            if report is None:
                report = Report(
                    report_id=report_data["report_id"],
                    task_id=report_data["task_id"],
                    task_name=report_data["task_name"],
                    generated_at=parse_gmp_datetime(report_data["generated_at"]),
                    status=report_data["status"],
                )
                db.add(report)
            else:
                report.task_id = report_data["task_id"]
                report.task_name = report_data["task_name"]
                report.generated_at = parse_gmp_datetime(report_data["generated_at"])
                report.status = report_data["status"]

            db.query(Finding).filter(Finding.report_id == report_data["report_id"]).delete()

            for item in findings_data:
                finding = Finding(
                    report_id=item["report_id"],
                    host=item["host"],
                    ip=item["ip"],
                    port=item["port"],
                    severity=item["severity"],
                    qod=item["qod"],
                    nvt_oid=item["nvt_oid"],
                    title=item["title"],
                    summary=item["summary"],
                    solution=item["solution"],
                    threat=item["threat"],
                )
                db.add(finding)

            synced_reports += 1
            synced_findings += len(findings_data)

        db.commit()

        return {
            "synced_reports": synced_reports,
            "synced_findings": synced_findings,
        }
