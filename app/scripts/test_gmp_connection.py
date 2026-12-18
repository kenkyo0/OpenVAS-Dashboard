from app.config import Settings
from app.services.gmp_service import GmpService


def main() -> None:
    settings = Settings.from_env()
    service = GmpService(settings)

    version = service.get_version()

    print("GMP authentication successful.")
    print("Version response:")
    print(version)


if __name__ == "__main__":
    main()
