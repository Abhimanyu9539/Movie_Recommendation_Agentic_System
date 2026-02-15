from app.rag.vector_store import load_vector_store
from app.logger import get_logger

logger = get_logger(__name__)


def _to_int(value, default=None):
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _normalize_str_list(values):
    if not isinstance(values, list):
        return []
    return [str(v).strip().lower() for v in values if v is not None and str(v).strip()]


def _validate_profile(profile):
    if not isinstance(profile, dict):
        raise ValueError("profile must be a dictionary")
    return profile


def _validate_k(k):
    k = _to_int(k)
    if k is None or k <= 0:
        raise ValueError("k must be a positive integer")
    return k



# Basic Retriever (for testing / generic retrieval)
def get_retriever(k=5, search_type="mmr"):
    """
    Create and return a LangChain retriever from the persisted vector store.
    """
    k = _validate_k(k)
    logger.info(f"Creating retriever with search_type={search_type} and k={k}")

    db = load_vector_store()

    retriever = db.as_retriever(
        search_type=search_type,
        search_kwargs={"k": k},
    )

    logger.info("Retriever created successfully")
    return retriever



# AGENTIC RETRIEVER (uses preference memory)

def build_query(profile: dict) -> str:
    """
    Convert preference memory into a semantic retrieval query.
    """
    profile = _validate_profile(profile)
    parts = []

    genres = _normalize_str_list(profile.get("genres"))
    if genres:
        parts.append(" ".join(genres))

    if profile.get("mood"):
        parts.append(str(profile["mood"]).strip())

    if profile.get("pacing"):
        parts.append(str(profile["pacing"]).strip())

    favorite_movies = _normalize_str_list(profile.get("favorite_movies"))
    if favorite_movies:
        parts.append("similar to " + " ".join(favorite_movies))

    query = " ".join(parts) if parts else "good movies"

    logger.info(f"Generated retrieval query: {query}")
    return query


def passes_filters(metadata: dict, profile: dict) -> bool:
    """
    Apply metadata filtering using preference constraints.
    """
    excluded = set(_normalize_str_list(profile.get("excluded_genres")))
    movie_genres = set(_normalize_str_list(metadata.get("genres")))
    if excluded:
        if excluded.intersection(movie_genres):
            return False

    max_duration = _to_int(profile.get("max_duration"))
    if max_duration is not None:
        duration = _to_int(metadata.get("duration"))
        if duration is not None and duration > max_duration:
            return False

    return True


def retrieve_movies(profile: dict, k: int = 5, top_k: int = 20):
    profile = _validate_profile(profile)

    logger.info("Running preference-aware retrieval")

    query = build_query(profile)

    # use existing retriever helper
    try:
        retriever = get_retriever(search_type="mmr", k=top_k)
        docs = retriever.invoke(query)
    except Exception as exc:
        logger.exception(f"Retriever invoke failed: {exc}")
        return []

    logger.info(f"Retrieved {len(docs)} candidate documents")

    filtered = []
    seen = set()

    for d in docs:
        if passes_filters(d.metadata, profile):
            key = (d.metadata.get("title"), d.metadata.get("year"))
            if key in seen:
                continue
            seen.add(key)
            filtered.append(d)

    logger.info(f"Filtered results count: {len(filtered)}")

    return filtered[:k]


def format_results(docs):
    """
    Convert LangChain Documents into structured movie objects.
    """
    results = []

    for d in docs:
        results.append({
            "title": d.metadata.get("title", ""),
            "year": d.metadata.get("year"),
            "genres": d.metadata.get("genres", []),
            "content": d.page_content or "",
        })

    return results


def get_recommendations(profile: dict, k: int = 5):
    """
    Main entrypoint used by the Recommendation Agent.
    """
    docs = retrieve_movies(profile, k)
    return format_results(docs)

if __name__ == "__main__":
    logger.info("Running agentic retrieval test")

    profile = {
        "genres": ["thriller", "science fiction"],
        "excluded_genres": ["horror"],
        "languages": [],
        "era": None,
        "mood": "psychological",
        "pacing": None,
        "favorite_movies": ["Inception", "Gravity"],
        "disliked_movies": [],
        "max_duration": 120,
    }

    results = get_recommendations(profile, k=5)

    logger.info(f"Retrieved {len(results)} recommendations")

    for r in results:
        print("Title:", r["title"])
        print("Year:", r["year"])
        print("Genres:", r["genres"])
        print("-" * 40)


