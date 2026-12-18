from app.config import Settings
from app.services.gmp_service import GmpService


def main() -> None:
    settings = Settings.from_env()
    service = GmpService(settings)

    report_id = "9c589ffc-147e-40b0-9907-bc388739a878"
    report_xml = service.get_report(report_id)

    print("GMP report query successful.")
    print("Report response:")
    print(report_xml)


if __name__ == "__main__":
    main()
