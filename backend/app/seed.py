from sqlalchemy.orm import Session
import os
from dotenv import load_dotenv
from pathlib import Path

# Load env to ensure we seed Postgres if configured
env_path = Path(__file__).resolve().parent.parent / '.env'
load_dotenv(dotenv_path=env_path)

from .core.database import SessionLocal, engine, Base
from .models.models import User, Business, UserRole, Sale, Expense, ExpenseType

def seed_data():
    db = SessionLocal()
    try:
        # Check if business exists
        if db.query(Business).filter(Business.id == 1).first():
            print("Data already seeded.")
            return

        print("Seeding initial data...")
        
        # Create User
        user = User(name="Admin User", email="admin@decisio.ai", role=UserRole.ADMIN)
        db.add(user)
        db.commit()
        db.refresh(user)

        # Create Business
        business = Business(
            user_id=user.id,
            business_name="ABC Traders",
            industry="Retail",
            turnover=120000.0,
            currency="INR"
        )
        db.add(business)
        db.commit()
        db.refresh(business)

        # Create Simple Data (Sales/Expenses) so dashboard isn't empty
        sale = Sale(business_id=business.id, product_name="Initial Stock", quantity=100, unit_price=10, total_amount=1000)
        expense = Expense(business_id=business.id, category="Setup", amount=500, expense_type=ExpenseType.FIXED)
        
        db.add(sale)
        db.add(expense)
        db.commit()

        print("Seeding complete! Business ID 1 created.")
        
    except Exception as e:
        print(f"Seeding failed: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    # Ensure tables exist
    Base.metadata.create_all(bind=engine)
    seed_data()
