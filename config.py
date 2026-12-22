import os
from dotenv import load_dotenv

load_dotenv()


def database_url():
    url = os.getenv("DATABASE_URL", "sqlite:///tracker.db")
    # SQLAlchemy needs to be told to use the psycopg (v3) driver
    for prefix in ("postgres://", "postgresql://"):
        if url.startswith(prefix):
            return "postgresql+psycopg://" + url[len(prefix):]
    return url


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY")
    SQLALCHEMY_DATABASE_URI = database_url()
    # Neon sleeps when idle, so test each connection before using it
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.getenv("RENDER") is not None  # HTTPS only on Render
