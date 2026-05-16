
import os
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()

db_url = os.getenv("DATABASE_URL")

try:
    engine = create_engine(db_url)
    with engine.connect() as conn:
        result = conn.execute(text("SELECT count(*) FROM pg_stat_activity"))
        print(f"Total connections: {result.fetchone()[0]}")
except Exception as e:
    print(f"Error: {e}")
