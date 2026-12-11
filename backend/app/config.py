"""Application settings, read from environment variables (or backend/.env)."""
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # "operational" or "testing" - shown by /api/health so you can tell the
    # two app containers apart.
    app_env: str = "operational"

    # SQLAlchemy URL.  Defaults point at the dockerised Postgres from the host.
    database_url: str = "postgresql+psycopg://shop:shop@localhost:27432/shop_db"

    # Tokens are issued with this issuer (Keycloak's public URL)...
    keycloak_issuer: str = "http://localhost:27402/auth/realms/shop"
    # ...and their signing keys are fetched from here (inside docker this is
    # the internal keycloak:8080 address).
    keycloak_jwks_url: str = (
        "http://localhost:27402/auth/realms/shop/protocol/openid-connect/certs"
    )
    admin_role: str = "shop-admin"


@lru_cache
def get_settings() -> Settings:
    return Settings()
