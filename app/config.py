from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    mongodb_url: str = "mongodb://localhost:27017"
    db_name: str = "brain_tumor_db"
    secret_key: str = "change-me"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 1440
    model_path: str = "brain_tumor_detector.h5"

    class Config:
        env_file = ".env"


settings = Settings()
