"""
Multi-Agent System

This application demonstrates a multi-agent system for automated tasks
using Azure AI Projects.
"""

import logging
import re
import sys
import traceback
from pathlib import Path
from urllib.parse import urlparse

from azure.ai.agents import AgentsClient
from azure.ai.agents.models import BrowserAutomationTool, MessageRole

from src.agent_event_handler import MyEventHandler
from src.config import get_settings
from src.dependencies import get_project_client
from src.explorer_agent import get_explorer_agent_prompt
from src.team_leader_agent import get_team_leader_agent
from src.test_plan_agent import get_test_plan_agent_prompt
from src.testing_agent import get_testing_agent_prompt

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")


def display_banner():
    """Display the application banner."""
    print("=" * 70)
    logger.info("🤖 Multi-Agent Website Testing System")
    print("=" * 70)
    logger.info("This system uses AI agents to analyze websites and create test plans:")
    logger.info("• Explorer Agent: Analyzes website structure")
    logger.info("• Test Plan Agent: Creates executable test plans")
    logger.info("• All outputs saved as human-readable Markdown files")
    logger.info("=" * 70)


def get_user_url() -> str | None:
    """Get URL input from user with validation."""
    while True:
        logger.info("Please enter a website URL to test:")
        logger.info("Examples: https://example.com, github.com, localhost:3000")
        url = input("URL: ").strip()

        if not url:
            logger.info("❌ URL cannot be empty. Please try again.\n")
            continue

        if url.lower() in ["quit", "exit", "q"]:
            return None

        return url


def validate_url(url: str) -> tuple[bool, str]:
    """
    Validate the provided URL.

    Returns:
        tuple[bool, str]: (is_valid, error_message_or_cleaned_url)
    """
    if not url or not url.strip():
        return False, "URL cannot be empty"

    url = url.strip()

    # Add protocol if missing
    if not url.startswith(("http://", "https://")):
        url = f"https://{url}"

    try:
        parsed = urlparse(url)

        # Check if URL has valid components
        if not parsed.netloc:
            return False, "Invalid URL format - missing domain"

        # Basic domain validation
        domain_pattern = r"^[a-zA-Z0-9][a-zA-Z0-9-]{0,61}[a-zA-Z0-9]?\.[a-zA-Z]{2,}$|^localhost$|^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$"
        if not re.match(domain_pattern, parsed.netloc.split(":")[0]):
            return False, "Invalid domain format"

        logger.info(f"URL validated successfully: {url}")
        return True, url

    except Exception as e:
        logger.error(f"URL validation error: {e}")
        return False, f"URL validation failed: {str(e)}"


def coordinate_testing_workflow(url: str) -> bool:
    """
    Coordinate the complete website testing workflow using Team Leader Agent.

    Args:
        url: The validated URL to test
    """
    project_client = get_project_client()
    try:
        # Execute workflow within context manager using Team Leader Agent
        with project_client:
            agents_client = project_client.agents

            logger.info("🤝 Creating Team Leader Agent...")

            # Create Team Leader Agent
            team_leader_success = get_team_leader_agent().create_agent(agents_client)
            if not team_leader_success:
                logger.error("Failed to create Team Leader Agent - workflow failed")
                return False

            logger.info("Team Leader Agent created successfully")

            # Execute Team Leader Agent to coordinate entire workflow
            logger.info("Starting intelligent workflow coordination...")
            coordination_success = get_team_leader_agent().execute(agents_client, url)
            if not coordination_success:
                logger.error("Team Leader Agent coordination failed - workflow failed")
                return False

            logger.info(f"✅ Team Leader coordinated workflow completed successfully for URL: {url}")

            return True

    except Exception as e:
        logger.error(f"❌ Workflow coordination failed: {e}")

        return False


