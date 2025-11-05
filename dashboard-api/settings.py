"""Application settings."""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Jaeger Configuration
    jaeger_query_base_url: str = "http://localhost:16686/api"

    # Authentication
    auth_mode: str = "none"  # "none" or "oauth2"
    dashboard_api_key: Optional[str] = None

    # OAuth2 Configuration (when auth_mode=oauth2)
    oauth2_issuer_url: Optional[str] = None
    oauth2_client_id: Optional[str] = None
    oauth2_client_secret: Optional[str] = None
    oauth2_redirect_uri: str = "http://localhost:9000/auth/callback"
    oauth2_scopes: str = "openid profile"

    class Config:
        """Pydantic config."""

        env_file = ".env"
        case_sensitive = False


settings = Settings()

