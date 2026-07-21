class MMLError(Exception):
    """Base exception for MML errors."""
    pass

class UnsupportedModelError(MMLError):
    """Raised when a model cannot be converted by MML engines."""
    pass

class InvalidBundleError(MMLError):
    """Raised when an .mml bundle is corrupt or invalid."""
    pass
