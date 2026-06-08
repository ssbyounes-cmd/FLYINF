from graph import Graph


class Pathfinder:
    """Implements the pathfinding algorithm to find valid routes from the
    start hub to the end hub, while respecting the constraints of the zones
    and connections in the graph."""

    def __init__(self, graph: Graph):
        self.graph = graph

    def find_routes(self, start_zone: str, ignore_zone: list[str] | None = None
                    ) -> list[list[str]] | None:
        """Finds valid routes from the start zone to the end zone using a
        breadth-first search algorithm, while respecting the constraints of the
        zones and connections. It returns a list of valid routes, or None if no
        route is found."""
        queue = [(start_zone, [start_zone], 0)]
        result = []

        while queue:
            zone, zone_list, res = queue.pop(0)
            if zone == self.graph.end:
                result.append(zone_list)
                if len(result) == 10:
                    return result

            # if restricted
            if res > 0:
                queue.append((zone, zone_list, 0))
                res -= 1
                continue

            # getting neighbors
            neighbors = self.graph.get_neighbors(zone)

            # Sorting by priority
            neighbors = sorted(
                neighbors, key=lambda n: 0 if self.graph.get_zone(
                    n).zone == "priority" else 1)

            for neighbor in neighbors:
                if ignore_zone and neighbor in ignore_zone:
                    continue
                if neighbor in zone_list:
                    continue
                elif self.graph.get_zone(neighbor).zone == "priority":
                    queue.append((neighbor, zone_list + [neighbor], 0))
                elif self.graph.get_zone(neighbor).zone == "blocked":
                    continue
                elif self.graph.get_zone(neighbor).zone == "restricted":
                    queue.append((neighbor, zone_list + [neighbor], 1))
                else:
                    queue.append((neighbor, zone_list + [neighbor], 0))

        return result if result else None
