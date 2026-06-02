class InputFileError(Exception):
    """Raised when an input file is missing, empty, or malformed."""
    pass

class ParameterError(Exception):
    """Raised when a required numeric parameter is missing or has an invalid value."""
    pass

class JSONStructureError(Exception):
    """Raised when JSON input does not follow the expected structure."""
    pass

class ProcessingError(Exception):
    """Raised when an error occurs during processing."""
    pass