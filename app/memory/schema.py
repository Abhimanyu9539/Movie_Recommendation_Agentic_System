from typing import TypedDict, List, Optional


class PreferenceProfile(TypedDict):
    genres: List[str]
    excluded_genres: List[str]

    languages: List[str]
    era: Optional[str]

    mood: Optional[str]
    pacing: Optional[str]

    favorite_movies: List[str]
    disliked_movies: List[str]

    max_duration: Optional[int]


def default_profile() -> PreferenceProfile:
    return {
        "genres": [],
        "excluded_genres": [],
        "languages": [],
        "era": None,
        "mood": None,
        "pacing": None,
        "favorite_movies": [],
        "disliked_movies": [],
        "max_duration": None,
    }
