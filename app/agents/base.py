import json
import logging
from pathlib import Path
from typing import Any

import anthropic

from app.core.config import settings

logger = logging.getLogger(__name__)

AGENTS_DIR = Path(__file__).resolve().parent.parent.parent / "sanction-screening" / "agents"
RESOURCES_DIR = Path(__file__).resolve().parent.parent.parent / "sanction-screening" / "resources"


def load_prompt(filename: str) -> str:
    """Load a markdown agent prompt file."""
    path = AGENTS_DIR / filename
    return path.read_text(encoding="utf-8")


def load_resource(filename: str) -> str:
    """Load a markdown resource file."""
    path = RESOURCES_DIR / filename
    return path.read_text(encoding="utf-8")


class BaseAgent:
    """Base class for all screening agents that call Claude API."""

    agent_prompt_file: str = ""
    resource_files: list[str] = []
    model: str = ""

    def __init__(self):
        self.client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)
        self._system_prompt: str | None = None

    @property
    def system_prompt(self) -> str:
        if self._system_prompt is None:
            parts = [load_prompt(self.agent_prompt_file)]
            for rf in self.resource_files:
                parts.append(f"\n\n---\n\n# Reference: {rf}\n\n{load_resource(rf)}")
            self._system_prompt = "\n".join(parts)
        return self._system_prompt

    def get_tools(self) -> list[dict[str, Any]]:
        """Override in subclasses to provide tool definitions."""
        return []

    async def run(self, user_message: str, tools_handler=None) -> str:
        """Run the agent with a user message. Returns the final text response.

        If tools are defined and tools_handler is provided, executes an agentic
        loop processing tool calls until the model produces a final text response.
        """
        messages = [{"role": "user", "content": user_message}]
        tools = self.get_tools()
        total_input_tokens = 0
        total_output_tokens = 0

        while True:
            kwargs: dict[str, Any] = {
                "model": self.model,
                "max_tokens": 8192,
                "system": self.system_prompt,
                "messages": messages,
            }
            if tools:
                kwargs["tools"] = tools

            response = await self.client.messages.create(**kwargs)
            total_input_tokens += response.usage.input_tokens
            total_output_tokens += response.usage.output_tokens

            # If no tool use or no handler, extract text and return
            if response.stop_reason != "tool_use" or not tools_handler:
                text_parts = [
                    block.text for block in response.content if block.type == "text"
                ]
                return json.dumps({
                    "text": "\n".join(text_parts),
                    "input_tokens": total_input_tokens,
                    "output_tokens": total_output_tokens,
                })

            # Process tool calls
            messages.append({"role": "assistant", "content": response.content})
            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    logger.info("Tool call: %s(%s)", block.name, block.id)
                    result = await tools_handler(block.name, block.input)
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": json.dumps(result) if isinstance(result, (dict, list)) else str(result),
                    })
            messages.append({"role": "user", "content": tool_results})
