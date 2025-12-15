from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..core.database import get_db
from ..models.models import Expense, ExpenseType
from pydantic import BaseModel
from datetime import datetime

router = APIRouter()

class ExpenseCreate(BaseModel):
    business_id: int
    category: str
    amount: float
    expense_type: ExpenseType
    date: datetime = None

from ..core.auth import get_current_user
from ..core.tenant import get_business_or_404
from ..services.metrics import create_snapshot_and_alert

@router.post("/expenses/")
def create_expense(
    expense: ExpenseCreate, 
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user)
):
    business = get_business_or_404(db, expense.business_id, user_id)

    db_expense = Expense(
        business_id=business.id,
        category=expense.category,
        amount=expense.amount,
        expense_type=expense.expense_type,
        date=expense.date or datetime.utcnow()
    )
    
    try:
        db.add(db_expense)
        db.commit()
        db.refresh(db_expense)
        
        # Trigger Snapshot & Alerts
        create_snapshot_and_alert(business.id, db)
        
        return db_expense
    except Exception as e:
        print(f"Error recording expense: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error recording expense: {str(e)}")

@router.get("/expenses/{business_id}")
def get_expenses(
    business_id: int, 
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user)
):
    business = get_business_or_404(db, business_id, user_id)
    return db.query(Expense).filter(Expense.business_id == business.id).all()
