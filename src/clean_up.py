#!/usr/bin/env python3
"""
Clean-up script for Azure AI AI Engineering system.

This script deletes all agents and threads from the Azure AI Projects client
to clean up resources and prevent accumulation of test/development artifacts.

Usage:
    python -m src.clean_up

The script will:
1. List all existing agents and threads
2. Confirm deletion with the user
3. Delete all agents and threads
4. Provide summary of cleanup results
"""

import logging
import sys

from azure.ai.agents.models import Agent, AgentThread
from azure.core.exceptions import HttpResponseError

from src.config import get_settings
from src.dependencies import get_project_client

logger = logging.getLogger(__name__)


def setup_logging():
    """Set up logging configuration consistent with the project."""
    logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

    # Set Azure SDK loggers to ERROR level only (consistent with dependencies.py)
    azure_ai_agents_logger = logging.getLogger("azure.ai.agents")
    azure_ai_agents_logger.setLevel(logging.ERROR)

    azure_core_logger = logging.getLogger("azure.core")
    azure_core_logger.setLevel(logging.ERROR)


def display_banner():
    """Display the cleanup script banner."""
    settings = get_settings()
    logger.info("=" * 70)
    logger.info("🧹 Azure AI AI Engineering System Cleanup")
    logger.info("=" * 70)
    logger.info("This script will delete ALL agents and threads from your")
    logger.info("Azure AI Projects workspace. This action cannot be undone.")
    logger.info("=" * 70)
    logger.info(f"Project: {settings.ai_foundry_project_name or 'Not configured'}")
    logger.info(f"Endpoint: {settings.ai_foundry_endpoint or 'Not configured'}")
    logger.info("=" * 70)


def list_all_agents() -> list[Agent]:
    """
    List all agents in the project.

    Returns:
        list[Agent]: List of all agents found
    """
    try:
        agents_client = get_project_client().agents
        agents = list(agents_client.list_agents())
        logger.info(f"Found {len(agents)} agent(s)")
        return agents
    except HttpResponseError as e:
        logger.error(f"Failed to list agents: {e}")
        return []
    except Exception as e:
        logger.error(f"Unexpected error listing agents: {e}")
        return []


def list_all_threads() -> list[AgentThread]:
    """
    List all threads in the project.

    Returns:
        list[AgentThread]: List of all threads found
    """
    try:
        agents_client = get_project_client().agents
        threads = list(agents_client.threads.list())
        logger.info(f"Found {len(threads)} thread(s)")
        return threads
    except HttpResponseError as e:
        logger.error(f"Failed to list threads: {e}")
        return []
    except Exception as e:
        logger.error(f"Unexpected error listing threads: {e}")
        return []


def delete_agent(agent_id: str, agent_name: str | None = None) -> bool:
    """
    Delete a single agent.

    Args:
        agent_id (str): The ID of the agent to delete
        agent_name (str, optional): The name of the agent for logging

    Returns:
        bool: True if deletion was successful, False otherwise
    """
    try:
        agents_client = get_project_client().agents
        agents_client.delete_agent(agent_id)
        display_name = f"'{agent_name}'" if agent_name else f"ID: {agent_id}"
        logger.info(f"✅ Successfully deleted agent {display_name}")
        return True
    except HttpResponseError as e:
        display_name = f"'{agent_name}'" if agent_name else f"ID: {agent_id}"
        logger.error(f"❌ Failed to delete agent {display_name}: {e}")
        return False
    except Exception as e:
        display_name = f"'{agent_name}'" if agent_name else f"ID: {agent_id}"
        logger.error(f"❌ Unexpected error deleting agent {display_name}: {e}")
        return False


def delete_thread(thread_id: str) -> bool:
    """
    Delete a single thread.

    Args:
        thread_id (str): The ID of the thread to delete

    Returns:
        bool: True if deletion was successful, False otherwise
    """
    try:
        agents_client = get_project_client().agents
        agents_client.threads.delete(thread_id)
        logger.info(f"✅ Successfully deleted thread ID: {thread_id}")
        return True
    except HttpResponseError as e:
        logger.error(f"❌ Failed to delete thread ID: {thread_id}: {e}")
        return False
    except Exception as e:
        logger.error(f"❌ Unexpected error deleting thread ID: {thread_id}: {e}")
        return False


