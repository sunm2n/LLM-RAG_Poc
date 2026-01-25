"""Application settings and configuration."""
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Database Configuration
    database_url: str = Field(..., alias="DATABASE_URL")

    # OpenAI API Configuration
    openai_api_key: str = Field(..., alias="OPENAI_API_KEY")
    openai_model: str = Field(
        default="text-embedding-3-small",
        alias="OPENAI_MODEL"
    )
    openai_embedding_dimension: int = Field(
        default=1536,
        alias="OPENAI_EMBEDDING_DIMENSION"
    )

    # Search Configuration
    default_top_k: int = Field(default=5, alias="DEFAULT_TOP_K")
    default_similarity_threshold: float = Field(
        default=0.7,
        alias="DEFAULT_SIMILARITY_THRESHOLD"
    )

    # Application Configuration
    app_name: str = Field(
        default="Developer Recommendation System",
        alias="APP_NAME"
    )
    app_version: str = Field(default="1.0.0", alias="APP_VERSION")
    debug: bool = Field(default=False, alias="DEBUG")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Global settings instance
settings = Settings()
