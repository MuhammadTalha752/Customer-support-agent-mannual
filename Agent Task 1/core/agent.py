"""
The core agent loop: takes a user message + session id, loads history,
calls the LLM with tools, executes any tool the LLM picks, and returns
a final natural-language reply. app.py calls handle_message() directly.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json
import re
from core.llm import call_llm
from knowledge.tools import TOOL_DEFINITIONS, TOOL_REGISTRY
from core.conversation import get_history, add_message

SYSTEM_PROMPT = (
    "You are a customer support agent for AppInSnap, a software company. "
    "You have NO reliable knowledge of AppInSnap's services from your own training -- "
    "you MUST call search_services for ANY question about what the company does, offers, "
    "supports, or works on, even if you think you already know the answer. Never answer "
    "such questions from memory. "
    "When answering from search_services results, only state facts that are explicitly "
    "present in the returned context. Do not invent additional services, certifications, "
    "or capabilities that are not mentioned in the context, even if they sound plausible "
    "for a company like this. If the context doesn't fully answer the user's question, say "
    "what you do know and note that you don't have further detail on the rest. "
    "Use register_complaint when the user wants to file a NEW complaint. If they haven't given "
    "a user id, use their session id as the user_id. "
    "Use update_complaint_description when the user already has a complaint number (mentioned "
    "in this conversation or given directly) and wants to add more detail/description to it -- "
    "do NOT register a new complaint in this case, update the existing one instead. "
    "Use check_complaint_status when the user gives a complaint number and wants its status. "
    "The check_complaint_status result includes complaint_number, status, description, and "
    "created_at -- ALWAYS include the status clearly in your reply (e.g. 'Status: Open'), "
    "not just the description. Present the description plainly, without special labeling."
    "For update_complaint_description, the result includes an 'updated_description' with "
    "'Original complaint:' and 'Added detail:' labels already separated onto their own lines -- "
    "keep that structure exactly as given, don't merge it into one paragraph, since this is meant "
    "to clearly show the user what was there before versus what they just added."
)

# Safety net: if the message looks like a service/company question, force the
# LLM to call search_services rather than trusting tool_choice="auto" to catch it.
_SERVICE_KEYWORDS = re.compile(
    r"\b(service|offer|provide|do you|does app\s*in\s*snap|what.*(do|does)|"
    r"fintech|erp|healthcare|logistics|e-?commerce|integration|industr|"
    r"help with|work with|specializ|capab)\b",
    re.IGNORECASE,
)

_BROAD_KEYWORDS = re.compile(
    r"\b(all|everything|every service|full list|complete list|entire|"
    r"list.*services|list.*offer)\b",
    re.IGNORECASE,
)


def _looks_like_service_question(message: str) -> bool:
    return bool(_SERVICE_KEYWORDS.search(message))


def _looks_like_broad_question(message: str) -> bool:
    return bool(_BROAD_KEYWORDS.search(message))


def handle_message(session_id: str, user_id: str, message: str) -> dict:
    """
    Processes one user message end to end.
    Returns {"reply": str, "tool_used": str | None}.
    """
    history = get_history(session_id)

    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + history + [
        {"role": "user", "content": message}
    ]

    force_search = _looks_like_service_question(message)
    reply = call_llm(messages, tools=TOOL_DEFINITIONS, force_tool="search_services" if force_search else None)
    tool_used = None

    if reply.tool_calls:
        messages.append(reply)
        for tool_call in reply.tool_calls:
            fn_name = tool_call.function.name
            fn_args = json.loads(tool_call.function.arguments)

            # fall back to the real user_id if the LLM didn't supply one
            if fn_name == "register_complaint" and not fn_args.get("user_id"):
                fn_args["user_id"] = user_id

            # override with broad=True based on the user's actual message,
            # not the LLM's possibly-rephrased tool query
            if fn_name == "search_services":
                fn_args["broad"] = _looks_like_broad_question(message)

            result = TOOL_REGISTRY[fn_name](**fn_args)
            tool_used = fn_name

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result),
            })

        final = call_llm(messages)
        reply_text = final.content
    else:
        reply_text = reply.content

    # persist this turn to session history
    add_message(session_id, "user", message)
    add_message(session_id, "assistant", reply_text)

    return {"reply": reply_text, "tool_used": tool_used}