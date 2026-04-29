import os
from dotenv import load_dotenv
from typing import Optional

# Load .env file from backend/.env
# __file__ is .../backend/app/core/config.py
# We need to go up 3 levels: core -> app -> backend -> .env
dotenv_path = os.path.join(os.path.dirname(__file__), "..", "..", ".env")
load_dotenv(dotenv_path=os.path.abspath(dotenv_path))


class Settings:
    """Simple settings class to mimic the previous Pydantic behavior."""
    def __init__(self):
        # Required
        self.DATABASE_URL: Optional[str] = os.getenv("DATABASE_URL")
        self.SECRET_KEY: Optional[str] = os.getenv("SECRET_KEY")

        # Optional with defaults
        self.ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
        self.REFRESH_TOKEN_EXPIRE_DAYS: int = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7"))
        self.ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")

        # MercadoPago (optional)
        self.MP_ACCESS_TOKEN: Optional[str] = os.getenv("MP_ACCESS_TOKEN")
        self.MP_PUBLIC_KEY: Optional[str] = os.getenv("MP_PUBLIC_KEY")
        self.CORS_ORIGINS: Optional[str] = os.getenv("CORS_ORIGINS", "http://localhost:5173")

        # Validate required vars
        if not self.DATABASE_URL:
            raise ValueError("DATABASE_URL is required in .env")
        if not self.SECRET_KEY:
            raise ValueError("SECRET_KEY is required in .env")


settings = Settings()
