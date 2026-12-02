from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List


class Settings(BaseSettings):
    APP_NAME: str = "Orbit Hub"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"
    DATABASE_URL: str = "sqlite+aiosqlite:///./orbit.db"
    CORS_ORIGINS: List[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]
    SECRET_KEY: str = "dev-secret-change-in-production"
    
    # Keycloak OIDC
    KEYCLOAK_ISSUER_URL: str = "http://keycloak:8080/realms/orbit-hub"
    KEYCLOAK_CLIENT_ID: str = "orbit-hub-frontend"
    
    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=True,
    )


settings = Settings()