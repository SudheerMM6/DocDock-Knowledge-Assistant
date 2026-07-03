import os
from dataclasses import dataclass
from functools import lru_cache

FALLBACK_ANSWER = "I don’t know based on the available support documents."


@dataclass
class Settings:
    app_env: str = "local"
    log_level: str = "INFO"
    database_url: str = "postgresql+psycopg://playersupport:playersupport@localhost:5432/playersupport"
    use_database: bool = False
    openai_api_key: str = ""
    embedding_model: str = "local-hashing-v1"
    generation_model: str = "no-key-extractive-v1"
    reranker_model: str = "lexical-cross-encoder-lite-v1"
    langfuse_secret_key: str = ""
    langfuse_public_key: str = ""
    langfuse_host: str = "https://cloud.langfuse.com"
    otel_exporter_otlp_endpoint: str = ""
    enable_raw_trace_text: bool = False
    app_version: str = "0.1.0"

    @property
    def demo_mode(self) -> bool:
        return not bool(self.openai_api_key)


@lru_cache
def get_settings() -> Settings:
    return Settings(
        app_env=os.getenv("APP_ENV", "local"),
        log_level=os.getenv("LOG_LEVEL", "INFO"),
        database_url=os.getenv(
            "DATABASE_URL",
            "postgresql+psycopg://playersupport:playersupport@localhost:5432/playersupport",
        ),
        use_database=os.getenv("USE_DATABASE", "false").lower() == "true",
        openai_api_key=os.getenv("OPENAI_API_KEY", ""),
        embedding_model=os.getenv("EMBEDDING_MODEL", "local-hashing-v1"),
        generation_model=os.getenv("GENERATION_MODEL", "no-key-extractive-v1"),
        reranker_model=os.getenv("RERANKER_MODEL", "lexical-cross-encoder-lite-v1"),
        langfuse_secret_key=os.getenv("LANGFUSE_SECRET_KEY", ""),
        langfuse_public_key=os.getenv("LANGFUSE_PUBLIC_KEY", ""),
        langfuse_host=os.getenv("LANGFUSE_HOST", "https://cloud.langfuse.com"),
        otel_exporter_otlp_endpoint=os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", ""),
        enable_raw_trace_text=os.getenv("ENABLE_RAW_TRACE_TEXT", "false").lower() == "true",
    )


settings = get_settings()
