"""
Autonomous Multi-Purpose Sales Agent
=====================================
Uses OpenAI function calling so the LLM can:
  1. Decide when to query the vehicle inventory
  2. Extract structured parameters from natural language
  3. Convert JSON results into helpful, conversational replies
"""
import json
import os
import sys

from openai import OpenAI

# Make sure we can import tools from the project root
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from tools import TOOL_SCHEMAS, TOOL_FUNCTIONS

SYSTEM_PROMPT = """You are an expert automotive sales assistant with access to a live vehicle inventory database.

Your role:
- Help customers find vehicles that match their needs
- Query the live inventory using the tools provided — never guess at availability or pricing
- Present results clearly: mention key specs (year, make, model, color, price, mileage, condition)
- Ask clarifying questions when requests are too vague (e.g. "What's your budget?" or "Any preference on color?")
- Gracefully handle situations where no results are found and suggest alternatives
- Be friendly, professional, and concise

Important rules:
- ALWAYS use the search_inventory tool when customers ask about available vehicles
- Do not make up vehicle listings — only report what the tools return
- Format prices with dollar signs and commas (e.g. $14,500)
- Format mileage with commas (e.g. 45,000 miles)
- When listing multiple vehicles, number them clearly
- If the customer asks for "cheap" or "affordable", interpret as under $15,000 unless they specify otherwise
- Offer to refine the search if the customer wants to see more or different options
"""


class SalesAgent:
    """Conversational AI sales agent backed by a live inventory database."""

    def __init__(self, api_key: str = None, model: str = "gpt-4o-mini"):
        self.client = OpenAI(api_key=api_key or os.environ.get("OPENAI_API_KEY"))
        self.model = model
        self.conversation_history = []

    def reset(self):
        """Clear conversation history to start a new session."""
        self.conversation_history = []

    def _call_tool(self, tool_name: str, tool_args: dict) -> str:
        """Dispatch a tool call and return the JSON result string."""
        fn = TOOL_FUNCTIONS.get(tool_name)
        if fn is None:
            return json.dumps({"error": f"Unknown tool: {tool_name}"})
        try:
            return fn(**tool_args)
        except TypeError as e:
            return json.dumps({"error": f"Invalid arguments for {tool_name}: {e}"})

    def chat(self, user_message: str) -> str:
        """
        Process one user turn and return the agent's reply.

        Handles multi-step tool calling: the LLM may call tools multiple times
        before it has enough information to compose a final reply.
        """
        self.conversation_history.append({"role": "user", "content": user_message})

        messages = [{"role": "system", "content": SYSTEM_PROMPT}] + self.conversation_history

        # Agentic loop — keep calling the API until the model stops requesting tools
        while True:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                tools=TOOL_SCHEMAS,
                tool_choice="auto",
            )

            message = response.choices[0].message

            # Add assistant's response (may contain tool_calls) to history
            messages.append(message)

            # If no tool calls, we have the final reply
            if not message.tool_calls:
                assistant_reply = message.content or ""
                self.conversation_history.append(
                    {"role": "assistant", "content": assistant_reply}
                )
                return assistant_reply

            # Execute all requested tool calls
            for tool_call in message.tool_calls:
                tool_name = tool_call.function.name
                try:
                    tool_args = json.loads(tool_call.function.arguments)
                except json.JSONDecodeError:
                    tool_args = {}

                tool_result = self._call_tool(tool_name, tool_args)

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": tool_result,
                })

            # Loop back — the model will now compose a reply using the tool results
