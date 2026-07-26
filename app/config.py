from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    All configuration for the app, loaded from environment variables (.env).

    Why this exists: instead of hardcoding your DB password and JWT secret in
    code (which would get committed to GitHub), we declare them here. Pydantic
    reads them from .env, validates the types, and CRASHES ON STARTUP if any
    are missing — so you find out immediately, not at 2am in production.
    """

    # --- Database ---
    database_hostname: str
    database_port: str
    database_name: str
    database_username: str
    database_password: str

    # --- JWT auth ---
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


# A single shared instance the rest of the app imports.
settings = Settings()
