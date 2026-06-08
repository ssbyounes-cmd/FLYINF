class Zone:
    """Represents a zone in the graph, with its name, coordinates,
    type, and any special properties like movement cost or drone
    capacity."""
    def __init__(self, name: str, x: int, y: int, kind: str,
                 zone: str = "normal", color: str = "none",
                 max_drones: int = 1):
        self.name = name
        self.x = x
        self.y = y
        self.kind = kind
        self.zone = zone
        self.color = color
        self.max_drones = max_drones

    def movement_cost(self) -> int:
        """Returns the movement cost for this zone, which is 2 for
        restricted zones and 1 for normal zones. """
        if self.zone == "restricted":
            return 2
        return 1

    def is_blocked(self) -> bool:
        """Checks if the zone is blocked, meaning that drones cannot
        enter it."""
        return self.zone == "blocked"
