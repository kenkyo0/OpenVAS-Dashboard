import xml.etree.ElementTree as ET

from app.config import Settings
from app.services.gmp_service import GmpService


def text_or_none(element, path: str):
    node = element.find(path)
    if node is None or node.text is None:
        return None
    return node.text.strip()


def main() -> None:
    settings = Settings.from_env()
    service = GmpService(settings)

    tasks_xml = service.get_tasks()
    root = ET.fromstring(tasks_xml)

    tasks = []

    for task in root.findall("task"):
        task_data = {
            "task_id": task.get("id"),
            "name": text_or_none(task, "name"),
            "owner": text_or_none(task, "owner/name"),
            "status": text_or_none(task, "status"),
            "target_id": task.find("target").get("id") if task.find("target") is not None else None,
            "target_name": text_or_none(task, "target/name"),
            "config_id": task.find("config").get("id") if task.find("config") is not None else None,
            "config_name": text_or_none(task, "config/name"),
            "scanner_id": task.find("scanner").get("id") if task.find("scanner") is not None else None,
            "scanner_name": text_or_none(task, "scanner/name"),
            "created_at": text_or_none(task, "creation_time"),
            "modified_at": text_or_none(task, "modification_time"),
            "report_id": task.find("last_report/report").get("id")
                if task.find("last_report/report") is not None else None,
            "report_timestamp": text_or_none(task, "last_report/report/timestamp"),
            "scan_start": text_or_none(task, "last_report/report/scan_start"),
            "scan_end": text_or_none(task, "last_report/report/scan_end"),
            "severity": text_or_none(task, "last_report/report/severity"),
            "results_critical": text_or_none(task, "last_report/report/result_count/critical"),
            "results_high": text_or_none(task, "last_report/report/result_count/high"),
            "results_medium": text_or_none(task, "last_report/report/result_count/medium"),
            "results_low": text_or_none(task, "last_report/report/result_count/low"),
            "results_log": text_or_none(task, "last_report/report/result_count/log"),
        }
        tasks.append(task_data)

    print(f"Parsed {len(tasks)} tasks.")
    for item in tasks:
        print("-" * 60)
        for key, value in item.items():
            print(f"{key}: {value}")

if __name__ == "__main__":
    main()
