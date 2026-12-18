from app.config import Settings
from app.services.gmp_service import GmpService


def main() -> None:
    settings = Settings.from_env()
    service = GmpService(settings)

    tasks = service.get_tasks()

    print("GMP task query successful.")
    print("Tasks response:")
    print(tasks)


if __name__ == "__main__":
    main()
