from pydantic_settings import BaseSettings
from pydantic_settings import SettingsConfigDict


class AppSettings(BaseSettings):
    """Настройки приложения."""

    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8', extra='ignore')

    APP: str = 'main:app'
    HOST: str = '0.0.0.0'
    PORT: int = 8000
    SWAGGER_TITLE: str = 'Blog API'
    APP_VERSION: str = '0.0.0'
    ROOT_PATH: str = ''
    IS_DEBUG: bool = False
    STATIC_PATH: str = 'src/static'
    AUTH_URL: str = 'http://localhost:8000'
    SQL_DSN: str = 'postgresql+asyncpg://user:password@localhost:5432/db'
    USERS_SQL_SCHEMA: str = 'users'
    POSTS_SQL_SCHEMA: str = 'post'
    SECRET_KEY: str = 'very_secret_64_chars_hash'
    JWT_ALGORITHM: str = 'HS256'
    ACCESS_TOKEN_EXPIRES_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRES_MINUTES: int = 43200
    SMTP_HOST: str = 'example.mail.com'
    SMTP_PORT: int = 587
    SMTP_USER: str = 'example@gmail.com'
    SMTP_PASSWORD: str = 'change me pass word'
    SMTP_TIMEOUT: int = 10
    SMTP_USE_TLS: bool = False
    SMTP_START_TLS: bool = True
    SMTP_ALLOWED_SENDER_DOMAINS: str = 'example.com'
    IS_NEED_SEND_EMAIL: bool = True


app_settings = AppSettings()
