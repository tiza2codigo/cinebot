"""Configuración de CineBot: variables de entorno y archivo .env."""
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="CINEBOT_", env_file=".env")

    data_dir: Path = ROOT / "data"
    models_dir: Path = ROOT / "models"
    ollama_model: str = "llama3.2:3b"
    log_level: str = "INFO"
    mode: str = "ollama"


settings = Settings()
