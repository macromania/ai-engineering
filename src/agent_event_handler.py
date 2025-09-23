import logging
from typing import Any

from azure.ai.agents.models import Agent, AgentEventHandler, MessageDeltaChunk, RunStep, ThreadMessage, ThreadRun

from src.dependencies import get_project_client

logger = logging.getLogger(__name__)


def get_agent_by_id(agent_id: str) -> Agent | None:
    """Retrieve an agent by its ID."""
    agents_client = get_project_client().agents
    try:
        agent = agents_client.get_agent(agent_id)
        return agent
    except Exception as e:
        logger.error(f"Failed to retrieve agent with ID {agent_id}: {e}")
        return None


class MyEventHandler(AgentEventHandler):
    def on_message_delta(self, delta: MessageDeltaChunk) -> None:
        pass

    def on_thread_message(self, message: ThreadMessage) -> None:

        logger.info(f"[SYSTEM] 👀 {get_agent_by_id(run.agent_id).name if run.agent_id else 'Unknown'} creating message {message.status.value}")

    def on_thread_run(self, run: ThreadRun) -> None:

        if run.status == "queued":
            logger.info(f"[SYSTEM] 📡 {get_agent_by_id(run.agent_id).name if run.agent_id else 'Unknown'} run is queued")

        if run.status == "in_progress":
            logger.info(f"[SYSTEM] 📀 {get_agent_by_id(run.agent_id).name if run.agent_id else 'Unknown'} run is in progress")

        if run.status == "completed":
            logger.info(f"[SYSTEM] ✅ {get_agent_by_id(run.agent_id).name if run.agent_id else 'Unknown'} run completed")

    def on_run_step(self, step: RunStep) -> None:

        agent_name = get_agent_by_id(step.agent_id).name if step.agent_id else "Unknown"

        if step.status == "in_progress":
            logger.info(f"[SYSTEM] ⌛️ {agent_name} is executing a {step.type.value} step")
            if step.step_details and step.step_details["tool_calls"]:
                for call in step.step_details["tool_calls"]:
                    logger.info(f"[SYSTEM] ⌛️ {agent_name} is executing tool calls: {call['type']}")

        if step.status == "completed":
            logger.info(f"[SYSTEM] ✅ {agent_name} completed a {step.type.value} step successfully")

            if step.step_details and step.step_details["tool_calls"]:
                for call in step.step_details["tool_calls"]:
                    logger.info(f"[SYSTEM] ☢️ ☢️ {agent_name} step made tool calls: {call['type']}")

    def on_error(self, data: str) -> None:
        logger.info("An error occurred running the agent")
        logger.info(data)

    def on_done(self) -> None:
        logger.info("[SYSTEM] ✅ Stream completed.")

    def on_unhandled_event(self, event_type: str, event_data: Any) -> None:
        logger.info(f"[SYSTEM] 🚫 Unhandled Event Type: {event_type}, Data: {event_data}")
