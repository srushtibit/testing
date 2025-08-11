"""Configuration settings for the Multi-Agent Enterprise Support System."""

import os
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings."""
    
    # Google Cloud and ADK settings
    google_cloud_project: str = Field(default="", env="GOOGLE_CLOUD_PROJECT")
    google_application_credentials: Optional[str] = Field(default=None, env="GOOGLE_APPLICATION_CREDENTIALS")
    
    # Model settings
    default_model: str = Field(default="gemini-2.0-flash", env="DEFAULT_MODEL")
    embedding_model: str = Field(default="text-embedding-004", env="EMBEDDING_MODEL")
    
    # Email settings for escalation
    smtp_server: str = Field(default="smtp.gmail.com", env="SMTP_SERVER")
    smtp_port: int = Field(default=587, env="SMTP_PORT")
    email_username: str = Field(default="", env="EMAIL_USERNAME")
    email_password: str = Field(default="", env="EMAIL_PASSWORD")
    escalation_email: str = Field(default="", env="ESCALATION_EMAIL")
    
    # Knowledge base settings
    knowledge_base_path: str = Field(default="./knowledge_base", env="KNOWLEDGE_BASE_PATH")
    dataset_path: str = Field(default="./dataset", env="DATASET_PATH")
    
    # Agent communication settings
    enable_custom_protocol: bool = Field(default=True, env="ENABLE_CUSTOM_PROTOCOL")
    protocol_learning_rate: float = Field(default=0.1, env="PROTOCOL_LEARNING_RATE")
    
    # Logging
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "allow"  # Allow extra fields from environment


# Global settings instance
settings = Settings()
