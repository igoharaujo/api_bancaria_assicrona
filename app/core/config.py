from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "API Bancária"
    APP_VERSION: str = "1.0.0"
    APP_DESCRIPTION: str = "API RESTful assíncrona para gerenciamento de contas e transações bancárias"

    DATABASE_URL: str = "sqlite+aiosqlite:///./banco.db"

    SECRET_KEY: str = "mude-esta-chave-em-producao-use-openssl-rand-hex-32"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    class Config:
        env_file = ".env"


settings = Settings()
