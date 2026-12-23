from sqlite3 import OperationalError

from fastapi import APIRouter, Depends, HTTPException, Request

from app.core.security import require_token
from app.services.inventory_service import PartsQuery, PartsResult, check_stock

router = APIRouter(prefix="/api/v1", dependencies=[Depends(require_token)])


@router.post("/parts-availability", tags=["Inventory"])
def check_parts_availability(query: PartsQuery, request: Request) -> PartsResult:
    """Check demo stock by model alone (e.g. Creta) and part. Brake pads count as sets."""
    try:
        result = check_stock(request.app.state.settings.db_path, query)
    except OperationalError as exc:
        raise HTTPException(503, "Inventory temporarily unavailable") from exc
    if result is None:
        raise HTTPException(404, "No inventory record. Ask an advisor to check.")
    return result
