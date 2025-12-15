from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Boolean, JSON, Enum as SqlEnum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from ..core.database import Base

class UserRole(str, enum.Enum):
    ADMIN = "admin"
    OWNER = "owner"

class ExpenseType(str, enum.Enum):
    FIXED = "fixed"
    VARIABLE = "variable"

class RiskLevel(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    auth_id = Column(String, unique=True, index=True, nullable=True) # Clerk User ID
    name = Column(String, index=True)
    email = Column(String, unique=True, index=True)
    role = Column(SqlEnum(UserRole), default=UserRole.OWNER)
    created_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    last_login = Column(DateTime, nullable=True)

    businesses = relationship("Business", back_populates="owner")

class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    business_id = Column(Integer, ForeignKey("businesses.id"))
    alert_type = Column(String) # LOW_CASH_RUNWAY, NEGATIVE_PROFIT, EXPENSE_SPIKE
    severity = Column(String) # LOW, MEDIUM, HIGH
    message = Column(String)
    triggered_at = Column(DateTime, default=datetime.utcnow)
    acknowledged = Column(Boolean, default=False)

    business = relationship("Business", back_populates="alerts")

class Business(Base):
    __tablename__ = "businesses"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    business_name = Column(String, index=True)
    industry = Column(String)
    turnover = Column(Float, default=0.0) # Monthly turnover approximation
    currency = Column(String, default="USD")
    created_at = Column(DateTime, default=datetime.utcnow)

    owner = relationship("User", back_populates="businesses")
    sales = relationship("Sale", back_populates="business")
    expenses = relationship("Expense", back_populates="business")
    metrics = relationship("MetricsSnapshot", back_populates="business")
    simulations = relationship("DecisionSimulation", back_populates="business")
    advice_logs = relationship("AIAdvice", back_populates="business")
    alerts = relationship("Alert", back_populates="business")

class Sale(Base):
    __tablename__ = "sales"

    id = Column(Integer, primary_key=True, index=True)
    business_id = Column(Integer, ForeignKey("businesses.id"))
    product_name = Column(String)
    quantity = Column(Integer, default=1)
    unit_price = Column(Float)
    total_amount = Column(Float)
    date = Column(DateTime, default=datetime.utcnow)
    channel = Column(String, nullable=True) # e.g., 'POS', 'Manual'

    business = relationship("Business", back_populates="sales")

class Expense(Base):
    __tablename__ = "expenses"

    id = Column(Integer, primary_key=True, index=True)
    business_id = Column(Integer, ForeignKey("businesses.id"))
    category = Column(String)
    amount = Column(Float)
    expense_type = Column(SqlEnum(ExpenseType), default=ExpenseType.VARIABLE)
    date = Column(DateTime, default=datetime.utcnow)

    business = relationship("Business", back_populates="expenses")

class MetricsSnapshot(Base):
    __tablename__ = "metrics_snapshot"

    id = Column(Integer, primary_key=True, index=True)
    business_id = Column(Integer, ForeignKey("businesses.id"))
    date = Column(DateTime, default=datetime.utcnow)
    revenue = Column(Float, default=0.0)
    expenses = Column(Float, default=0.0)
    profit = Column(Float, default=0.0)
    cash_runway_days = Column(Float, default=0.0)

    business = relationship("Business", back_populates="metrics")

class DecisionSimulation(Base):
    __tablename__ = "decision_simulations"

    id = Column(Integer, primary_key=True, index=True)
    business_id = Column(Integer, ForeignKey("businesses.id"))
    decision_type = Column(String) # e.g. 'price_change', 'hiring'
    input_data = Column(JSON) # The parameters of the simulation
    metrics_before = Column(JSON)
    metrics_after = Column(JSON) # Predicted metrics
    recommendation = Column(String)
    risk_level = Column(SqlEnum(RiskLevel), default=RiskLevel.MEDIUM)
    created_at = Column(DateTime, default=datetime.utcnow)

    business = relationship("Business", back_populates="simulations")

class AIAdvice(Base):
    __tablename__ = "ai_advice"

    id = Column(Integer, primary_key=True, index=True)
    business_id = Column(Integer, ForeignKey("businesses.id"))
    context = Column(String) # What triggered the advice
    ai_response = Column(String)
    confidence_score = Column(Float)
    model_used = Column(String, default="gemini-1.5-flash")
    approved_by_human = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    business = relationship("Business", back_populates="advice_logs")
