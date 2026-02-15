from app.llm.client import get_llm
from app.logger import get_logger

logger = get_logger(__name__)
llm = get_llm()


def _extract_movie_fields(movie):
    """
    Support both dict movie records and LangChain Document objects.
    """
    if isinstance(movie, dict):
        title = movie.get("title", "")
        year = movie.get("year", "")
        genres = movie.get("genres", [])
        content = movie.get("content", "")
        return title, year, genres, content

    metadata = getattr(movie, "metadata", {}) or {}
    title = metadata.get("title", "")
    year = metadata.get("year", "")
    genres = metadata.get("genres", [])
    content = getattr(movie, "page_content", "") or ""
    return title, year, genres, content


def build_movie_context(retrieved_movies):
    """
    Convert retrieved movie docs into prompt context.
    """
    context_blocks = []

    for movie in retrieved_movies:
        title, year, genres, content = _extract_movie_fields(movie)
        if not isinstance(genres, list):
            genres = [str(genres)] if genres else []

        block = f"""
Title: {title}
Year: {year}
Genres: {", ".join(str(g) for g in genres)}
Details:
{content}
"""
        context_blocks.append(block)

    return "\n".join(context_blocks)


def build_prompt(preferences, retrieved_movies):
    movie_context = build_movie_context(retrieved_movies)

    return f"""
You are a movie recommendation assistant.

User preferences:
{preferences}

Using ONLY the movie information below, recommend 5 movies.

Each recommendation must include:
- Title
- Year
- Genres
- A short explanation referencing the movie details and user preferences.

Movie knowledge base:
{movie_context}
"""


def generate_recommendations(preferences, retrieved_movies):
    if not retrieved_movies:
        return "Sorry, I couldn't find suitable movies."

    prompt = build_prompt(preferences, retrieved_movies)

    logger.info("Generating recommendations using LLM")

    response = llm.invoke(prompt)

    return response.content
