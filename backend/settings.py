"""Application settings."""
from typing import Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Database
    database_url: str = "sqlite:///catalog.db"

    # Deere API
    deere_api_base_url: str = "https://partscatalog.deere.com"

    # OpenTelemetry (optional, can be set via env)
    otel_service_name: str = "catalog-api"
    otel_exporter_otlp_traces_endpoint: str = "http://localhost:4317"

    # SSL Verification (default False for local testing, MUST be True for production)
    ssl_verify: bool = False
    ssl_ca_bundle: Optional[str] = None  # Optional path to custom CA bundle

    class Config:
        """Pydantic config."""

        env_file = ".env"
        case_sensitive = False


settings = Settings()

