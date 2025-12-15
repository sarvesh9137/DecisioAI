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
            # Check if column exists
            print("Checking if auth_id column exists...")
            result = conn.execute(text("SELECT column_name FROM information_schema.columns WHERE table_name='users' AND column_name='auth_id'"))
            if result.fetchone():
                print("Column 'auth_id' already exists.")
            else:
                print("Adding 'auth_id' column to 'users' table...")
                conn.execute(text("ALTER TABLE users ADD COLUMN auth_id VARCHAR"))
                conn.execute(text("CREATE UNIQUE INDEX ix_users_auth_id ON users (auth_id)"))
                conn.commit()
                print("Migration successful! 'auth_id' column added.")
        except Exception as e:
            print(f"Migration failed: {e}")

if __name__ == "__main__":
    run_migration()
