from pydantic import Field, validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    environment: str = Field("development", env="ENVIRONMENT")
    database_url: str = Field("sqlite+aiosqlite:///./property_mgmt.db", env="DATABASE_URL")
    redis_url: str = Field("redis://redis:6379/0", env="REDIS_URL")
    minio_endpoint: str = Field("minio:9000", env="MINIO_ENDPOINT")
    minio_access_key: str = Field("minioadmin", env="MINIO_ACCESS_KEY")
    minio_secret_key: str = Field("minioadmin", env="MINIO_SECRET_KEY")
    minio_bucket: str = Field("maintenance-images", env="MINIO_BUCKET")
    qdrant_host: str = Field("http://qdrant:6333", env="QDRANT_HOST")
    qdrant_collection: str = Field("tickets", env="QDRANT_COLLECTION")
    ollama_host: str = Field("http://ollama:11434", env="OLLAMA_HOST")
    ollama_embedding_model: str = Field("qwen2.5:7b-instruct", env="OLLAMA_EMBEDDING_MODEL")
    jwt_secret_key: str = Field("supersecretjwtkey", env="JWT_SECRET_KEY")
    jwt_algorithm: str = Field("HS256", env="JWT_ALGORITHM")
    jwt_expire_minutes: int = Field(60 * 24, env="JWT_EXPIRE_MINUTES")
    allowed_origins: list[str] = Field(["http://localhost:5173"], env="ALLOWED_ORIGINS")

    @validator("minio_endpoint")
    def normalize_minio_endpoint(cls, value: str) -> str:
        return value.rstrip("/")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
