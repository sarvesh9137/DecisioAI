from sqlalchemy.orm import Session
from .metrics import calculate_metrics
from ..models.models import DecisionSimulation, RiskLevel
import json

def run_simulation(business_id: int, simulation_type: str, params: dict, db: Session):
    # 1. Get Baseline Metrics
    baseline = calculate_metrics(business_id, db)
    
    # 2. Initialize Projected Metrics with Baseline
    projected = baseline.copy()
    
    recommendation = ""
    risk = RiskLevel.MEDIUM

    # 3. Apply Simulation Logic
    if simulation_type == "PRICE_CHANGE":
        # Params: {"percentage": 10.0} (e.g. +10%)
        pct_change = params.get("percentage", 0.0) / 100.0
        
        # Assumption: Quantity stays same (Inelastic) for MVP
        # Revenue increases by pct_change
        projected["revenue"] = baseline["revenue"] * (1 + pct_change)
        
        # Recalculate Profit
        projected["net_profit"] = projected["revenue"] - projected["expenses"]
        
        if pct_change > 0:
            recommendation = "Increasing price increases profit immediately unless volume drops."
            risk = RiskLevel.HIGH if pct_change > 0.2 else RiskLevel.MEDIUM
        else:
             recommendation = "Decreasing price lowers margins. Ensure volume increase compensates."

    elif simulation_type == "EXPENSE_REDUCTION":
        # Params: {"amount": 500, "type": "fixed"}
        reduction_amount = params.get("amount", 0.0)
        target_type = params.get("type", "variable") # fixed or variable
        
        if target_type == "fixed":
            projected["fixed_expenses"] = max(0, baseline["fixed_expenses"] - reduction_amount)
            projected["expenses"] = projected["fixed_expenses"] + baseline["variable_expenses"]
        else:
            projected["variable_expenses"] = max(0, baseline["variable_expenses"] - reduction_amount)
            projected["expenses"] = baseline["fixed_expenses"] + projected["variable_expenses"]

        projected["net_profit"] = projected["revenue"] - projected["expenses"]
        recommendation = "Cutting expenses directly improves bottom line."
        risk = RiskLevel.LOW

    elif simulation_type == "HIRING":
        # Params: {"cost": 3000, "count": 1}
        cost = params.get("cost", 0.0) * params.get("count", 1)
        
        projected["fixed_expenses"] += cost
        projected["expenses"] += cost
        projected["net_profit"] = projected["revenue"] - projected["expenses"]
        
        recommendation = "Hiring increases fixed costs. Ensure revenue growth justifies it."
        risk = RiskLevel.MEDIUM

    # Recalculate Runway
    # Using projected profit as proxy for future cash flow or just re-using the baseline logic
    # Runway = Current Cash / New Burn Rate
    # If expenses changed, Burn Rate changes.
    
    # Estimate new monthly burn
    if projected["expenses"] > 0:
         # Assuming the simulation applies to monthly expenses
         # We need to know if the reduction is monthly or one-time.
         # Assumption: All simulations are "Monthly Run Rate" changes.
         projected["monthly_burn"] = projected["expenses"]  # Simplified: Total expenses = Monthly burn for simulation context
    
    projected["cash_runway_days"] = (projected["net_profit"] / projected["monthly_burn"] * 30) if projected["monthly_burn"] > 0 else 999.9

    # 4. Save Record
    sim_record = DecisionSimulation(
        business_id=business_id,
        decision_type=simulation_type,
        input_data=json.dumps(params), # JSON serialization
        metrics_before=json.dumps(baseline),
        metrics_after=json.dumps(projected),
        recommendation=recommendation,
        risk_level=risk
    )
    db.add(sim_record)
    db.commit()
    db.refresh(sim_record)

    return {
        "simulation_id": sim_record.id,
        "baseline": baseline,
        "projected": projected,
        "recommendation": recommendation,
        "risk": risk
    }
