from sqlalchemy.orm import Session
from ..models.models import MetricsSnapshot, Alert, Business, User
from .notifier import send_email
from datetime import date, datetime

def evaluate_alerts(db: Session, business_id: int):
    """
    Evaluates alert rules for a business based on the latest metrics.
    """
    snapshots = (
        db.query(MetricsSnapshot)
        .filter(MetricsSnapshot.business_id == business_id)
        .order_by(MetricsSnapshot.date.desc())
        .limit(7)
        .all()
    )

    if not snapshots:
        return

    latest = snapshots[0]
    
    # Get business owner email
    business = db.query(Business).filter(Business.id == business_id).first()
    owner_email = None
    if business and business.owner:
        owner_email = business.owner.email

    # Rule 1: Low Cash Runway (Critical)
    # Threshold: < 30 days
    if latest.cash_runway_days < 30:
        create_and_notify(
            db, 
            business_id, 
            "LOW_CASH_RUNWAY", 
            "HIGH", 
            f"Cash runway is critically low ({latest.cash_runway_days:.1f} days). Immediate action recommended.",
            owner_email
        )

    # Rule 2: Negative Profit Trend (Warning)
    # If profit < 0 for 2 consecutive snapshots
    if len(snapshots) >= 2:
        prev = snapshots[1]
        if latest.profit < 0 and prev.profit < 0:
            create_and_notify(
                db, 
                business_id, 
                "NEGATIVE_PROFIT_TREND", 
                "MEDIUM", 
                "Profit has been negative for the last 2 periods.",
                owner_email
            )
            
    # Rule 3: Expense Spike (Info)
    # If expenses > avg(last 7 days) * 1.25
    if len(snapshots) > 1:
        avg_expenses = sum(s.expenses for s in snapshots) / len(snapshots)
        if latest.expenses > avg_expenses * 1.25:
             create_and_notify(
                db, 
                business_id, 
                "EXPENSE_SPIKE", 
                "LOW", 
                f"Expenses ({latest.expenses}) are 25% higher than the recent average ({avg_expenses:.2f}).",
                owner_email
            )

def create_and_notify(db: Session, business_id: int, alert_type: str, severity: str, message: str, email: str = None):
    # Check for existing unacknowledged alert of same type (debounce)
    # Or strict daily limit? The user said "Idempotent".
    # We check if an unacknowledged alert exists.
    exists = (
        db.query(Alert)
        .filter(
            Alert.business_id == business_id,
            Alert.alert_type == alert_type,
            Alert.acknowledged == False
        )
        .first()
    )

    if not exists:
        alert = Alert(
            business_id=business_id,
            alert_type=alert_type,
            severity=severity,
            message=message,
            triggered_at=datetime.utcnow(),
            acknowledged=False
        )
        db.add(alert)
        db.commit()
        print(f"Created Alert: {alert_type} for Business {business_id}")
        
        if email:
            send_email(email, f"DecisioAI Alert: {alert_type}", message)
