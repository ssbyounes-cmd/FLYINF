class Connection:
    """Represents a connection between two zones in the
    graph, with an optional capacity limit."""
    def __init__(self, from_: str, to: str,
                 max_link_capacity: int = 1) -> None:
        self.from_ = from_
        self.to = to
        self.max_link_capacity = max_link_capacity

    def connects(self, zone1: str, zone2: str) -> bool:
        """Checks if this connection links the two
        provided zones (bidirectional)."""
        return {self.from_, self.to} == {zone1, zone2}

    def get_hash(self) -> tuple[str, str]:
        """Returns a consistent hash for this connection, which is
        a tuple of the two zone names in sorted order. This allows
        us to track usage of the connection regardless of direction."""
        a, b = sorted((self.from_, self.to))
        return (a, b)
