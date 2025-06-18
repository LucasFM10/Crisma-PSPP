# app/core/config.py
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    DATABASE_URL: str
    # A variável pode não existir, então definimos um valor padrão `False`
    USE_MOCK_DATA: bool = False

    model_config = SettingsConfigDict(env_file=".env")

settings = Settings()