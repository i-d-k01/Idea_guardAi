from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "IdeaGuard AI"
    ENVIRONMENT: str = "development"
    DATABASE_URL: str = "sqlite:///./ideaguard_local.db"
    JWT_SECRET_KEY: str = "dev-secret-key-change-in-production-minimum-32-chars"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 240
    GEMINI_API_KEY: str = ""
    EMBEDDING_MODEL_NAME: str = "all-MiniLM-L6-v2"
    AI_MAX_INPUT_CHARS: int = 12000
    AI_TIMEOUT_SECONDS: float = 12.0
    AI_DAILY_USER_QUOTA: int = 50
    SIMILARITY_THRESHOLD: float = 0.45
    DEMO_USER_EMAIL: str = "student@iiitsurat.ac.in"
    DEMO_USER_PASSWORD: str = "Hackathon@2026"
    DEMO_USER_ROLE: str = "admin"
    MAX_REQUEST_BYTES: int = 6 * 1024 * 1024
    CORS_ORIGINS: List[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
        "http://127.0.0.1:4173",
        "http://localhost:3000",
    ]

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    def require_secure_production_secrets(self) -> None:
        if self.ENVIRONMENT.lower() not in {"production", "prod"}:
            return
        weak_jwt = (
            not self.JWT_SECRET_KEY
            or "change-in-production" in self.JWT_SECRET_KEY
            or len(self.JWT_SECRET_KEY) < 32
        )
        if weak_jwt:
            raise RuntimeError("JWT_SECRET_KEY must be set to a strong secret in production.")


settings = Settings()
