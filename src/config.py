from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql://postgres:postgres@localhost:5432/urlshortener"
    redis_url: str = "redis://localhost:6379/0"
    celery_broker_url: str = "redis://localhost:6379/1"
    base_url: str = "http://localhost:8000"
    short_code_length: int = 6

    model_config = {"env_file": ".env"}


settings = Settings()
