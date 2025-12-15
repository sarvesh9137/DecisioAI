from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..core.database import get_db
from ..models.models import Alert
from ..core.auth import get_current_user
from ..core.tenant import get_business_or_404
from ..services.alerts import evaluate_alerts

router = APIRouter()

@router.get("/alerts/{business_id}")
def get_alerts(
    business_id: int, 
    db: Session = Depends(get_db), 
    user_id: str = Depends(get_current_user)
):
    business = get_business_or_404(db, business_id, user_id)
    
    # Optional: trigger evaluation on read for MVP real-time feel
    # evaluate_alerts(db, business.id) 
    
    return db.query(Alert).filter(
        Alert.business_id == business.id, 
        Alert.acknowledged == False
    ).order_by(Alert.triggered_at.desc()).all()

@router.post("/alerts/{alert_id}/acknowledge")
def acknowledge_alert(
    alert_id: int, 
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user)
):
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
        
    # Verify ownership
    get_business_or_404(db, alert.business_id, user_id)
    
    alert.acknowledged = True
    db.commit()
    return {"status": "success"}