def confirm_deletion(agents: list[Agent], threads: list[AgentThread]) -> bool:
    """
    Ask user to confirm deletion of all agents and threads.

    Args:
        agents (list[Agent]): List of agents to be deleted
        threads (list[AgentThread]): List of threads to be deleted

    Returns:
        bool: True if user confirms deletion, False otherwise
    """
    total_items = len(agents) + len(threads)

    if total_items == 0:
        logger.info("✨ No agents or threads found. Nothing to clean up!")
        return False

    logger.info(f"\n📋 Found {len(agents)} agent(s) and {len(threads)} thread(s) to delete:")

    if agents:
        logger.info("\n🤖 Agents:")
        for i, agent in enumerate(agents, 1):
            created_at = agent.created_at.strftime("%Y-%m-%d %H:%M:%S") if agent.created_at else "Unknown"
            logger.info(f"  {i}. {agent.name or 'Unnamed'} (ID: {agent.id[:12]}...) - Created: {created_at}")

    if threads:
        logger.info("\n🧵 Threads:")
        for i, thread in enumerate(threads, 1):
            created_at = thread.created_at.strftime("%Y-%m-%d %H:%M:%S") if thread.created_at else "Unknown"
            logger.info(f"  {i}. ID: {thread.id[:12]}... - Created: {created_at}")

    logger.info(f"\n⚠️  This will permanently delete {total_items} item(s).")
    logger.info("⚠️  This action cannot be undone.")

    while True:
        try:
            response = input("\nDo you want to proceed? (yes/no): ").strip().lower()
            if response in ["yes", "y"]:
                return True
            elif response in ["no", "n"]:
                return False
            else:
                logger.info("Please enter 'yes' or 'no'")
        except KeyboardInterrupt:
            logger.info("\n\n👋 Operation cancelled by user.")
            return False


def cleanup_all_resources() -> dict:
    """
    Clean up all agents and threads.

    Returns:
        dict: Summary of cleanup results
    """
    logger.info("🔍 Discovering agents and threads...")

    # Get all agents and threads
    agents = list_all_agents()
    threads = list_all_threads()

    # Confirm deletion
    if not confirm_deletion(agents, threads):
        return {"cancelled": True, "agents_deleted": 0, "threads_deleted": 0, "agents_failed": 0, "threads_failed": 0}

    logger.info("\n🧹 Starting cleanup process...")

    # Delete agents first (they may have dependencies on threads)
    agents_deleted = 0
    agents_failed = 0

    if agents:
        logger.info(f"\n🤖 Deleting {len(agents)} agent(s)...")
        for agent in agents:
            if delete_agent(agent.id, agent.name):
                agents_deleted += 1
            else:
                agents_failed += 1

    # Delete threads
    threads_deleted = 0
    threads_failed = 0

    if threads:
        logger.info(f"\n🧵 Deleting {len(threads)} thread(s)...")
        for thread in threads:
            if delete_thread(thread.id):
                threads_deleted += 1
            else:
                threads_failed += 1

    return {"cancelled": False, "agents_deleted": agents_deleted, "threads_deleted": threads_deleted, "agents_failed": agents_failed, "threads_failed": threads_failed}


def main():
    """Main entry point for the cleanup script."""
    setup_logging()
    display_banner()

    try:
        # Test connection to Azure AI Project
        logger.info("🔗 Connecting to Azure AI Project...")
        get_project_client()  # Test the connection
        logger.info("✅ Successfully connected to Azure AI Project")

        # Perform cleanup
        results = cleanup_all_resources()

        # Display results
        if results["cancelled"]:
            logger.info("\n👋 Cleanup cancelled by user.")
            return

        logger.info("\n" + "=" * 70)
        logger.info("📊 CLEANUP SUMMARY")
        logger.info("=" * 70)

        total_deleted = results["agents_deleted"] + results["threads_deleted"]
        total_failed = results["agents_failed"] + results["threads_failed"]

        logger.info(f"✅ Successfully deleted: {total_deleted} item(s)")
        logger.info(f"   - Agents: {results['agents_deleted']}")
        logger.info(f"   - Threads: {results['threads_deleted']}")

        if total_failed > 0:
            logger.info(f"❌ Failed to delete: {total_failed} item(s)")
            logger.info(f"   - Agents: {results['agents_failed']}")
            logger.info(f"   - Threads: {results['threads_failed']}")

        logger.info("=" * 70)

        if total_failed == 0 and total_deleted > 0:
            logger.info("🎉 All resources cleaned up successfully!")
        elif total_deleted == 0:
            logger.info("✨ No resources needed to be cleaned up.")
        else:
            logger.info("⚠️  Cleanup completed with some errors. Check logs above.")

    except KeyboardInterrupt:
        logger.info("\n\n⚠️  Operation cancelled by user")
        sys.exit(1)

    except Exception as e:
        logger.error(f"❌ Fatal error during cleanup: {e}")
        logger.info("Please check your Azure AI Project configuration and try again.")
        sys.exit(1)


if __name__ == "__main__":
    main()
