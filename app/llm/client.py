"""Centralized LangChain model/embedding client factory."""
import os
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain.embeddings import init_embeddings
from app.logger import get_logger

load_dotenv()
logger = get_logger(__name__)

DEFAULT_LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openai")
DEFAULT_LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")
DEFAULT_EMBEDDING_PROVIDER = os.getenv("EMBEDDING_PROVIDER", DEFAULT_LLM_PROVIDER)
DEFAULT_EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")


def get_llm(model=None, provider=None, **kwargs):
    """Return a LangChain chat model via the provider + model initializer."""
    use_model = model or DEFAULT_LLM_MODEL
    use_provider = provider or DEFAULT_LLM_PROVIDER

    logger.debug("Initializing LLM provider=%s model=%s", use_provider, use_model)
    return init_chat_model(
        use_model,
        model_provider=use_provider,
        **kwargs,
    )


def get_embeddings(model=None, provider=None, **kwargs):
    """Return a LangChain embeddings client via the provider + model initializer."""
    use_model = model or DEFAULT_EMBEDDING_MODEL
    use_provider = provider or DEFAULT_EMBEDDING_PROVIDER

    logger.debug("Initializing embeddings provider=%s model=%s", use_provider, use_model)
    return init_embeddings(
        use_model,
        provider=use_provider,
        **kwargs,
    )
