from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # Database
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/proyecto_big_data"
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_NAME: str = "proyecto_big_data"
    DB_USER: str = "postgres"
    DB_PASSWORD: str = "postgres"

    # Application
    APP_HOST: str = "0.0.0.0"
    APP_PORT: int = 8000
    DEBUG: bool = True

    # Data Simulation
    SIMULATION_INTERVAL: int = 10  # seconds

    # Machine Learning
    MODEL_RETRAIN_INTERVAL: int = 3600  # seconds

    # CSV Data Path
    CSV_DATA_PATH: str = "data/sensor_data.csv"

    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()
