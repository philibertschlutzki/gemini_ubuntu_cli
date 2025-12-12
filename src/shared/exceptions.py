"""
src/shared/exceptions.py

Common exceptions for the application.
"""

class GeminiCLIError(Exception):
    """Base exception for Gemini CLI."""
    pass

class GitError(GeminiCLIError):
    """Base class for Git-related errors."""
    pass

class GitPushTimeoutException(GitError):
    """Raised when a git push operation times out."""
    pass

class GitOperationFailedException(GitError):
    """Raised when a git operation fails."""
    pass

class TokenLimitExceededException(GeminiCLIError):
    """Raised when the token limit for an objective is exceeded."""
    pass

class CostLimitExceededException(GeminiCLIError):
    """Raised when the cost limit for an objective is exceeded."""
    pass

class CommandTimeoutError(GeminiCLIError):
    """Raised when a command execution times out."""
    pass

class CommandExecutionError(GeminiCLIError):
    """Raised when a command execution fails."""
    pass

class SecurityError(GeminiCLIError):
    """Raised when a security violation is detected."""
    pass

class RetryableError(GeminiCLIError):
    """Raised when an operation can be retried."""
    pass

class NonRetryableError(GeminiCLIError):
    """Raised when an operation cannot be retried."""
    pass

class MaxRetriesExceeded(GeminiCLIError):
    """Raised when the maximum number of retries is exceeded."""
    pass

class AssessmentError(GeminiCLIError):
    """Raised when system assessment fails."""
    pass

class ActionParsingError(GeminiCLIError):
    """Raised when parsing Gemini action plan fails."""
    pass
