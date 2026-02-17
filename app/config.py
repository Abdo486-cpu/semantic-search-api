from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://postgres:postgres@db:5432/semantic_search"
    embedding_model: str = "all-MiniLM-L6-v2"
    embedding_dimension: int = 384
    top_k_default: int = 10

    model_config = {"env_prefix": ""}


settings = Settings()
