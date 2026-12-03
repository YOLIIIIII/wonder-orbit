from functools import lru_cache
from typing import Literal
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    database_url: str = "postgresql+psycopg://wonder:wonder@localhost:5432/wonder"
    semantic_enabled: bool = True
    embedding_model_dir: str = ".cache/embedding/multilingual-e5-small"
    agent_max_requests: int = Field(default=5, ge=2, le=5)
    agent_context_max_chars: int = Field(default=26000, ge=4000, le=100000)
    live_batch_request_limit: int = Field(default=60, ge=1, le=60)
    live_batch_token_limit: int = Field(default=50000, ge=1)
    personal_mode: bool = False
    live_mode: bool = False
    live_development_batch: bool = False
    live_product_ledger: bool = False
    live_batch_id: str = Field(default="", pattern=r"^[a-zA-Z0-9_-]{0,64}$")
    search_batch_requests: int = Field(default=20, ge=1, le=20)
    search_batch_credits: int = Field(default=40, ge=2, le=40)
    live_session_runs: int = Field(default=20, ge=1, le=1000)
    live_session_requests: int = Field(default=60, ge=1, le=10000)
    tavily_api_key: str = ""
    web_search_enabled: bool = False
    autonomous_live: bool = False
    mock_mode: bool = True
    model_provider: Literal["openai-compatible", "bailian"] = "openai-compatible"
    model_api_base_url: str = "https://api.openai.com/v1"
    model_api_key: str = ""
    model_name: str = "gpt-4o-mini"
    model_timeout: float = Field(default=30, gt=0, le=300)
    model_max_retries: int = Field(default=1, ge=0, le=3)
    model_max_tokens: int = Field(default=2048, ge=256, le=8192)
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    @property
    def effective_mock(self) -> bool:
        return False if self.live_mode else self.mock_mode or not self.model_api_key


@lru_cache
def settings() -> Settings:
    return Settings()
