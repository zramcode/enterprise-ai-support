
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import SecretStr
from sqlalchemy import URL

# Project root: enterprise-ai-support/
PROJECT_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    POSTGRES_DB: str
    POSTGRES_USER: str
    POSTGRES_PASSWORD: SecretStr
    POSTGRES_PORT: int = 5432
    POSTGRES_HOST: str = "127.0.0.1"
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    EMBEDDING_MODEL: str = "nomic-embed-text"
    EMBEDDING_DIMENSIONS: int = 768
    EMBEDDING_BATCH_SIZE: int = 16
    LLM_TEMPERATURE: float = 0.0
    LLM_MODEL: str = "llama3.2:1b"
    LLM_TIMEOUT: int = 300
    LLM_NUM_PREDICT: int = 120
    RETRIEVAL_SIMILARITY_THRESHOLD: float = 0.60
    CHUNK_SIZE: int = 500
    CHUNK_OVERLAP: int = 80
    RETRIEVAL_TOP_K: int = 5

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

#چرا امن‌تر است؟

#SecretStr: پسورد در لاگ، print و repr به‌صورت ********** نمایش داده می‌شود و تصادفی لو نمی‌رود.
#اعتبارسنجی: اگر مقدار اشتباه باشد (مثلاً پورت نامعتبر)، همان موقع بالا آمدن برنامه خطا می‌گیری، نه موقع اولین کوئری.
#هاست قابل تنظیم: 127.0.0.1 هاردکد نیست و برای Docker یا production فقط کافی است در .env عوضش کنی.
    @property
    def database_url(self) -> URL:
      
      return URL.create(
        drivername="postgresql+psycopg",
        username=self.POSTGRES_USER,
        password=self.POSTGRES_PASSWORD.get_secret_value(),
        host=self.POSTGRES_HOST,
        port=self.POSTGRES_PORT,
        database=self.POSTGRES_DB,
        )

settings = Settings()
