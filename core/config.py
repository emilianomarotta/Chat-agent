from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings using Pydantic Settings"""

    google_api_key: str = Field(..., env="GOOGLE_API_KEY")
    qdrant_host: str = Field("localhost", env="QDRANT_HOST")
    qdrant_api_key: str = Field(..., env="QDRANT_API_KEY")
    gemini_model: str = Field(..., env="GEMINI_MODEL")
    ollama_model: str = Field(..., env="OLLAMA_MODEL")
    langsmith_api_key: str = Field(..., env="LANGSMITH_API_KEY")
    api_url: str = Field(..., env="API_URL")
    
    langfuse_public_key: str = Field(..., env="LANGFUSE_PUBLIC_KEY")
    langfuse_secret_key: str = Field(..., env="LANGFUSE_SECRET_KEY")
    langfuse_host: str = Field("https://cloud.langfuse.com", env="LANGFUSE_HOST")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()