def alternate_testing_workflow(url: str) -> bool:
    """
    Creates a thread for the team of agents.
    Calls the agents in the order:
      1. Explorer Agent - Analyzes website structure and identifies testable elements
      2. Test Plan Agent - Generates executable test plans from exploration results
      3. Testing Agent - Executes browser automation tasks
    Saves output from one agent run to be used as input to the next agent run.
    """
    project_client = get_project_client()

    try:
        logger.info("🔄 Starting alternate testing workflow...")
        logger.info(f"Target URL: {url}")

        # Execute workflow within context manager
        with project_client:
            agents_client = project_client.agents

            # Create shared thread for all agents
            main_agents_thread = agents_client.threads.create()
            logger.info(f"📊 Created shared thread: {main_agents_thread.id}")

            # Create output directory for this workflow run
            output_dir = Path("runs") / main_agents_thread.id
            output_dir.mkdir(parents=True, exist_ok=True)
            logger.info(f"📁 Created output directory: {output_dir}")

            settings = get_settings()
            connection_id = settings.playwright_connection or "not-set"

            browser_automation_agent_instructions = """
                You are an Agent helping with browser automation tasks.
                You can answer questions, provide information, and assist with various tasks
                related to web browsing using the Browser Automation tool tool available to you.
                """

            # Step 0: URL validation (redundant but ensures safety)
            url_validation_agent = agents_client.create_agent(
                model=settings.gpt_4o_deployment_name or "gpt-4o",
                name="alt-url-validation-agent",
                instructions=browser_automation_agent_instructions,
                tools=BrowserAutomationTool(connection_id=connection_id).definitions,
            )

            exploration_agent = agents_client.create_agent(
                model=settings.gpt_4o_deployment_name or "gpt-4o",
                name="alt-exploration-agent",
                instructions=get_explorer_agent_prompt(),
                tools=BrowserAutomationTool(connection_id=connection_id).definitions,
            )
            planning_agent = agents_client.create_agent(
                model=settings.gpt_4o_deployment_name or "gpt-4o",
                name="alt-planning-agent",
                instructions=get_test_plan_agent_prompt(),
                tools=BrowserAutomationTool(connection_id=connection_id).definitions,
            )

            test_execution_agent = agents_client.create_agent(
                model=settings.gpt_4o_deployment_name or "gpt-4o",
                name="alt-test-execution-agent",
                instructions=get_testing_agent_prompt(),
                tools=BrowserAutomationTool(connection_id=connection_id).definitions,
            )

            agents_client.messages.create(
                thread_id=main_agents_thread.id,
                role=MessageRole.USER,
                content=f"""
                Your goal is to report that {url} is valid and the website is up & running.
                Navigate to {url}
                """,
            )

            # with agents_client.runs.stream(thread_id=main_agents_thread.id, agent_id=url_validation_agent.id, event_handler=MyEventHandler()) as stream:
            #     stream.until_done()
            execute_agent(agents_client, main_agents_thread.id, url_validation_agent.id)

            validation_response = agents_client.messages.get_last_message_by_role(thread_id=main_agents_thread.id, role=MessageRole.AGENT)

            if not validation_response or not validation_response.text_messages:
                logger.error("No response from Explorer Agent")
                return False

            validation_output = validation_response.text_messages[0].text.value

            logger.info(f"[SYSTEM] ✅ {validation_output}")

            # Step 3: Execute Explorer Agent
            logger.info("🔍 Step 1: Executing Explorer Agent...")
            agents_client.messages.create(
                thread_id=main_agents_thread.id,
                role=MessageRole.USER,
                content=f"""
                You are the Explorer Agent with browser automation capabilities. Your goal is to explore and analyze the website {url} using the Browser Automation tool available to you.

                Please conduct a comprehensive exploration following these requirements:

                1. **Autonomous Operation**: Proceed automatically without asking for user input or confirmation
                2. **Use Browser Automation Tool**: Navigate the website using browser automation capabilities
                3. **Focus on Public Areas**: Explore only public, non-authenticated sections of the website
                4. **Structured Analysis**: Identify and document testable areas with evidence

                Your exploration should result in:
                - A crawl strategy with seed URLs and scope definition
                - Discovered testable areas categorized by type (navigation, forms, search, content, etc.)
                - Each area should include evidence (URLs, selectors, keywords) and test suggestions
                - Priority classification (P1/P2/P3) for each testable area
                - Coverage summary and recommendations

                Please format your findings using the structured format specified in your system prompt, enclosed in <EXPLORATION_RESULTS> tags.

                Begin your exploration of {url} now using the browser automation tool.

                Navigate to {url}
                """,
            )

            # Execute Explorer Agent
            # explorer_run = agents_client.runs.create_and_process(thread_id=thread_id, agent_id=explorer_agent_id)

            # logger.info(f"Explorer Agent run status: {explorer_run.status}")
            # if explorer_run.status == "failed":
            #     logger.error(f"Explorer Agent failed: {explorer_run.last_error}")
            #     return False
            # with agents_client.runs.stream(thread_id=main_agents_thread.id, agent_id=exploration_agent.id, event_handler=MyEventHandler()) as stream:
            #     stream.until_done()
            execute_agent(agents_client, main_agents_thread.id, exploration_agent.id)

            # Get Explorer Agent results
            explorer_response = agents_client.messages.get_last_message_by_role(thread_id=main_agents_thread.id, role=MessageRole.AGENT)

            if not explorer_response or not explorer_response.text_messages:
                logger.error("No response from Explorer Agent")
                return False

            explorer_output = explorer_response.text_messages[0].text.value

            logger.info("✅ Explorer Agent completed successfully")

            # Step 4: Execute Test Plan Agent
            # logger.info("📋 Step 2: Creating Test Plan Agent...")
            # test_plan_agent_id = get_test_plan_agent().create_agent(agents_client)
            # if not test_plan_agent_id:
            #     logger.error("Failed to create Test Plan Agent")
            #     return False

            logger.info("📋 Step 2: Executing Test Plan Agent...")
            agents_client.messages.create(
                thread_id=main_agents_thread.id,
                role=MessageRole.USER,
                content=f"""
                You are the Test Plan Agent specialized in converting website exploration results into executable test plans. You have access to the Browser Automation tool for test plan validation and selector verification.

                Your goal is to generate a comprehensive, executable test plan for the website {url} using the Browser Automation tool available to you.

                **AUTONOMOUS OPERATION**: Generate complete test plans automatically without requesting additional information. Focus on public, non-authenticated functionality only.

                **INPUT - EXPLORATION RESULTS:**
                {explorer_output}

                **REQUIRED TASKS:**
                1. **Parse Exploration Output**: Extract testable areas, priorities (P1/P2/P3), selectors, and evidence from the exploration results
                2. **Use Browser Automation Tool**: Validate test plan feasibility and gather additional selector information using the browser automation capabilities
                3. **Generate Test Plan**: Create a structured, executable test plan with stable selectors and fallback strategies
                4. **Focus on Public Areas**: Only include tests for public, non-authenticated functionality
                5. **Include Evidence**: Use specific URLs, selectors, and keywords found during exploration

                **OUTPUT REQUIREMENTS:**
                - Format your test plan using the structured format specified in your system prompt
                - Enclose results in <TEST_PLAN_RESULTS> tags
                - Include Plan Summary with scope, goals, key assertions, and risks
                - Provide Test Plan Configuration with environment variables and timeouts
                - Generate detailed Test Steps with stable selectors and fallback strategies
                - Use browser automation tool to validate selectors and test feasibility

                Begin generating the executable test plan for {url} now, using the browser automation tool to validate and enhance your plan.

                Navigate to {url}
                """,
            )

            # Execute Test Plan Agent
            # test_plan_run = agents_client.runs.create_and_process(thread_id=thread_id, agent_id=test_plan_agent_id)

            # logger.info(f"Test Plan Agent run status: {test_plan_run.status}")
            # if test_plan_run.status == "failed":
            #     logger.error(f"Test Plan Agent failed: {test_plan_run.last_error}")
            #     return False
            # with agents_client.runs.stream(thread_id=main_agents_thread.id, agent_id=planning_agent.id, event_handler=MyEventHandler()) as stream:
            #     stream.until_done()
            execute_agent(agents_client, main_agents_thread.id, planning_agent.id)

            # Get Test Plan Agent results
            test_plan_response = agents_client.messages.get_last_message_by_role(thread_id=main_agents_thread.id, role=MessageRole.AGENT)

            if not test_plan_response or not test_plan_response.text_messages:
                logger.error("No response from Test Plan Agent")
                return False

            test_plan_output = test_plan_response.text_messages[0].text.value

            logger.info("✅ Test Plan Agent completed successfully")

            # Step 5: Execute Testing Agent
            # logger.info("🧪 Step 3: Creating Testing Agent...")
            # testing_agent_id = get_testing_agent().create_agent(agents_client)
            # if not testing_agent_id:
            #     logger.error("Failed to create Testing Agent")
            #     return False

            logger.info("🧪 Step 3: Executing Testing Agent...")
            agents_client.messages.create(
                thread_id=main_agents_thread.id,
                role=MessageRole.USER,
                content=f"""
                You are the Testing Agent specialized in executing test plans and validating website functionality through automated browser testing using the Browser Automation tool.

                Your goal is to execute the comprehensive test plan for the website {url} using all available Browser Automation tool capabilities.

                **AUTONOMOUS OPERATION**: Execute all test steps automatically without pausing for user input. Focus on testing public, non-authenticated functionality only. Handle cookie consent, privacy dialogs, and popups automatically.

                **BROWSER AUTOMATION TOOL USAGE**: You have access to comprehensive browser automation capabilities including:
                - Navigation: `mcp_playwright_browser_navigate`, `mcp_playwright_browser_navigate_back`
                - DOM Interaction: `mcp_playwright_browser_click`, `mcp_playwright_browser_type`, `mcp_playwright_browser_select_option`
                - Evidence Collection: `mcp_playwright_browser_snapshot`, `mcp_playwright_browser_take_screenshot`, `mcp_playwright_browser_console_messages`, `mcp_playwright_browser_network_requests`
                - Advanced Actions: `mcp_playwright_browser_hover`, `mcp_playwright_browser_evaluate`, `mcp_playwright_browser_wait_for`
                - Browser Management: `mcp_playwright_browser_install`, `mcp_playwright_browser_resize`, `mcp_playwright_browser_tabs`

                **CRITICAL EVIDENCE REQUIREMENTS**: All artifacts MUST be collected using actual Browser Automation tool tools. Never fabricate or simulate artifacts - all data must come directly from real browser interactions.

                **INPUT - TEST PLAN:**
                {test_plan_output}

                **EXECUTION REQUIREMENTS:**
                1. **Parse Test Plan**: Extract test steps, selectors, assertions, and configuration from the test plan
                2. **Execute Browser Automation**: Use browser automation tools to perform all test actions systematically
                3. **Collect Evidence**: Capture screenshots, DOM snapshots, console logs, and network requests at key verification points
                4. **Validate Assertions**: Verify expected behaviors and document any deviations
                5. **Handle Failures**: Continue testing even if some steps fail, document failures and continue where possible
                6. **Performance Monitoring**: Collect performance metrics using browser APIs
                7. **Accessibility Testing**: Assess accessibility compliance using DOM snapshots and evaluation tools

                **MANDATORY EVIDENCE COLLECTION**:
                - Use `mcp_playwright_browser_snapshot` at every key step for DOM evidence
                - Use `mcp_playwright_browser_take_screenshot` for visual verification and failure analysis
                - Use `mcp_playwright_browser_console_messages` to capture JavaScript errors
                - Use `mcp_playwright_browser_network_requests` to monitor HTTP traffic
                - Use `mcp_playwright_browser_evaluate` for performance metrics and custom validations

                **OUTPUT REQUIREMENTS:**
                - Format your execution results using the structured format specified in your system prompt
                - Enclose results in <TEST_EXECUTION_RESULTS> tags
                - Include complete Browser Automation tool response details for every step
                - Document tool call IDs, inputs, outputs, and step results comprehensively
                - Provide Execution Summary, Test Environment details, Step Results, Performance Summary, and Recommendations
                - Include complete error context with actual browser automation tool responses

                Begin executing the test plan for {url} now using the Browser Automation tool. Ensure complete evidence collection and comprehensive result documentation.

                Navigate to {url}
                """,
            )

            # Execute Testing Agent
            # testing_run = agents_client.runs.create_and_process(thread_id=thread_id, agent_id=testing_agent_id)

            # logger.info(f"Testing Agent run status: {testing_run.status}")
            # if testing_run.status == "failed":
            #     logger.error(f"Testing Agent failed: {testing_run.last_error}")
            #     return False
            # with agents_client.runs.stream(thread_id=main_agents_thread.id, agent_id=test_execution_agent.id, event_handler=MyEventHandler()) as stream:
            #     stream.until_done()
            execute_agent(agents_client, main_agents_thread.id, test_execution_agent.id)

            # Get Testing Agent results
            testing_response = agents_client.messages.get_last_message_by_role(thread_id=main_agents_thread.id, role=MessageRole.AGENT)

            if not testing_response or not testing_response.text_messages:
                logger.error("No response from Testing Agent")
                return False

            testing_output = testing_response.text_messages[0].text.value

            logger.info("✅ Testing Agent completed successfully")

            # Write down all the outputs to files for review under output directory
            with open(output_dir / "test_plan_output.md", "w") as f:
                f.write(explorer_output)
                f.write(test_plan_output)
                f.write(testing_output)

            return True

    except Exception as e:
        logger.error(f"❌ Alternate workflow failed: {e}")
        traceback.print_exc()
        return False


