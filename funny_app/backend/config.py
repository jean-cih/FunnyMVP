import os
from pathlib import Path
from dotenv import load_dotenv

VERSION = "v2"

BASE_DIR = Path(__file__).resolve().parents[2]
FRONTEND_DIR = BASE_DIR / "funny_app" /  "frontend" / VERSION
DB_PATH = BASE_DIR / "funny_app" / "database" / "counter.db"

load_dotenv(BASE_DIR / ".env")

SECRET_KEY = os.getenv("SECRET_KEY")
if not SECRET_KEY:
    raise RuntimeError("Не задан SECRET_KEY в файле .env")

ALGORITHM = "HS256"
DATABASE_URL = f"sqlite:///{DB_PATH}"
