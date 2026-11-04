"""Application configuration settings."""
from app.core.companies import ALL_SYMBOLS
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    PROJECT_NAME: str = "ChronosMatch"
    VERSION: str = "0.1.0"
    DESCRIPTION: str = "Zero-Copy High-Frequency Trading Engine (Educational Simulation)"
    API_V1_PREFIX: str = "/api/v1"
    
    # Database
    DATABASE_URL: str = "sqlite:///./chronosmatch.db"
    
    # Matching Engine Settings
    DEFAULT_SYMBOL: str = "INFY"
    SUPPORTED_SYMBOLS: list[str] = ALL_SYMBOLS

    model_config = SettingsConfigDict(case_sensitive=True, env_file=".env", extra="ignore")


settings = Settings()
