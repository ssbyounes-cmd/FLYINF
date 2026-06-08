from zone import Zone
from connection import Connection


class Graph:
    """Represents the graph of zones and connections, along with the
    number of drones and utility methods for accessing this information."""
    def __init__(self, nb_drones: int, zones: dict[str, Zone],
                 connections: list[Connection]):
        self.nb_drones = nb_drones
        self.zones = zones
        self.connections = connections

        self.adjacency: dict[str, list[str]] = {name: [] for name in zones}
        for connection in connections:
            self.adjacency[connection.from_].append(connection.to)
            self.adjacency[connection.to].append(connection.from_)

        self.start = [zone.name for zone in self.zones.values()
                      if zone.kind == "start_hub"][0]
        self.end = [zone.name for zone in self.zones.values()
                    if zone.kind == "end_hub"][0]

    def get_zone(self, name: str) -> Zone:
        """Returns the Zone object corresponding to the given name."""
        return self.zones[name]

    def get_neighbors(self, name: str) -> list[str]:
        """Returns a list of neighboring zone names for the given zone."""
        return self.adjacency[name]

    def is_start(self, name: str) -> bool:
        """Checks if the given zone name corresponds to the start hub."""
        return self.zones[name].kind == "start_hub"

    def is_end(self, name: str) -> bool:
        """Checks if the given zone name corresponds to the end hub."""
        return self.zones[name].kind == "end_hub"

    def get_connection(self, frm: str, to: str) -> Connection:
        """Returns the Connection object linking the two given zones."""
        return [connection for connection in self.connections if
                {connection.from_, connection.to} == {frm, to}][0]
