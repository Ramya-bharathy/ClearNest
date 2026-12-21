"""Settings are read from environment variables / backend/.env (never hardcoded)."""
from pathlib import Path
from urllib.parse import quote_plus
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[1]
ROOT_DIR = BACKEND_DIR.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=BACKEND_DIR / ".env", extra="ignore")

    DB_USER: str = "clearnest_user"
    DB_PASSWORD: str = ""
    DB_HOST: str = "localhost"
    DB_PORT: int = 3306
    DB_NAME: str = "clearnest_db"
    DATABASE_URL: str | None = None  # optional full override (the tests use SQLite)

    SECRET_KEY: str = ""
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 480
    FRONTEND_ORIGIN: str = "http://localhost:5173"

    SEED_ADMIN_EMAIL: str = "admin@clearnest.local"
    SEED_ADMIN_PASSWORD: str = ""
    SEED_RESIDENT_PASSWORD: str = ""

    UPLOAD_DIR: str = str(ROOT_DIR / "uploads")
    MAX_UPLOAD_MB: int = 5

    @property
    def db_url(self) -> str:
        if self.DATABASE_URL:
            return self.DATABASE_URL
        return (f"mysql+pymysql://{quote_plus(self.DB_USER)}:{quote_plus(self.DB_PASSWORD)}"
                f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}?charset=utf8mb4")


settings = Settings()
if not settings.SECRET_KEY:
    raise RuntimeError("SECRET_KEY is not set. Copy .env.example to backend/.env and set SECRET_KEY.")
