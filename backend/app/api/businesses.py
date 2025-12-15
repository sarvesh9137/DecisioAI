from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..core.database import get_db
from ..models.models import Business, User, UserRole
from pydantic import BaseModel
from ..core.auth import get_current_user

router = APIRouter()

class BusinessCreate(BaseModel):
    business_name: str
    industry: str
    turnover: float = 0.0
    currency: str = "USD"
    # user_id removed from input, inferred from token

@router.post("/businesses/")
def create_business(
    business: BusinessCreate, 
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user)
):
    # Sync User: Find by auth_id (Clerk ID)
    user = db.query(User).filter(User.auth_id == user_id).first()
    
    if not user:
        # First time login/creation
        # We don't have email/name easily from just 'sub' without extra API call or token parsing.
        # For MVP, use placeholders or if token had email (it doesn't by default in sub).
        user = User(
            auth_id=user_id,
            name="New User", 
            email=f"{user_id}@placeholder.com", # Update this later via webhook or profile API
            role=UserRole.OWNER
        )
        db.add(user)
        db.commit()
        db.refresh(user)

    db_business = Business(
        user_id=user.id, # Link to internal Integer ID
        business_name=business.business_name,
        industry=business.industry,
        turnover=business.turnover,
        currency=business.currency
    )
    db.add(db_business)
    db.commit()
    db.refresh(db_business)
    return db_business

@router.get("/businesses")
def get_businesses(
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user)
):
    try:
        print(f"GET /businesses called for user_id: {user_id}")
        # Find internal user ID first
        user = db.query(User).filter(User.auth_id == user_id).first()
        if not user:
            print("User not found in DB")
            return []
            
        businesses = db.query(Business).filter(Business.user_id == user.id).all()
        print(f"Found {len(businesses)} businesses")
        return businesses
    except Exception as e:
        print(f"ERROR in get_businesses: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))
