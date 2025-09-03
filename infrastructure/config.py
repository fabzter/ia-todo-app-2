from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./todo.db"
    JWT_SECRET_KEY: str = (
        "a_very_secret_key"  # This should be overridden by an environment variable
    )

    class Config:
        env_file = ".env"


settings = Settings()
