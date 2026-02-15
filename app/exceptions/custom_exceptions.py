"""Custom exceptions used throughout the app."""
from .base import AppError


class ConfigurationError(AppError):
    pass


class DataLoadError(AppError):
    pass


class RecommendationError(AppError):
    pass


class LLMError(AppError):
    pass


class MemoryStoreError(AppError):
    pass


class ValidationError(AppError):
    pass
