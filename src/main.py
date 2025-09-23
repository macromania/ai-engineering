"""
AI Engineering System

This application demonstrates a AI Engineering system for automated tasks
using Azure AI Projects.
"""

import logging
import sys
import traceback

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")


def main():
    """Main application entry point."""

    try:
        # Create and initialize main agent
        logger.info("🔧 Initializing AI agents...")
    except KeyboardInterrupt:
        logger.info("\n\n⚠️  Operation cancelled by user")
        sys.exit(1)

    except Exception as e:
        logger.error(f"Application error: {e}")
        logger.info(f"\n❌ Error: {e}")
        logger.info("Please check your configuration and try again.")
        # show traceback for debugging
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
