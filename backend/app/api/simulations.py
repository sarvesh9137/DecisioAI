from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..core.database import get_db
from ..services.simulation import run_simulation
from pydantic import BaseModel

router = APIRouter()

class SimulationRequest(BaseModel):
    business_id: int
    simulation_type: str # PRICE_CHANGE, EXPENSE_REDUCTION, HIRING
    params: dict

from ..core.auth import get_current_user
from ..core.tenant import get_business_or_404

@router.post("/simulations/")
def create_simulation(
    sim: SimulationRequest, 
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user)
):
    business = get_business_or_404(db, sim.business_id, user_id)
    result = run_simulation(business.id, sim.simulation_type, sim.params, db)
    return result
