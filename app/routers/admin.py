import logging
from threading import Lock

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.config import Settings
from app.db import get_db
from app.services.gmp_service import GmpService
from app.services.sync_service import SyncService


router = APIRouter(prefix="/admin", tags=["admin"])

logger = logging.getLogger(__name__)
sync_lock = Lock()


def require_same_origin(request: Request) -> None:
    """Allow only requests initiated by our own dashboard UI."""
    expected_origin = str(request.base_url).rstrip("/")
    actual_origin = request.headers.get("origin")

    if actual_origin != expected_origin:
        raise HTTPException(
            status_code=403,
            detail="Sync must be triggered from the dashboard.",
        )

    if request.headers.get("x-dashboard-sync") != "1":
        raise HTTPException(
            status_code=403,
            detail="Missing dashboard sync header.",
        )


@router.post("/sync", dependencies=[Depends(require_same_origin)])
def sync_gmp_data(db: Session = Depends(get_db)) -> dict:
    if not sync_lock.acquire(blocking=False):
        raise HTTPException(
            status_code=409,
            detail="A sync is already running. Please wait.",
        )

    try:
        settings = Settings.from_env()
        gmp_service = GmpService(settings)
        sync_service = SyncService(gmp_service)

        result = sync_service.sync_latest_reports(db)

        return {
            "status": "ok",
            "message": "GMP sync completed.",
            "result": result,
        }

    except Exception:
        db.rollback()

        # Do not send credentials or exception details to the browser.
        logger.error("GMP sync failed; transaction rolled back.")

        raise HTTPException(
            status_code=500,
            detail=(
                "GMP sync failed. Check the GMP connection "
                "and server-side configuration."
            ),
        ) from None

    finally:
        sync_lock.release()
