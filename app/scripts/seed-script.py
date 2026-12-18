from datetime import datetime
from sqlalchemy.orm import Session

from app.models import Base, Report, Finding
from app.db import SessionLocal, engine


def seed_data():
    Base.metadata.create_all(bind=engine)

    db: Session = SessionLocal()
    try:
        demo_report_id = "demo-report-002"

        existing_report = (
            db.query(Report)
            .filter(Report.report_id == demo_report_id)
            .first()
        )

        if existing_report:
            print("Seed Data already exists, Seed skipped")
            return

        # reports erzeugen
        report = Report(report_id=demo_report_id,
                        task_id="demo_task_id",
                        task_name="demo_task_name",
                        generated_at=datetime.utcnow(),
                        status="Done"
                        )

        db.add(report)

        findings = [
            Finding(
                report_id = demo_report_id,
                host = "bookworm_debian",
                ip = "192.168.1.4",
                port = "8080/tcp",
                severity = 3.3,
                qod = 95.0,
                nvt_oid = "1.3.6.1.4.1.demo.1001",
                title = "Outdated TLS Configuartion",
                summary = "The TLS Configuartion has to be updated soon",
                solution = "Enter the server host system and update the TLS bot or service",
                cves = "CVE-2023-12345",
                threat = "Low",
                created_at=datetime.utcnow(),
            ),
            Finding(
                report_id = demo_report_id,
                host = "Window_11",
                ip = "192.168.1.3",
                port = "22/tcp",
                severity = 7.3,
                qod = 85.0,
                nvt_oid = "1.2.6.3.9.1.demo.1001",
                title = "Weak SSH Cipher",
                summary = "ssh Cipher got detected as too weak",
                solution = "Please replace the ssh cipher with a stronger one",
                cves = "CVE-2029-19345",
                threat = "High",
                created_at=datetime.utcnow(),
            ),
            Finding(
                report_id = demo_report_id,
                host = "Window_11",
                ip = "192.168.1.3",
                port = "22/tcp",
                severity = 7.3,
                qod = 85.0,
                nvt_oid = "1.2.6.3.9.1.demo.1001",
                title = "Weak SSH Cipher",
                summary = "ssh Cipher got detected as too weak",
                solution = "Please replace the ssh cipher with a stronger one",
                cves = "CVE-2029-19345",
                threat = "High",
                created_at=datetime.utcnow(),
            ),
            Finding(
                report_id = demo_report_id,
                host = "Window_11",
                ip = "192.168.1.3",
                port = "22/tcp",
                severity = 7.3,
                qod = 85.0,
                nvt_oid = "1.2.6.3.9.1.demo.1001",
                title = "Weak SSH Cipher",
                summary = "ssh Cipher got detected as too weak",
                solution = "Please replace the ssh cipher with a stronger one",
                cves = "CVE-2029-19345",
                threat = "High",
                created_at=datetime.utcnow(),
            ),
            Finding(
                report_id = demo_report_id,
                host = "bookworm_debian",
                ip = "192.168.1.2",
                port = "25/tcp",
                severity = 5.3,
                qod = 90.0,
                nvt_oid = "2.3.6.1.4.1.demo.1001",
                title = "Mail Server is outdated",
                summary = "Mail Server is outdated with known Vulnerabilities",
                solution = "Update the Mail-Server",
                cves = "CVE-2022-19345",
                threat = "Medium",
                created_at=datetime.utcnow(),
            ),
            Finding(
                report_id = demo_report_id,
                host = "ubuntu_lts_server",
                ip = "192.168.1.5",
                port = "993/tcp",
                severity = 9.3,
                qod = 80.0,
                nvt_oid = "2.2.6.3.9.1.demo.1001",
                title = "open ftp admin web interface",
                summary = "Theres still the basic ftp password in on this ftp server web ui",
                solution = "Please replace the ftp cipher with a stronger one",
                cves = "CVE-2009-19345",
                threat = "Critical",
                created_at=datetime.utcnow(),
            ),
            Finding(
                report_id = demo_report_id,
                host = "ubuntu_lts_server",
                ip = "192.168.1.5",
                port = "993/tcp",
                severity = 9.3,
                qod = 80.0,
                nvt_oid = "2.2.6.3.9.1.demo.1001",
                title = "open ftp admin web interface",
                summary = "Theres still the basic ftp password in on this ftp server web ui",
                solution = "Please replace the ftp cipher with a stronger one",
                cves = "CVE-2009-19345",
                threat = "Critical",
                created_at=datetime.utcnow(),
            )
        ]
        db.add_all(findings)
        db.commit()

    finally:
        db.close()

if __name__ == "__main__":
    seed_data()
