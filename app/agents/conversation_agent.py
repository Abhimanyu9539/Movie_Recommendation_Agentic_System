import json
from typing import Any
from app.llm.client import get_llm
from app.logger import get_logger

logger = get_logger(__name__)
llm = get_llm()

LIST_FIELDS = ("genres", "excluded_genres", "favorite_movies", "disliked_movies")
SCALAR_FIELDS = ("mood", "pacing", "max_duration")


def build_extraction_prompt(user_input, current_preferences):
    return f"""
You extract movie preference information from user input.

Current preference memory:
{current_preferences}

User message:
"{user_input}"

Extract only the fields mentioned by the user.
Do not infer or guess missing details.
If the message is only greeting/small talk (for example: hi, hello, thanks), return empty JSON.

Return JSON with these keys if present:
- genres
- excluded_genres
- mood
- pacing
- favorite_movies
- disliked_movies
- max_duration
- reset_preferences
- genres_remove
- excluded_genres_remove
- favorite_movies_remove
- disliked_movies_remove

Rules for deletion/removal:
- If user asks to clear/remove all previous preferences, return:
  {{"reset_preferences": true}}
- If user asks to remove specific items from a list field, use "<field>_remove".
  Example: {{"genres_remove": ["horror"]}}
- If user asks to remove a scalar field value (for example mood or max_duration), return that field as null.

If nothing is mentioned, return empty JSON.
Return ONLY valid JSON. No markdown, no explanation.

Example:
{{
  "genres": ["thriller"],
  "max_duration": 120
}}
"""


def _unique_merge(existing: list[Any], incoming: list[Any]) -> list[Any]:
    merged = []
    for value in [*existing, *incoming]:
        if value not in merged:
            merged.append(value)
    return merged


def _parse_json_payload(raw_content: str) -> dict[str, Any]:
    content = (raw_content or "").strip()
    if content.startswith("```"):
        lines = content.splitlines()
        if lines:
            lines = lines[1:]
        if lines and lines[-1].strip().startswith("```"):
            lines = lines[:-1]
        content = "\n".join(lines).strip()

    parsed = json.loads(content)
    return parsed if isinstance(parsed, dict) else {}


def merge_preferences(memory: dict[str, Any], updates: dict[str, Any]) -> dict[str, Any]:
    merged_memory = dict(memory or {})

    if updates.get("reset_preferences") is True:
        merged_memory = {}

    for field in LIST_FIELDS:
        remove_key = f"{field}_remove"
        remove_values = updates.get(remove_key)
        if isinstance(remove_values, list):
            existing_values = merged_memory.get(field, [])
            if isinstance(existing_values, list):
                merged_memory[field] = [item for item in existing_values if item not in remove_values]
                if not merged_memory[field]:
                    merged_memory.pop(field, None)

    for field in LIST_FIELDS:
        if field not in updates:
            continue
        value = updates[field]
        if value is None:
            merged_memory.pop(field, None)
            continue
        if isinstance(value, list):
            existing = merged_memory.get(field, [])
            if not isinstance(existing, list):
                existing = []
            merged_memory[field] = _unique_merge(existing, value)

    for field in SCALAR_FIELDS:
        if field not in updates:
            continue
        value = updates[field]
        if value is None:
            merged_memory.pop(field, None)
        else:
            merged_memory[field] = value

    return merged_memory


def conversation_agent(state):
    """
    Extract preferences from user input and update memory.
    """
    user_input = state["user_input"]
    preferences = state.get("preferences", {})

    prompt = build_extraction_prompt(user_input, preferences)

    logger.info("Running conversation agent extraction")

    response = llm.invoke(prompt)

    try:
        updates = _parse_json_payload(response.content)
    except Exception:
        logger.warning("Failed to parse LLM JSON output")
        updates = {}

    updated_memory = merge_preferences(preferences, updates)

    state["preferences"] = updated_memory

    logger.info("Updated preferences: %s", updated_memory)

    return state
