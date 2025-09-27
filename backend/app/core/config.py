from functools import lru_cache
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
import os
from pathlib import Path


def _resolve_env_file() -> str | None:
	# Ensure we load backend/.env when starting from project root or backend dir
	if os.environ.get("ENV_FILE"):
		return os.environ["ENV_FILE"]
	backend_dir = Path(__file__).resolve().parents[2]  # .../backend
	backend_env = backend_dir / ".env"
	root_env = backend_dir.parent / ".env"
	if backend_env.exists():
		return str(backend_env)
	if root_env.exists():
		return str(root_env)
	return ".env"


class Settings(BaseSettings):
	model_config = SettingsConfigDict(env_file=_resolve_env_file(), env_file_encoding="utf-8", extra="ignore")

	# CORS
	BACKEND_CORS_ORIGINS: str = Field(default="http://localhost:5173,http://localhost:3000")

	# Supabase
	SUPABASE_URL: str = Field(default="")
	SUPABASE_ANON_KEY: str = Field(default="")
	SUPABASE_SERVICE_ROLE_KEY: str = Field(default="")

	# OpenAI
	OPENAI_API_KEY: str = Field(default="")

	# Retell
	RETELL_API_KEY: str = Field(default="")
	RETELL_PROJECT_ID: str = Field(default="")

	# Logging
	LOG_LEVEL: str = Field(default="info")

	@property
	def cors_origins(self) -> List[str]:
		return [o.strip() for o in self.BACKEND_CORS_ORIGINS.split(",") if o.strip()]


@lru_cache

def get_settings() -> "Settings":
	return Settings()


settings = get_settings()
