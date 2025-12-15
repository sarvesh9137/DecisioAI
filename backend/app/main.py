from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os
from pathlib import Path

# Load .env from backend directory
env_path = Path(__file__).resolve().parent.parent / '.env'
load_dotenv(dotenv_path=env_path)

from .core.database import engine, Base
from .models import models
from .api import metrics, sales, expenses, businesses, simulations, advisor, alerts

# Create tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(title="DecisioAI API", version="0.1.0")

# Configure CORS
origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(metrics.router, tags=["Metrics"])
app.include_router(sales.router, tags=["Sales"])
app.include_router(expenses.router, tags=["Expenses"])
app.include_router(businesses.router, tags=["Businesses"])
app.include_router(simulations.router, tags=["Simulations"])
app.include_router(advisor.router, tags=["Advisor"])

@app.get("/")
def read_root():
    return {"message": "Welcome to DecisioAI API"}

@app.get("/health")
def health_check():
    return {"status": "ok"}
