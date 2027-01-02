from __future__ import annotations

import os
from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Census Mitra AI"
    app_env: str = "development"
    app_version: str = "1.0.0"
    pilot_region: str = "Kasaragod, Kerala"
    demo_mode: bool = True
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000"

    jwt_secret_key: str = "dev-insecure-census-mitra-secret-change-in-production"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 480
    hash_salt: str = "census-mitra-privacy-salt-dev"

    rate_limit_requests_per_minute: int = 120
    rate_limit_ai_requests_per_minute: int = 30

    database_url: str = (
        "sqlite:////tmp/census_mitra.db"
        if os.environ.get("VERCEL")
        else "sqlite:///./census_mitra.db"
    )

    vector_store_backend: str = "local_hybrid"
    chroma_persist_dir: str = "./chroma_data"
    rag_chunk_size: int = 550
    rag_chunk_overlap: int = 100
    rag_top_k: int = 4
    rag_sufficiency_threshold: float = 0.30

    llm_provider: str = "demo"
    llm_model: str = "demo-grounded-v1"
    openai_api_key: str = ""
    gemini_api_key: str = ""
    ollama_base_url: str = "http://localhost:11434"

    asr_provider: str = "demo"
    tts_provider: str = "demo"
    bhashini_api_key: str = ""
    bhashini_user_id: str = ""

    default_retention_days: int = 90
    privacy_logging_enabled: bool = True

    n8n_enabled: bool = False
    n8n_webhook_base_url: str = "http://localhost:5678/webhook"
    n8n_webhook_secret: str = ""

    @property
    def cors_origin_list(self) -> List[str]:
        origins = [o.strip() for o in self.cors_origins.split(",") if o.strip()]
        for env_key in ("VERCEL_URL", "VERCEL_PROJECT_PRODUCTION_URL"):
            host = os.environ.get(env_key, "").strip()
            if host:
                url = host if host.startswith("http") else f"https://{host}"
                if url not in origins:
                    origins.append(url)
        return origins or ["http://localhost:5173"]

    @property
    def is_live_llm_configured(self) -> bool:
        if self.llm_provider == "openai":
            return bool(self.openai_api_key)
        if self.llm_provider == "gemini":
            return bool(self.gemini_api_key)
        if self.llm_provider == "ollama":
            return bool(self.ollama_base_url)
        # Auto-enable live mode if user provided a Gemini or OpenAI key
        return bool(self.gemini_api_key or self.openai_api_key)

    @property
    def effective_llm_mode(self) -> str:
        return "live" if self.is_live_llm_configured else "demo"


@lru_cache
def get_settings() -> Settings:
    return Settings()
