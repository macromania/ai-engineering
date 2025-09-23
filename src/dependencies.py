"""
Dependencies and utilities for the multi-agent website testing system.

This module provides:
- Azure AI Project client initialization and management
- File I/O utilities for thread-based run outputs
- Utility functions for agent team coordination
- Markdown file management for human-readable outputs
"""

import logging
from datetime import datetime
from functools import lru_cache
from pathlib import Path
from typing import Any

from azure.ai.agents.models import AgentThread
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential

from .config import get_settings

logger = logging.getLogger(__name__)


class DependencyManager:
    """Manages Azure AI Project client and file I/O operations for the multi-agent system."""

    _instance: "DependencyManager | None" = None
    _initialized: bool = False

    def __new__(cls) -> "DependencyManager":
        """Ensure only one instance exists (Singleton pattern)."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        """Initialize the dependency manager with Azure client (only once)."""
        if not DependencyManager._initialized:
            self._project_client: AIProjectClient | None = None
            self._current_thread: AgentThread | None = None
            self._runs_base_path = Path("runs")
            self._setup_logging()
            DependencyManager._initialized = True

    def _setup_logging(self) -> None:
        """Set up logging configuration."""
        logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")

        # Set Azure SDK AI agents logger to ERROR level only
        azure_ai_agents_logger = logging.getLogger("azure.ai.agents")
        azure_ai_agents_logger.setLevel(logging.ERROR)

        # Set Azure SDK core logger to ERROR level only
        azure_core_logger = logging.getLogger("azure.core")
        azure_core_logger.setLevel(logging.ERROR)

    @property
    def project_client(self) -> AIProjectClient:
        """Get or create the Azure AI Project client."""
        if self._project_client is None:
            settings = get_settings()

            if not settings.ai_foundry_name or not settings.ai_foundry_project_name:
                raise ValueError("AI Foundry name and project name must be configured. Please check your environment variables.")

            # Construct the correct Azure AI Projects endpoint
            # Pattern: https://{ai_foundry_name}.services.ai.azure.com/api/projects/{project_name}
            project_endpoint = f"https://{settings.ai_foundry_name}.services.ai.azure.com/api/projects/{settings.ai_foundry_project_name}"

            self._project_client = AIProjectClient(
                endpoint=project_endpoint,
                credential=DefaultAzureCredential(),
            )
            logger.info(f"Initialized Azure AI Project client with endpoint: {project_endpoint}")

        return self._project_client


# Singleton instance getter with lru_cache for performance
@lru_cache(maxsize=1)
def get_dependency_manager() -> DependencyManager:
    """Get the singleton DependencyManager instance."""
    return DependencyManager()


@lru_cache(maxsize=1)
def get_project_client() -> AIProjectClient:
    """Get the Azure AI Project client instance."""
    return get_dependency_manager().project_client
