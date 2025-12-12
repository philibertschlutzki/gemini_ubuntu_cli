class TokenLimitExceededException(Exception):
    """Raised when the token limit for an objective is exceeded."""
    pass

class CostLimitExceededException(Exception):
    """Raised when the cost limit for an objective is exceeded."""
    pass
