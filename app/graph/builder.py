from langgraph.graph import StateGraph, START, END

from app.graph.state import AgentState
from app.agents.conversation_agent import conversation_agent
from app.agents.planner_agent import planner_agent
from app.agents.recommendation_agent import generate_recommendations
from app.rag.retriever import retrieve_movies

def retriever_node(state: AgentState):
    profile = state.get("preferences", {})

    movies = retrieve_movies(profile, k=5)

    state["retrieved_movies"] = movies
    return state

def recommendation_node(state: AgentState):
    preferences = state.get("preferences", {})
    retrieved_movies = state.get("retrieved_movies", [])

    output = generate_recommendations(preferences, retrieved_movies)

    state["response"] = output
    return state

def planner_router(state: AgentState):
    return state["action"]

def build_graph():
    builder = StateGraph(AgentState)

    builder.add_node("conversation", conversation_agent)
    builder.add_node("planner", planner_agent)
    builder.add_node("retriever", retriever_node)
    builder.add_node("recommendation", recommendation_node)

    builder.add_edge(START, "conversation")
    builder.add_edge("conversation", "planner")

    builder.add_conditional_edges(
        "planner",
        planner_router,
        {
            "ask": END,
            "chat": END,
            "recommend": "retriever",
        },
    )

    builder.add_edge("retriever", "recommendation")
    builder.add_edge("recommendation", END)

    return builder.compile()
