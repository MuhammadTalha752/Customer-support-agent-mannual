"""
Tools the agent can call. Each tool is a plain Python function plus a
JSON-schema entry (TOOL_DEFINITIONS) describing it to the LLM.
Keep tool functions thin: they call rag.py / database.py and return
plain dicts -- no LLM logic lives in here.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.database import (
    create_complaint,
    get_complaint_by_number,
    update_complaint_status,
    append_complaint_description,
)
from knowledge.rag import retrieve_answer, format_context_for_llm


def search_services(query: str, broad: bool = False) -> dict:
    """Answer a question about AppInSnap's services using the knowledge base.
    broad=True widens retrieval to cover more of the knowledge base at once,
    used for "list everything" style questions."""
    top_k = 15 if broad else 3
    results = retrieve_answer(query, top_k=top_k)
    return {
        "found": len(results) > 0,
        "context": format_context_for_llm(results),
    }


def register_complaint(user_id: str, description: str) -> dict:
    """File a new complaint and return its complaint number."""
    complaint = create_complaint(user_id=user_id, description=description)
    return {
        "complaint_number": complaint.complaint_number,
        "status": complaint.status,
        "message": f"Complaint registered successfully. Your complaint number is {complaint.complaint_number}.",
    }


def _format_complaint_description(raw_description: str) -> str:
    """Splits a complaint's stored description into the original text and
    any appended updates, and formats them with clear labels."""
    parts = raw_description.split("\n\n[Update ")
    original = parts[0].strip()

    lines = [f"Original complaint: {original}"]
    for i, part in enumerate(parts[1:], start=1):
        # part looks like: "2026-08-17 06:43 UTC]: Server errors."
        timestamp, _, detail = part.partition("]:")
        lines.append(f"Added detail {i} ({timestamp.strip()}): {detail.strip()}")

    return "\n".join(lines)


def check_complaint_status(complaint_number: str) -> dict:
    """Look up the current status of an existing complaint by its number."""
    complaint = get_complaint_by_number(complaint_number)
    if not complaint:
        return {
            "found": False,
            "message": f"No complaint found with number {complaint_number}.",
        }
    return {
        "found": True,
        "complaint_number": complaint.complaint_number,
        "status": complaint.status,
        "description": complaint.description,  # plain, as stored
        "created_at": str(complaint.created_at),
    }


def update_complaint_description(complaint_number: str, additional_details: str) -> dict:
    """Add more detail to an EXISTING complaint instead of creating a new one."""
    complaint = append_complaint_description(complaint_number, additional_details)
    if not complaint:
        return {
            "found": False,
            "message": f"No complaint found with number {complaint_number}.",
        }
    return {
        "found": True,
        "complaint_number": complaint.complaint_number,
        # labeled/split format -- only shown right after an update, to make
        # clear what was original vs just added
        "updated_description": _format_complaint_description(complaint.description),
        "message": f"Added your additional details to complaint {complaint_number}.",
    }


# Maps tool name -> actual Python function, used by agent.py to execute calls
TOOL_REGISTRY = {
    "search_services": search_services,
    "register_complaint": register_complaint,
    "check_complaint_status": check_complaint_status,
    "update_complaint_description": update_complaint_description,
}

# JSON schema definitions sent to the LLM so it knows what tools exist
TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "search_services",
            "description": "Search AppInSnap's service knowledge base to answer questions about what services they offer, industries served, etc.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "The user's question about services"}
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "register_complaint",
            "description": "File a new customer complaint and generate a complaint number for tracking.",
            "parameters": {
                "type": "object",
                "properties": {
                    "user_id": {"type": "string", "description": "Identifier for the user filing the complaint"},
                    "description": {"type": "string", "description": "What the complaint is about"},
                },
                "required": ["user_id", "description"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "check_complaint_status",
            "description": "Check the current status of an existing complaint using its complaint number.",
            "parameters": {
                "type": "object",
                "properties": {
                    "complaint_number": {"type": "string", "description": "The complaint number, e.g. SNP-123456"}
                },
                "required": ["complaint_number"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "update_complaint_description",
            "description": "Add more detail/additional information to an EXISTING complaint. Use this when the user already has a complaint number and wants to add more description to it, instead of registering a brand new complaint.",
            "parameters": {
                "type": "object",
                "properties": {
                    "complaint_number": {"type": "string", "description": "The existing complaint number, e.g. SNP-123456"},
                    "additional_details": {"type": "string", "description": "The extra information the user wants to add"},
                },
                "required": ["complaint_number", "additional_details"],
            },
        },
    },
]