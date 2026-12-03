from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """应用配置，统一从环境变量 / .env 读取。"""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Task API"
    debug: bool = True

    # postgresql+psycopg://用户:密码@主机:端口/库名
    database_url: str = (
        "postgresql+psycopg://taskuser:task123456@127.0.0.1:5432/taskdb"
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
