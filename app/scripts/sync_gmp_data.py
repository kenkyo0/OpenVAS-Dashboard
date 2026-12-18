from app.config import Settings
from app.db import SessionLocal
from app.services.gmp_service import GmpService
from app.services.sync_service import SyncService


def main() -> None:
    settings = Settings.from_env()
    gmp_service = GmpService(settings)
    sync_service = SyncService(gmp_service)

    db = SessionLocal()
    try:
        result = sync_service.sync_latest_reports(db)
        print("Sync finished.")
        print(result)
    finally:
        db.close()


if __name__ == "__main__":
    main()
