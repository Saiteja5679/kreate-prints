from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    database_url: str = "sqlite:///./kreateprints_dev.db"
    frontend_origin: str = "http://localhost:3000"
    whatsapp_number: str = "916302477796"
    admin_api_key: str = "change-me"
    upload_dir: str = "uploads"
    max_upload_mb: int = 8
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
