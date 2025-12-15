from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..core.database import get_db
from ..services.ai_advisor import get_financial_advice
from pydantic import BaseModel

router = APIRouter()

class AdviceRequest(BaseModel):
    business_id: int
    context: dict # Flexible structure: metrics + simulation results

from ..core.auth import get_current_user
from ..core.tenant import get_business_or_404

@router.post("/advisor/simulate")
def get_advice(
    req: AdviceRequest, 
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user)
):
    business = get_business_or_404(db, req.business_id, user_id)
    result = get_financial_advice(business.id, req.context, db)
    return result
