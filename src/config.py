"""
Configuration settings for the AI Engineering Azure AI project.

This module uses Pydantic Settings V2 to load and validate environment variables
from the .env file with type safety and validation.
"""

from functools import lru_cache
from typing import Any

from pydantic import Field, HttpUrl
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
    ai_foundry_endpoint: HttpUrl | None = Field(default=None, description="HTTPS endpoint URL for AI Foundry service")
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


# Convenience functions for common configuration access
def get_ai_foundry_config() -> dict[str, Any]:
    """
    Get AI Foundry configuration as a dictionary.

    Returns:
        dict[str, Any]: AI Foundry configuration parameters
    """
    settings: Settings = get_settings()
    return {
        "endpoint": str(settings.ai_foundry_endpoint) if settings.ai_foundry_endpoint else None,
        "api_key": settings.ai_foundry_primary_key,
        "project_name": settings.ai_foundry_project_name,
        "project_id": settings.ai_foundry_project_id,
    }


def get_gpt_deployment_config() -> dict[str, str | None]:
    """
    Get GPT-4o deployment configuration as a dictionary.

    Returns:
        dict[str, str | None]: GPT-4o deployment configuration parameters
    """
    settings = get_settings()
    return {
        "deployment_name": settings.gpt_4o_deployment_name,
        "deployment_id": settings.gpt_4o_deployment_id,
    }


def get_azure_config() -> dict[str, str | None]:
    """
    Get Azure resource configuration as a dictionary.

    Returns:
        dict[str, str | None]: Azure resource configuration parameters
    """
    settings = get_settings()
    return {
        "resource_group_name": settings.azure_resource_group_name,
        "location": settings.azure_location,
    }
