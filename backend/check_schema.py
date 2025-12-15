from dotenv import load_dotenv
from pathlib import Path
import os

env_path = Path(__file__).resolve().parent / '.env'
print(f"Loading env from: {env_path}")
load_dotenv(env_path)

from app.core.database import SessionLocal, engine
from sqlalchemy import inspect

inspector = inspect(engine)
columns = [c['name'] for c in inspector.get_columns('users')]
print(f"User columns: {columns}")
if 'auth_id' in columns:
    print("SUCCESS: auth_id exists")
else:
    print("FAILURE: auth_id missing")
