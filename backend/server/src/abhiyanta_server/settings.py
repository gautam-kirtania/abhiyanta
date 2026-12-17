"""Configuration, read from environment variables that start with ABHIYANTA_."""

from enum import StrEnum

from pydantic_settings import BaseSettings, SettingsConfigDict


class Role(StrEnum):
    ALL = "all"
    API = "api"
    WORKER = "worker"
    GATEWAY = "gateway"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="ABHIYANTA_")

    role: Role = Role.ALL
    # The default matches the local development database in deploy/compose.yaml.
    database_url: str = "postgresql+psycopg://abhiyanta_app:abhiyanta_app@localhost:5432/abhiyanta"
    host: str = "127.0.0.1"
    port: int = 8000
