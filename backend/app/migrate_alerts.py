from sqlalchemy import create_engine, text
import os
from dotenv import load_dotenv
from pathlib import Path

# Load env variables explicitly
env_path = Path(__file__).resolve().parent.parent / '.env'
load_dotenv(env_path)

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    print("DATABASE_URL not found in .env")
    exit(1)

def run_migration():
    engine = create_engine(DATABASE_URL)
    with engine.connect() as conn:
        try:
            print("Checking if 'alerts' table exists...")
            result = conn.execute(text("SELECT to_regclass('public.alerts')"))
            if result.fetchone()[0]:
                print("'alerts' table already exists.")
            else:
                print("Creating 'alerts' table...")
                conn.execute(text("""
                    CREATE TABLE alerts (
                        id SERIAL PRIMARY KEY,
                        business_id INTEGER REFERENCES businesses(id),
                        alert_type VARCHAR,
                        severity VARCHAR,
                        message VARCHAR,
                        triggered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        acknowledged BOOLEAN DEFAULT FALSE
                    )
                """))
                conn.execute(text("CREATE INDEX ix_alerts_business_id ON alerts (business_id)"))
                conn.execute(text("CREATE INDEX ix_alerts_id ON alerts (id)"))
                conn.commit()
                print("Migration successful! 'alerts' table created.")
        except Exception as e:
            print(f"Migration failed: {e}")

if __name__ == "__main__":
    run_migration()
