from typing import TypedDict, List, Dict, Optional


class AgentState(TypedDict):
    # user interaction
    user_input: str
    chat_history: List[Dict]

    # extracted preference memory (session memory)
    preferences: Dict
    constraints: Dict

    # planner output
    action: str
    clarification_question: Optional[str]

    # retrieval
    retrieved_movies: List[Dict]

    # recommendation output
    response: Optional[str]
    recommendations: List[Dict]

    # feedback
    last_feedback: Optional[str]
