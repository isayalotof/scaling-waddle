"""Application configuration management."""

from typing import List, Optional
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )

    # Database
    database_host: str = Field(default="localhost", env="DATABASE_HOST")
    database_port: int = Field(default=5432, env="DATABASE_PORT")
    database_name: str = Field(default="isay", env="DATABASE_NAME")
    database_user: str = Field(default="isay_user", env="DATABASE_USER")
    database_password: str = Field(default="", env="DATABASE_PASSWORD")

    # Anthropic API
    anthropic_api_key: str = Field(default="", env="ANTHROPIC_API_KEY")
    anthropic_proxy: Optional[str] = Field(
        default=None,
        env="ANTHROPIC_PROXY"
    )  # HTTP/HTTPS proxy для API запросов

    # Redis
    redis_host: str = Field(default="localhost", env="REDIS_HOST")
    redis_port: int = Field(default=6379, env="REDIS_PORT")
    redis_password: str = Field(default="", env="REDIS_PASSWORD")

    # MinIO S3
    minio_endpoint: str = Field(default="localhost:9000", env="MINIO_ENDPOINT")
    minio_access_key: str = Field(
        default="minioadmin", env="MINIO_ACCESS_KEY"
    )
    minio_secret_key: str = Field(
        default="minioadmin123", env="MINIO_SECRET_KEY"
    )
    minio_bucket: str = Field(default="isay-videos", env="MINIO_BUCKET")

    # JWT
    jwt_secret_key: str = Field(
        default="change_this_secret_key_in_production",
        env="JWT_SECRET_KEY"
    )
    jwt_algorithm: str = Field(default="HS256", env="JWT_ALGORITHM")
    jwt_access_token_expire_minutes: int = Field(
        default=60 * 24 * 7,  # 7 days
        env="JWT_ACCESS_TOKEN_EXPIRE_MINUTES"
    )

    # Application
    app_host: str = Field(default="0.0.0.0", env="APP_HOST")
    app_port: int = Field(default=8000, env="APP_PORT")
    cors_origins: str = Field(
        default="*",  # Allow all origins (can be restricted via env)
        env="CORS_ORIGINS"
    )

    # File upload
    max_upload_size: int = Field(
        default=500 * 1024 * 1024,  # 500 MB
        env="MAX_UPLOAD_SIZE"
    )
    allowed_video_extensions: List[str] = [
        ".mp4", ".avi", ".mov", ".mkv", ".wmv", ".flv", ".webm"
    ]
    allowed_audio_extensions: List[str] = [
        ".mp3", ".wav", ".m4a", ".ogg", ".flac", ".aac", ".wma"
    ]

    @property
    def allowed_file_extensions(self) -> List[str]:
        """Get all allowed file extensions (video + audio)."""
        return self.allowed_video_extensions + self.allowed_audio_extensions

    @property
    def database_url(self) -> str:
        """Construct database connection URL."""
        return (
            f"host={self.database_host} "
            f"port={self.database_port} "
            f"dbname={self.database_name} "
            f"user={self.database_user} "
            f"password={self.database_password}"
        )

    @property
    def cors_origins_list(self) -> List[str]:
        """Parse CORS origins from comma-separated string."""
        return [origin.strip() for origin in self.cors_origins.split(",")]


def get_settings() -> Settings:
    """Get application settings singleton."""
    return Settings()
