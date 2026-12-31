from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    database_url: str
    cors_origins: list[str]
    upload_dir: Path = Path("uploads")
    
    max_upload_size: int = 10 * 1024 * 1024
    allowed_extensions: list[str] = [".pdf", ".txt"]
    allowed_mime_types: list[str] = ["application/pdf", "text/plain"]
    
    embedding_model: str = "BAAI/bge-small-en-v1.5"
    chunk_size: int = 400
    chunk_overlap: int = 50

    db_echo: bool = False
    model_config = SettingsConfigDict(env_file=("../.env", ".env"), extra="ignore")

settings = Settings()