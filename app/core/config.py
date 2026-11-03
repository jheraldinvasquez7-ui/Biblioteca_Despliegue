from functools import lru_cache
from typing import Literal

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str
    secret_key: SecretStr = Field(min_length=32)
    algorithm: Literal["HS256"] = "HS256"
    access_token_expire_minutes: int = Field(default=15, ge=1)
    refresh_token_expire_days: int = Field(default=7, ge=1)
    cors_origins: list[str] = Field(default_factory=list)
    environment: Literal["dev", "test", "prod"] = "dev"
    test_database_url: str | None = None
    cloudinary_url: SecretStr | None = None

    @model_validator(mode="after")
    def validate_production_cors(self):
        if self.environment == "prod" and "*" in self.cors_origins:
            raise ValueError("CORS_ORIGINS no puede contener * en produccion")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()
