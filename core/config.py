from pydantic_settings import BaseSettings, SettingsConfigDict

from dotenv import load_dotenv
load_dotenv()

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = ""
    database_url_admin: str = ""
    llm_provider: str = "google"
    llm_model: str = ""
    google_api_key: str = ""
    anthropic_api_key: str = ""
    gmail_address: str = ""
    gmail_app_password: str = ""
    groq_api_key: str = ""


settings = Settings()