"""Custom exceptions for Reddit Research Agent."""


class RedditResearchAgentError(Exception):
    """Base exception for all Reddit Research Agent errors."""

    pass


class RedditAPIError(RedditResearchAgentError):
    """Error communicating with Reddit API."""

    pass


class RateLimitExceeded(RedditAPIError):
    """Reddit API rate limit exceeded."""

    pass


class SubredditNotFound(RedditAPIError):
    """Requested subreddit does not exist or is inaccessible."""

    pass


class PrivateSubredditError(RedditAPIError):
    """Subreddit is private and requires access."""

    pass


class AuthenticationError(RedditAPIError):
    """Reddit API authentication failed."""

    pass


class ResearchJobError(RedditResearchAgentError):
    """Error during research job execution."""

    pass


class JobNotFoundError(ResearchJobError):
    """Research job with given ID not found."""

    pass


class JobAlreadyRunningError(ResearchJobError):
    """Research job is already running and cannot be started again."""

    pass


class StorageError(RedditResearchAgentError):
    """Error with database or cache operations."""

    pass


class DatabaseError(StorageError):
    """SQLite database operation failed."""

    pass


class CacheError(StorageError):
    """Cache operation failed."""

    pass


class ExportError(RedditResearchAgentError):
    """Error exporting data to JSON/CSV."""

    pass


class ConfigurationError(RedditResearchAgentError):
    """Invalid or missing configuration."""

    pass


class LLMError(RedditResearchAgentError):
    """Error communicating with LLM provider."""

    pass


class OllamaError(LLMError):
    """Ollama API error."""

    pass


class ClaudeAPIError(LLMError):
    """Claude API error."""

    pass


class AnalysisError(RedditResearchAgentError):
    """Error during sentiment or trend analysis."""

    pass


class ReportGenerationError(RedditResearchAgentError):
    """Error generating research report."""

    pass
