from __future__ import annotations

from contextlib import contextmanager
import xml.etree.ElementTree as ET

from gvm.connections import UnixSocketConnection
from gvm.protocols.gmp import Gmp

from app.config import Settings
from app.credentials import CredentialsService
from app.secret_provider import EnvSecretProvider


def text_or_none(element, path: str):
    node = element.find(path)
    if node is None or node.text is None:
        return None
    return node.text.strip()


def parse_float(value):
    if value is None or value == "":
        return None
    try:
        return float(value)
    except ValueError:
        return None


class GmpService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

        if not settings.gvmd_username_secret:
            raise ValueError("GVMD_USERNAME_SECRET_NAME is not set")

        if not settings.gvmd_password_secret:
            raise ValueError("GVMD_PASSWORD_SECRET_NAME is not set")

        secret_provider = EnvSecretProvider()
        self.credentials_service = CredentialsService(
            secret_provider=secret_provider,
            username_secret=settings.gvmd_username_secret,
            password_secret=settings.gvmd_password_secret,
        )

    @contextmanager
    def _authenticated_gmp(self):
        credentials = self.credentials_service.get_gvmd_credentials()
        connection = UnixSocketConnection(path=self.settings.gvmd_socket_path)

        with Gmp(connection=connection) as gmp:
            gmp.authenticate(credentials.username, credentials.password)
            yield gmp

    def get_version(self):
        with self._authenticated_gmp() as gmp:
            return gmp.get_version()

    def get_tasks(self):
        with self._authenticated_gmp() as gmp:
            return gmp.get_tasks(
                filter_string="first=1 rows=-1"
            )

    def get_report(self, report_id: str):
        with self._authenticated_gmp() as gmp:
            return gmp.get_report(
                report_id=report_id,
                details=True,
                ignore_pagination=True,
                filter_string=(
                    "first=1 rows=-1 "
                    "levels=hmlg "
                    "min_qod=0"
                ),
            )

    def get_tasks_parsed(self) -> list[dict]:
        tasks_xml = self.get_tasks()
        root = ET.fromstring(tasks_xml)

        tasks = []

        for task in root.findall("task"):
            target = task.find("target")
            config = task.find("config")
            scanner = task.find("scanner")
            report = task.find("last_report/report")

            task_data = {
                "task_id": task.get("id"),
                "name": text_or_none(task, "name"),
                "owner": text_or_none(task, "owner/name"),
                "status": text_or_none(task, "status"),
                "target_id": target.get("id") if target is not None else None,
                "target_name": text_or_none(task, "target/name"),
                "config_id": config.get("id") if config is not None else None,
                "config_name": text_or_none(task, "config/name"),
                "scanner_id": scanner.get("id") if scanner is not None else None,
                "scanner_name": text_or_none(task, "scanner/name"),
                "created_at": text_or_none(task, "creation_time"),
                "modified_at": text_or_none(task, "modification_time"),
                "report_id": report.get("id") if report is not None else None,
                "report_timestamp": text_or_none(task, "last_report/report/timestamp"),
                "scan_start": text_or_none(task, "last_report/report/scan_start"),
                "scan_end": text_or_none(task, "last_report/report/scan_end"),
                "severity": parse_float(text_or_none(task, "last_report/report/severity")),
                "results_critical": text_or_none(task, "last_report/report/result_count/critical"),
                "results_high": text_or_none(task, "last_report/report/result_count/high"),
                "results_medium": text_or_none(task, "last_report/report/result_count/medium"),
                "results_low": text_or_none(task, "last_report/report/result_count/low"),
                "results_log": text_or_none(task, "last_report/report/result_count/log"),
            }
            tasks.append(task_data)

        return tasks

    def get_report_parsed(self, report_id: str) -> dict:
        report_xml = self.get_report(report_id)
        root = ET.fromstring(report_xml)

        report_node = root.find("report")
        inner_report = report_node.find("report") if report_node is not None else None

        if report_node is None or inner_report is None:
            raise ValueError("Could not find report nodes in GMP response")

        report_data = {
            "report_id": report_node.get("id"),
            "task_id": report_node.find("task").get("id") if report_node.find("task") is not None else None,
            "task_name": text_or_none(report_node, "task/name"),
            "generated_at": text_or_none(report_node, "creation_time"),
            "status": text_or_none(inner_report, "scan_run_status"),
            "scan_start": text_or_none(inner_report, "scan_start"),
            "scan_end": text_or_none(inner_report, "scan_end"),
        }

        findings = []

        results_parent = inner_report.find("results")
        if results_parent is not None:
            for result in results_parent.findall("result"):
                host_node = result.find("host")
                nvt_node = result.find("nvt")

                host_value = host_node.text.strip() if host_node is not None and host_node.text else None

                finding = {
                    "result_id": result.get("id"),
                    "report_id": report_data["report_id"],
                    "host": host_value,
                    "ip": host_value,
                    "port": text_or_none(result, "port"),
                    "severity": parse_float(text_or_none(result, "severity")),
                    "qod": parse_float(text_or_none(result, "qod/value")),
                    "nvt_oid": nvt_node.get("oid") if nvt_node is not None else None,
                    "title": text_or_none(result, "name"),
                    "summary": text_or_none(result, "description"),
                    "solution": text_or_none(result, "nvt/solution"),
                    "threat": text_or_none(result, "threat"),
                }
                findings.append(finding)

        return {
            "report": report_data,
            "findings": findings,
        }
