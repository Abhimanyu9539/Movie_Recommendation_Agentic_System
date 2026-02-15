from app.llm.client import get_llm
from app.logger import get_logger

logger = get_logger(__name__)
llm = get_llm()


def build_intent_prompt(user_input, preferences):
    return f"""
You are an intent classifier for a movie assistant.

Latest user message:
"{user_input}"

Known user preferences:
{preferences}

Classify the message intent:
- CHAT: greeting, small talk, casual conversation, or general non-request discussion.
- RECOMMENDATION_REQUEST: user is asking what to watch, asking for suggestions, or asking for recommendations now.

Return ONLY one word:
CHAT
RECOMMENDATION_REQUEST
"""


def build_planner_prompt(user_input, preferences):
    return f"""
You are a planning agent for a movie recommendation chatbot.

Latest user message:
"{user_input}"

User preference memory:
{preferences}

Decide whether:
- ASK a clarifying question
- RECOMMEND movies

Rules:
1) ASK if important fields are missing like:
- genres
- mood
- favorite_movies
2) RECOMMEND if enough information exists.

Return ONLY one word:
ASK
RECOMMEND
"""


def build_question_prompt(preferences):
    return f"""
You are a movie assistant asking a follow-up question.

User preferences:
{preferences}

Ask ONE short question to better understand the user's movie taste.
Do not recommend movies.
"""


def build_chat_prompt(user_input, preferences):
    return f"""
You are a friendly movie assistant.

User message:
"{user_input}"

Known user preferences:
{preferences}

Respond naturally in 1-2 sentences.
If appropriate, gently invite the user to share movie tastes (genre, mood, or favorites).
Do not recommend movies yet.
"""


def _has_enough_preferences(preferences):
    core_fields = ["genres", "mood", "favorite_movies"]
    score = 0

    for field in core_fields:
        value = preferences.get(field)
        if isinstance(value, list) and value:
            score += 1
        elif value:
            score += 1

    return score >= 2


def planner_agent(state):
    user_input = state.get("user_input", "")
    preferences = state.get("preferences", {})

    logger.info("Running planner agent")

    intent_prompt = build_intent_prompt(user_input, preferences)
    intent = llm.invoke(intent_prompt).content.strip().upper()

    if "CHAT" in intent:
        logger.info("Intent classified as CHAT")
        chat_prompt = build_chat_prompt(user_input, preferences)
        response = llm.invoke(chat_prompt).content
        state["action"] = "chat"
        state["response"] = response
        return state

    logger.info("Intent classified as RECOMMENDATION_REQUEST")

    decision_prompt = build_planner_prompt(user_input, preferences)
    decision = llm.invoke(decision_prompt).content.strip().upper()

    if "ASK" in decision or not _has_enough_preferences(preferences):
        logger.info("Planner decided to ASK")

        question_prompt = build_question_prompt(preferences)
        question = llm.invoke(question_prompt).content

        state["action"] = "ask"
        state["clarification_question"] = question

    else:
        logger.info("Planner decided to RECOMMEND")
        state["action"] = "recommend"

    return state
