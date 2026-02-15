import pandas as pd
from langchain_core.documents import Document
from app.logger import get_logger

logger = get_logger(__name__)


def derive_era(year):
    try:
        year = int(year)
    except Exception:
        logger.debug(f"Could not parse release year '{year}'; marking era as unknown.")
        return "unknown"

    if year < 1980:
        return "classic"
    if year < 2000:
        return "1990s"
    return "modern"


def parse_runtime(runtime):
    try:
        return int(runtime.split()[0])
    except Exception:
        logger.debug(f"Could not parse runtime '{runtime}'.")
        return None


def parse_genres(genre_str):
    if not isinstance(genre_str, str):
        logger.debug(f"Genre value is not a string: {genre_str}")
        return []
    return [g.strip().lower() for g in genre_str.split(",")]


def build_documents(csv_path):
    logger.info(f"Loading movie data from {csv_path}")
    df = pd.read_csv(csv_path)
    logger.info(f"Loaded {len(df)} rows from source CSV")
    docs = []

    for _, row in df.iterrows():

        runtime = parse_runtime(row["Runtime"])
        genres = parse_genres(row["Genre"])
        era = derive_era(row["Released_Year"])

        content = f"""
                Title: {row['Series_Title']}
                Year: {row['Released_Year']}
                Genres: {row['Genre']}
                Runtime: {row['Runtime']}
                Director: {row['Director']}
                Cast: {row['Star1']}, {row['Star2']}, {row['Star3']}, {row['Star4']}
                IMDB Rating: {row['IMDB_Rating']}
                Plot: {row['Overview']}
                """

        metadata = {
            "title": row["Series_Title"],
            "year": row["Released_Year"],
            "genres": genres,
            "duration": runtime,
            "director": row["Director"],
            "era": era,
            "rating": row["IMDB_Rating"],
        }

        docs.append(Document(page_content=content, metadata=metadata))

    logger.info(f"Built {len(docs)} documents for embedding")
    return docs



if __name__ == "__main__":
    documents = build_documents("data/raw/imdb_top_1000.csv")
    print(f"Built {len(documents)} documents.")
    print(documents[0])

