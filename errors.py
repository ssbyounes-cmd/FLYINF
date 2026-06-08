class FlyInError(Exception):
    """Base exception for all custom Fly-IN errors."""
    pass


class MapParsingError(FlyInError):
    """Raised when the map file contains invalid syntax or logic."""
    def __init__(self, line_num: int, message: str):
        super().__init__(f"Parse Error at line {line_num}: {message}")


class PathfindingError(FlyInError):
    """Raised when the graph cannot be resolved."""
    pass
