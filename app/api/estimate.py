from fastapi import APIRouter, Depends, HTTPException

from app.core.security import require_token
from app.services.estimate_service import Estimate, EstimateRequest, calculate

router = APIRouter(prefix="/api/v1", dependencies=[Depends(require_token)])


@router.post("/service-estimate", tags=["Estimates"])
def calculate_service_estimate(query: EstimateRequest) -> Estimate:
    """Send the model alone (e.g. Creta), fuel, package and optional extras."""
    result = calculate(query)
    if result is None:
        raise HTTPException(422, "Advisor review required for this model or fuel.")
    return result
