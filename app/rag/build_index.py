from app.rag.ingest import build_documents
from app.rag.vector_store import create_vector_store
from app.logger import get_logger

DATA_PATH = "data/raw/imdb_top_1000.csv"
logger = get_logger(__name__)


def main():
    logger.info(f"Starting index build from {DATA_PATH}")
    docs = build_documents(DATA_PATH)
    logger.info(f"Sending {len(docs)} documents to vector store builder")
    create_vector_store(docs)
    logger.info("Chroma index created.")


if __name__ == "__main__":
    main()