def execute_agent(agents_client: AgentsClient, thread_id, agent_id):
    try:
        # Try streaming first
        with agents_client.runs.stream(thread_id=thread_id, agent_id=agent_id, event_handler=MyEventHandler()) as stream:
            stream.until_done()
    except Exception as e:
        logger.error(e)
        # Fallback to regular execution
        # run = agents_client.runs.create_and_process(thread_id=thread_id, agent_id=agent_id)


def main():
    """Main application entry point."""
    display_banner()

    # Create and initialize main agent
    logger.info("🔧 Initializing AI agents...")

    try:
        # Get URL input from user
        # url = get_user_url()
        # if url is None:
        #     logger.info("👋 Goodbye!")
        #     return
        url = "github.com"
        logger.info(f"🚀 Starting analysis of: {url}")
        logger.info("This may take a few minutes...\n")

        # Validate URL
        logger.info("✅ Validating URL...")
        is_valid, result = validate_url(url)
        if not is_valid:
            logger.info(f"❌ URL validation failed: {result}")
            return

        validated_url = result
        logger.info(f"✅ URL validated: {validated_url}")

        # Choose workflow type
        logger.info("🔀 Selecting workflow type...")
        logger.info("Using alternate testing workflow (sequential agent execution)")

        # Execute alternate workflow
        logger.info("🔍 Starting website analysis...")
        result = alternate_testing_workflow(validated_url)

        # Display results
        if result:
            logger.info("✅ Website Testing Completed Successfully!")
        else:
            logger.info("❌ Workflow failed to complete - no results returned")
            logger.info("Please check the logs for more information.")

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
