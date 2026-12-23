from sqlite3 import OperationalError

from fastapi import APIRouter, Depends, HTTPException, Request

from app.core.security import require_token
from app.models.schemas import RepairQuery, RepairStatus
from app.services.repair_service import find_repair

router = APIRouter(prefix="/api/v1", dependencies=[Depends(require_token)])


@router.post("/repair-status", tags=["Repairs"])
def get_repair_status(query: RepairQuery, request: Request) -> RepairStatus:
    """Look up a fictional demo job card. No customer data is required."""
    try:
        result = find_repair(request.app.state.settings.db_path, query.job_card_id)
    except OperationalError as exc:
        raise HTTPException(503, "Repair lookup unavailable") from exc
    if result is None:
        raise HTTPException(404, "Job card not found")
    return result
