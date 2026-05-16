
import os
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()

db_url = os.getenv("DATABASE_URL")

try:
    engine = create_engine(db_url)
    with engine.connect() as conn:
        result = conn.execute(text("SELECT job_id, status, created_at FROM plans ORDER BY created_at DESC LIMIT 5"))
        print("Latest 5 plans:")
        for row in result:
            print(row)
except Exception as e:
    print(f"Error: {e}")
