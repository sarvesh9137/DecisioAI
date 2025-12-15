from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..core.database import get_db
from ..models.models import Sale, Business
from pydantic import BaseModel
from datetime import datetime

router = APIRouter()

class SaleCreate(BaseModel):
    business_id: int
    product_name: str
    quantity: int
    unit_price: float
    channel: str = "Manual"
    date: datetime = None

from ..core.auth import get_current_user
from ..core.tenant import get_business_or_404
from ..services.metrics import create_snapshot_and_alert

@router.post("/sales/")
def create_sale(
    sale: SaleCreate, 
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user)
):
    # Verify business ownership using Clerk ID
    business = get_business_or_404(db, sale.business_id, user_id)

    try:
        db_sale = Sale(
            business_id=business.id, # Use verified business ID
            product_name=sale.product_name,
            quantity=sale.quantity,
            unit_price=sale.unit_price,
            total_amount=sale.quantity * sale.unit_price,
            channel=sale.channel,
            date=sale.date or datetime.utcnow()
        )
        db.add(db_sale)
        db.commit()
        db.refresh(db_sale)
        
        # Trigger Snapshot & Alerts
        create_snapshot_and_alert(business.id, db)
        
        return db_sale
    except Exception as e:
        print(f"Error creating sale: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/sales/{business_id}")
def get_sales(
    business_id: int, 
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user)
):
    business = get_business_or_404(db, business_id, user_id)
    return db.query(Sale).filter(Sale.business_id == business.id).all()
