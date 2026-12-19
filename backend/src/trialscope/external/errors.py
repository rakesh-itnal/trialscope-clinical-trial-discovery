class UpstreamServiceError(RuntimeError):
    """Raised when a public upstream service cannot provide a usable response."""


class UpstreamRateLimitError(UpstreamServiceError):
    """Raised when an upstream provider signals that its request limit was reached."""
