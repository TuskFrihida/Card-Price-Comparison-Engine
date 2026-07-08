"""
Central place for all configuration/secrets.

We never hard-code secrets in our code. Instead we read them from a .env file
(or the system environment). pydantic-settings does this automatically and
validates the values for us.
"""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Where the database lives. Defaults to a local SQLite file.
    database_url: str = "sqlite:///./cards.db"

    # eBay API credentials. Empty by default so the app can still run in
    # "demo mode" (seeded sample data) before you have real keys.
    ebay_client_id: str = ""
    ebay_client_secret: str = ""
    ebay_env: str = "production"          # "production" or "sandbox"
    ebay_marketplace: str = "EBAY_US"

    # Tells pydantic to load variables from the .env file.
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def ebay_is_configured(self) -> bool:
        """True only when both eBay keys are present."""
        return bool(self.ebay_client_id and self.ebay_client_secret)

    @property
    def ebay_oauth_url(self) -> str:
        if self.ebay_env == "sandbox":
            return "https://api.sandbox.ebay.com/identity/v1/oauth2/token"
        return "https://api.ebay.com/identity/v1/oauth2/token"

    @property
    def ebay_browse_url(self) -> str:
        if self.ebay_env == "sandbox":
            return "https://api.sandbox.ebay.com/buy/browse/v1/item_summary/search"
        return "https://api.ebay.com/buy/browse/v1/item_summary/search"


# A single shared settings object the rest of the app imports.
settings = Settings()
