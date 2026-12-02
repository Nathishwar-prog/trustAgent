from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, model_validator


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    app_env: str = "development"
    storage_root: Path = Path("runtime")
    max_upload_mb: int = Field(20, ge=1, le=100)
    max_rows: int = Field(100000, ge=10)
    max_columns: int = Field(100, ge=1)
    max_recovery_attempts: int = Field(3, ge=0, le=10)
    max_execution_seconds: int = Field(300, ge=1, le=3600)
    max_worker_memory_mb: int = Field(8192, ge=512, le=65536)
    max_restart_attempts: int = Field(1, ge=0, le=5)
    isolated_workers: bool = True
    max_llm_requests_per_run: int = Field(20, ge=0, le=100)
    random_seed: int = 42
    llm_provider: str = "offline"
    llm_model: str = ""
    llm_api_key: str = Field("", repr=False)
    api_auth_token: str = Field("", repr=False)
    llm_base_url: str = ""

    @model_validator(mode="after")
    def production_requirements(self):
        if self.app_env == "production" and (
            len(self.api_auth_token) < 32 or not self.isolated_workers
        ):
            raise ValueError(
                "Production requires a 32-character API_AUTH_TOKEN and isolated workers"
            )
        return self

    def prepare(self):
        self.storage_root.mkdir(parents=True, exist_ok=True)
        (self.storage_root / "datasets").mkdir(exist_ok=True)
        (self.storage_root / "models").mkdir(exist_ok=True)
        return self
