import pandas as pd
from sqlalchemy.orm import Session
from ..models.models import Sale, Expense, Business, ExpenseType
from datetime import datetime, timedelta

def calculate_metrics(business_id: int, db: Session):
    # 1. Fetch Data
    sales_query = db.query(Sale).filter(Sale.business_id == business_id).all()
    expenses_query = db.query(Expense).filter(Expense.business_id == business_id).all()

    # Convert to Pandas DataFrame
    sales_data = [{"date": s.date, "amount": s.total_amount} for s in sales_query]
    expenses_data = [{"date": e.date, "amount": e.amount, "type": e.expense_type} for e in expenses_query]

    df_sales = pd.DataFrame(sales_data)
    df_expenses = pd.DataFrame(expenses_data)
    
    # Handle empty data
    if df_sales.empty:
        total_revenue = 0.0
    else:
        total_revenue = float(df_sales["amount"].sum())

    if df_expenses.empty:
        total_expenses = 0.0
        fixed_expenses = 0.0
        variable_expenses = 0.0
    else:
        total_expenses = float(df_expenses["amount"].sum())
        fixed_expenses = float(df_expenses[df_expenses["type"] == ExpenseType.FIXED]["amount"].sum())
        variable_expenses = float(df_expenses[df_expenses["type"] == ExpenseType.VARIABLE]["amount"].sum())

    # Core Metrics
    net_profit = total_revenue - total_expenses
    profit_margin = (net_profit / total_revenue * 100) if total_revenue > 0 else 0.0

    # Cash Runway Calculation (Simplified)
    # Assumption: "Cash on Hand" is approximated by Total Profit (Revenue - Expenses) for now, 
    # or we could require a user input. For MVP, we use Net Profit as available cash.
    # Burn Rate = Avg monthly expenses (last 3 months)
    
    current_cash = net_profit # MVP simplification
    
    # Calculate Burn Rate
    if not df_expenses.empty:
        # Resample to monthly if possible, or just take total / months active
        # Simple approach: Average monthly expense
        # Ensure 'date' is datetime
        df_expenses['date'] = pd.to_datetime(df_expenses['date'])
        
        # Filter last 3 months
        three_months_ago = datetime.utcnow() - timedelta(days=90)
        recent_expenses = df_expenses[df_expenses['date'] >= three_months_ago]
        
        if not recent_expenses.empty:
             monthly_burn = recent_expenses["amount"].sum() / 3 # Simple 3-month avg
        else:
             monthly_burn = total_expenses # Fallback
    else:
        monthly_burn = 0.0

    cash_runway = (current_cash / monthly_burn) if monthly_burn > 0 else 999.9 # 999 means infinite

    return {
        "revenue": total_revenue,
        "expenses": total_expenses,
        "net_profit": net_profit,
        "profit_margin": profit_margin,
        "fixed_expenses": fixed_expenses,
        "variable_expenses": variable_expenses,
        "cash_runway_days": cash_runway * 30, # Convert months to days
        "monthly_burn": monthly_burn
    }

from ..models.models import MetricsSnapshot
from .alerts import evaluate_alerts

def create_snapshot_and_alert(business_id: int, db: Session):
    """
    Calculates current metrics, saves a snapshot, and triggers alert evaluation.
    """
    metrics = calculate_metrics(business_id, db)
    
    snapshot = MetricsSnapshot(
        business_id=business_id,
        revenue=metrics["revenue"],
        expenses=metrics["expenses"],
        profit=metrics["net_profit"],
        cash_runway_days=metrics["cash_runway_days"],
        date=datetime.utcnow()
    )
    db.add(snapshot)
    db.commit()
    db.refresh(snapshot)
    
    # Trigger Alerts
    evaluate_alerts(db, business_id)
    
    return snapshot
