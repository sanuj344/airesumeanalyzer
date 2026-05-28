import os
from pydantic_settings import BaseSettings
from pydantic import Field

class Settings(BaseSettings):
    DATABASE_URL: str = Field(default="sqlite:///./resume_analyzer.db", validation_alias="DATABASE_URL")
    UPLOAD_DIR: str = Field(default="./uploads", validation_alias="UPLOAD_DIR")
    MODEL_NAME: str = Field(default="en_core_web_sm", validation_alias="MODEL_NAME")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"

# Instantiate settings
settings = Settings()

# Create upload directory if it doesn't exist
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
