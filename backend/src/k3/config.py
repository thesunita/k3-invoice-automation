"""Typed settings loaded from environment variables (prefix K3_) or a .env file."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="K3_", env_file="../.env", extra="ignore")

    env: Literal["local", "ci"] = "local"
    data_dir: Path = Path("../data")

    llm_provider: str = ""
    llm_model: str = ""
    # SecretStr keeps the key out of logs and reprs.
    llm_api_key: SecretStr = SecretStr("")


@lru_cache
def get_settings() -> Settings:
    return Settings()
