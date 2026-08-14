from pydantic_settings import BaseSettings
import os


class Settings(BaseSettings):
    APP_NAME: str = "MEmoAdapt"
    DATABASE_URL: str = "sqlite:///./memo_adapt.db"
    SECRET_KEY: str = "memo-adapt-super-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    class Config:
        env_file = ".env"


settings = Settings()
