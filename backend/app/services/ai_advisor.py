import google.generativeai as genai
import os
import json
from sqlalchemy.orm import Session
from ..models.models import AIAdvice
from datetime import datetime

# Initialize Gemini (Must have GEMINI_API_KEY in env)
# For local dev without env, this might fail, so we wrap in try/except or handle gracefully
try:
    genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
    model = genai.GenerativeModel('gemini-1.5-flash')
except Exception as e:
    print(f"Warning: Gemini not configured. {e}")
    model = None

def get_financial_advice(business_id: int, context_data: dict, db: Session):
    """
    Generates advice based on the provided context (metrics + simulation).
    """
    if not model:
        return {
            "error": "AI model not configured. Please set GEMINI_API_KEY."
        }

    # 1. Prepare Prompts
    system_prompt = """You are an AI CFO advisor for small businesses.

Rules:
- Do NOT calculate numbers.
- Do NOT invent data.
- Only explain the provided metrics.
- Use simple, non-technical language.
- Always give a clear recommendation.
- Be conservative with advice.
- If risk is high, explicitly warn the user.
- Use currency symbols appropriate to the context (default ₹ INR).
"""

    user_prompt = f"""
Explain the business situation and decision impact using the provided data.
Highlight risks and give a clear recommendation.

Data:
{json.dumps(context_data, indent=2)}
"""

    try:
        # 2. Call AI
        # Gemini 1.5 Flash is efficient
        response = model.generate_content([system_prompt, user_prompt])
        advice_text = response.text

        # 3. Store Log
        log = AIAdvice(
            business_id=business_id,
            context=json.dumps(context_data),
            ai_response=advice_text,
            confidence_score=0.9, # Placeholder, real models might give logprobs
            model_used="gemini-1.5-flash",
            approved_by_human=False
        )
        db.add(log)
        db.commit()
        db.refresh(log)

        return {
            "advice": advice_text,
            "log_id": log.id
        }

    except Exception as e:
        print(f"AI Generation Error: {e}")
        return {"error": "Failed to generate advice."}
