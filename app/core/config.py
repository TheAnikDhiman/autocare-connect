from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="AUTOCARE_", env_file=ROOT / ".env", extra="ignore",
        hide_input_in_errors=True,
    )
    api_token: SecretStr = Field(min_length=32)
    db_path: Path = ROOT / "autocare.db"
