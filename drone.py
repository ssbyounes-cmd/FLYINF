class Drone:
    """Represents a drone in the simulation, tracking its
    current path, position, and status."""
    def __init__(self, drone_id: int, path: list[str]) -> None:
        self.id = drone_id
        self.path = path
        self.index = 0
        self.finished = False
        self.hold = False

    def current_zone(self) -> str:
        """Returns the current zone of the drone."""
        return self.path[self.index]

    def next_zone(self) -> str | None:
        """Returns the next zone the drone will move to, or None if
        it has reached the end of its path."""
        if self.index + 1 < len(self.path):
            return self.path[self.index + 1]
        return None

    def advance(self) -> None:
        """Moves the drone forward on its path."""
        self.index += 1
        if self.index >= len(self.path) - 1:
            self.finished = True

    def reroute(self, new_subpath: list[str]) -> None:
        """Updates the drone's future path from its current position."""
        self.path = self.path[:self.index] + new_subpath
