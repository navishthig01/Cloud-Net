from dotenv import load_dotenv
import os
from sqlalchemy.engine import make_url

load_dotenv()

# Render DATABASE_URL or local DB_* configuration
DATABASE_URL = os.getenv("DATABASE_URL")

if DATABASE_URL:
    DATABASE_URL = make_url(DATABASE_URL)

    if DATABASE_URL.drivername in ("postgres", "postgresql"):
        DATABASE_URL = DATABASE_URL.set(drivername="postgresql+psycopg")

    DB_HOST = DATABASE_URL.host
    DB_PORT = DATABASE_URL.port or 5432
    DB_NAME = DATABASE_URL.database
    DB_USER = DATABASE_URL.username
    DB_PASSWORD = DATABASE_URL.password

else:
    DB_HOST = os.getenv("DB_HOST")
    DB_PORT = int(os.getenv("DB_PORT", 5432))
    DB_NAME = os.getenv("DB_NAME")
    DB_USER = os.getenv("DB_USER")
    DB_PASSWORD = os.getenv("DB_PASSWORD")

    if not all([DB_HOST, DB_NAME, DB_USER, DB_PASSWORD]):
        raise RuntimeError("Database configuration is incomplete.")
