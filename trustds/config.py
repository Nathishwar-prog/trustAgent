from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    app_env: str = "development"
    storage_root: Path = Path("runtime")
    max_upload_mb: int = Field(20, ge=1, le=100)
    max_rows: int = Field(100000, ge=10)
    max_columns: int = Field(100, ge=1)
    max_recovery_attempts: int = Field(3, ge=0, le=10)
    max_execution_seconds: int = Field(300, ge=1, le=3600)
    max_llm_requests_per_run: int = Field(20, ge=0, le=100)
    random_seed: int = 42
    llm_provider: str = "offline"
    llm_model: str = ""
    llm_api_key: str = ""
    llm_base_url: str = ""

    def prepare(self):
        self.storage_root.mkdir(parents=True, exist_ok=True)
        (self.storage_root / "datasets").mkdir(exist_ok=True)
        (self.storage_root / "models").mkdir(exist_ok=True)
        return self
