"""
Thin wrapper around Groq's OpenAI-compatible chat completion API.
Keeps the rest of the codebase provider-agnostic: if you ever switch
away from Groq, only this file needs to change.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from openai import OpenAI
from config import LLM_API_KEY, LLM_MODEL, LLM_BASE_URL

client = OpenAI(api_key=LLM_API_KEY, base_url=LLM_BASE_URL)


def call_llm(messages: list[dict], tools: list[dict] | None = None, force_tool: str | None = None):
    """
    Sends messages (+ optional tool definitions) to the model.
    force_tool: if given a tool name, forces the model to call that exact
    tool instead of letting it decide (useful when a heuristic already
    knows which tool applies, e.g. a service-related question).
    Returns the raw response message object, which may contain
    either plain text content or tool_calls to execute.
    """
    kwargs = {"model": LLM_MODEL, "messages": messages}
    if tools:
        kwargs["tools"] = tools
        if force_tool:
            kwargs["tool_choice"] = {"type": "function", "function": {"name": force_tool}}
        else:
            kwargs["tool_choice"] = "auto"

    response = client.chat.completions.create(**kwargs)
    return response.choices[0].message