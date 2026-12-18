import xml.etree.ElementTree as ET

from app.config import Settings
from app.services.gmp_service import GmpService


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


def main() -> None:
    settings = Settings.from_env()
    service = GmpService(settings)

    report_id = "9c589ffc-147e-40b0-9907-bc388739a878"
    report_xml = service.get_report(report_id)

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
            qod_node = result.find("qod")

            finding = {
                "result_id": result.get("id"),
                "report_id": report_data["report_id"],
                "host": host_node.text.strip() if host_node is not None and host_node.text else None,
                "ip": host_node.text.strip() if host_node is not None and host_node.text else None,
                "port": text_or_none(result, "port"),
                "severity": parse_float(text_or_none(result, "severity")),
                "qod": parse_float(text_or_none(result, "qod/value")),
                "nvt_oid": nvt_node.get("oid") if nvt_node is not None else None,
                "title": text_or_none(result, "name"),
                "summary": text_or_none(result, "description"),
                "solution": text_or_none(result, "nvt/solution"),
                "threat": text_or_none(result, "threat"),
                "family": text_or_none(result, "nvt/family"),
            }
            findings.append(finding)

    print("Parsed report:")
    for key, value in report_data.items():
        print(f"{key}: {value}")

    print(f"\nParsed {len(findings)} findings.")
    for finding in findings:
        print("-" * 60)
        for key, value in finding.items():
            print(f"{key}: {value}")


if __name__ == "__main__":
    main()
