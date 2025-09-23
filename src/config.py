"""
Configuration settings for the AI Engineering Azure AI project.

This module uses Pydantic Settings V2 to load and validate environment variables
from the .env file with type safety and validation.
"""

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables and .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Azure Resource Group Configuration
    azure_resource_group_name: str | None = Field(default=None, description="Name of the Azure Resource Group")
    azure_location: str | None = Field(default=None, description="Azure region/location for resources")

    # AI Foundry Resource Configuration
    ai_foundry_name: str | None = Field(default=None, description="Name of the AI Foundry resource")
    ai_foundry_endpoint: str | None = Field(default=None, description="HTTPS endpoint URL for AI Foundry service")
    ai_foundry_primary_key: str | None = Field(default=None, description="Primary access key for AI Foundry (optional for development)")

    # AI Foundry Project Configuration
    ai_foundry_project_name: str | None = Field(default=None, description="Name of the AI Foundry project")
    ai_foundry_project_id: str | None = Field(default=None, description="Full resource ID path for the AI Foundry project")

    # GPT-4.1 Deployment Configuration
    gpt_4_1_deployment_name: str | None = Field(default=None, description="Name of the GPT-4.1 deployment")
    gpt_4_1_deployment_id: str | None = Field(default=None, description="Full resource ID path for the GPT-4.1 deployment")


@lru_cache
def get_settings() -> Settings:
    """
    Get the application settings instance (singleton).

    Uses lru_cache to ensure only one Settings instance is created
    and reused across the application.

    Returns:
        Settings: The configured settings singleton instance
    """
    return Settings()
