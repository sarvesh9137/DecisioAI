from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..core.database import get_db
from ..services.metrics import calculate_metrics
from ..models.models import Business

router = APIRouter()

from ..core.auth import get_current_user
from ..core.tenant import get_business_or_404

@router.get("/metrics/{business_id}")
def get_business_metrics(
    business_id: int, 
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user)
):
    business = get_business_or_404(db, business_id, user_id)
    metrics = calculate_metrics(business.id, db)
    return metrics

from ..services.metrics import create_snapshot_and_alert

@router.post("/metrics/{business_id}/snapshot")
def trigger_snapshot(
    business_id: int, 
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user)
):
    """
    Manually trigger a snapshot and alert evaluation.
    In production, this would be a background job.
    """
    business = get_business_or_404(db, business_id, user_id)
    snapshot = create_snapshot_and_alert(business.id, db)
    return {"status": "Snapshot created", "snapshot_id": snapshot.id}
