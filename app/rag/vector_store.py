from langchain_chroma.vectorstores import Chroma
from app.llm.client import get_embeddings
from app.logger import get_logger

logger = get_logger(__name__)

PERSIST_DIR = "data/chroma_db"


def create_vector_store(documents):
    """
    Create a Chroma vector store from a list of documents.

    This function creates a Chroma vector store from a list of documents, uses the
    shared embeddings client to create the vector store, and persists the vector
    store to disk in the directory specified by PERSIST_DIR.

    :param documents: The list of documents to create the vector store from.
    :type documents: List[Document]
    :return: The created Chroma vector store.
    :rtype: Chroma
    """
    logger.info(f"Creating Chroma vector store with {len(documents)} documents")
    logger.info(f"Persisting vector store to {PERSIST_DIR}")
    embeddings = get_embeddings()

    vectordb = Chroma.from_documents(
        documents=documents,
        embedding=embeddings,
        persist_directory=PERSIST_DIR,
    )

    logger.info("Chroma vector store created successfully")
    return vectordb


def load_vector_store():
    """
    Load a persisted Chroma vector store from disk.

    This function loads a persisted Chroma vector store from disk in the directory
    specified by PERSIST_DIR, and returns the loaded vector store.

    :return: The loaded Chroma vector store.
    :rtype: Chroma
    """
    logger.info(f"Loading Chroma vector store from {PERSIST_DIR}")
    embeddings = get_embeddings()

    db = Chroma(
        persist_directory=PERSIST_DIR,
        embedding_function=embeddings,
    )
    logger.info("Chroma vector store loaded successfully")
    return db

