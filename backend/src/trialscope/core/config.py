from functools import lru_cache
from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parents[4]
ENV_FILE = PROJECT_ROOT / ".env" if (PROJECT_ROOT / ".env").exists() else ".env"


class Settings(BaseSettings):
    app_name: str = "TrialScope API"
    app_env: str = "development"
    log_level: str = "INFO"
    api_prefix: str = "/api/v1"
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:5173"])

    clinicaltrials_api_base_url: str = "https://clinicaltrials.gov/api/v2"
    clinicaltrials_page_size: int = Field(default=30, ge=1, le=1000)
    clinicaltrials_max_page_size: int = Field(default=100, ge=1, le=1000)

    ncbi_eutils_base_url: str = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
    ncbi_tool: str = "trialscope"
    ncbi_email: str | None = None
    ncbi_api_key: str | None = None
    ncbi_requests_per_second: float = Field(default=3.0, gt=0, le=10)

    ranking_bm25_weight: float = Field(default=0.65, ge=0, le=1)
    ranking_semantic_weight: float = Field(default=0.35, ge=0, le=1)
    enable_semantic_ranking: bool = False
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    semantic_model_cache_dir: str = ".data/models"

    cache_ttl_seconds: int = Field(default=300, ge=0)
    cache_max_entries: int = Field(default=256, ge=1, le=10000)
    http_timeout_seconds: float = Field(default=20.0, gt=0, le=120)
    max_search_results: int = Field(default=100, ge=1, le=1000)

    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
