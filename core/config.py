from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings using Pydantic Settings"""
    get_contact_info_tool_name: str = Field("get_contact_info", env="GET_CONTACT_INFO_TOOL_NAME")
    send_contact_request_tool_name: str = Field("send_contact_request", env="SEND_CONTACT_REQUEST_TOOL_NAME")
    rag_page_info_tool_name: str = Field("rag_page_info", env="RAG_PAGE_INFO_TOOL_NAME")

    google_api_key: str = Field(..., env="GOOGLE_API_KEY")
    qdrant_host: str = Field("localhost", env="QDRANT_HOST")
    qdrant_api_key: str = Field(..., env="QDRANT_API_KEY")
    qdrant_collection: str = Field(..., env="QDRANT_COLLECTION")
    qdrant_vector_size: int = Field(..., env="QDRANT_VECTOR_SIZE")
    qdrant_distance: str = Field(..., env="QDRANT_DISTANCE")
    gemini_model: str = Field(..., env="GEMINI_MODEL")
    ollama_model: str = Field(..., env="OLLAMA_MODEL")
    ollama_host: str = Field(..., env="OLLAMA_HOST")
    langsmith_api_key: str = Field(..., env="LANGSMITH_API_KEY")
    api_url: str = Field(..., env="API_URL")
    
    langfuse_public_key: str = Field(..., env="LANGFUSE_PUBLIC_KEY")
    langfuse_secret_key: str = Field(..., env="LANGFUSE_SECRET_KEY")
    langfuse_host: str = Field("https://cloud.langfuse.com", env="LANGFUSE_HOST")

    mail_sender: str = Field(..., env="MAIL_SENDER")
    mail_app_password: str = Field(..., env="MAIL_APP_PASSWORD")
    mail_receiver: str = Field(..., env="MAIL_RECEIVER")
    mail_server: str = Field("smtp.gmail.com", env="MAIL_SERVER")
    mail_port: int = Field(..., env="MAIL_PORT")

    whatsapp_api_url: str = Field(..., env="WHATSAPP_API_URL")
    whatsapp_to: str = Field(..., env="WHATSAPP_TO")
    whatsapp_verify_token: str = Field(..., env="WHATSAPP_VERIFY_TOKEN")

    message_threshold: int = Field(..., env="MESSAGE_THRESHOLD")
    llm_subset : int = Field(5, env="LLM_SUBSET")

    mongo_uri: str = Field(..., env="MONGO_URI")
    mongo_db_name: str = Field(..., env="MONGO_DB_NAME")
    mongo_collection_name: str = Field(..., env="MONGO_COLLECTION_NAME")

    postgres_url: str = Field(..., env="POSTGRES_URL")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()