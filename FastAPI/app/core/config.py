from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="BACKEDIT_", extra="ignore")
    host: str = "0.0.0.0"
    port: int = Field(default=7000, ge=1, le=65535)
    mongo_url: str = Field(default="mongodb://localhost:27017/", repr=False)
    cors_origins: list[str] = ["*"]
    cm_date_file: str = "D:/Backend/ServerDependency/serverTask/DependencyFiles/CMDateData.json"
    log_level: str = "INFO"


settings = Settings()
mongoDbDataBaseUrl = settings.mongo_url
serverErrorMsg='Server Error: An unexpected condition prevented the server from fulfilling the request.\nPlease contact Ghasem Yari (Ghasem.Yari@nak-mci.ir, 09907616282) for support.'
