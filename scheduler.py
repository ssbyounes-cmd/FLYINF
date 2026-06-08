from pathfinding import Pathfinder
from graph import Graph


class Scheduler:
    """Implements the scheduling algorithm to decide the moves of
    the drones at each turn, while respecting the constraints of
    the zones and connections in the graph, and optimizing for the
    shortest possible completion time."""

    def __init__(self, graph: Graph, pathfinder: Pathfinder):
        self.graph = graph
        self.pathfinder = pathfinder
        self.zone_usage = {name: self.graph.nb_drones if zone.kind ==
                           "start_hub" else 0 for name, zone in
                           self.graph.zones.items()}
        self.link_usage: dict[tuple, int] = {}

    def can_move(self, frm: str, to: str) -> bool:
        """Checks if a drone can move from the 'frm' zone to the
        'to' zone, based on the current usage of zones and connections,
        and the constraints defined in the graph."""
        zone_to = self.graph.get_zone(to)
        if self.zone_usage.get(to, 0) >= int(zone_to.max_drones):
            return False

        for con in self.graph.connections:
            if con.connects(frm, to):
                link = con.get_hash()
                if self.link_usage.get(link, 0) >= int(con.max_link_capacity):
                    return False
        return True

    def decide_moves(self, drones: list) -> list:
        """Decides the moves for the drones at the current turn, based on their
        current positions, paths, and the constraints of the graph. It returns
        a list of moves, where each move is a tuple of the drone ID and the
        zone it will move to (or hold)."""
        moves = []
        self.link_usage = {con.get_hash(): 0 for con in self.graph.connections}

        for d in drones:

            if d.finished:
                continue

            frm = d.current_zone()
            to = d.next_zone()

            if d.hold:
                d.advance()
                moves.append((d.id, to))
                d.hold = False
                continue

            if self.can_move(frm, to):
                self.occupy_zone(frm, to)

                if self.graph.get_zone(to).movement_cost() == 2 and not d.hold:
                    moves.append((d.id, f"{frm}-{to}"))
                    d.hold = True
                    continue

                moves.append((d.id, to))
                d.advance()
            else:
                current_path = self.moves_count(d.path[d.index:])
                ignore_zones = [d.path[d.index + 1], d.path[d.index - 1]
                                ] if d.index > 0 else [d.path[d.index + 1]]

                new_paths = self.pathfinder.find_routes(frm, ignore_zones)
                margin = 1
                if new_paths:
                    if self.moves_count(new_paths[0]) <= current_path + margin:
                        new_path = new_paths[0]
                        if self.can_move(frm, new_path[1]):
                            to = new_path[1]
                            d.reroute(new_path)

                            self.occupy_zone(frm, to)

                            if (self.graph.get_zone(to).movement_cost(
                            ) == 2 and not d.hold):
                                moves.append((d.id, f"{frm}-{to}"))
                                d.hold = True
                                continue

                            moves.append((d.id, to))
                            d.advance()

        return moves

    def moves_count(self, path: list[str]) -> int:
        """Calculates the total movement cost of a given path."""
        return sum(2 if self.graph.get_zone(x).zone == "restricted"
                   else 1 for x in path)

    def occupy_zone(self, frm: str, to: str) -> None:
        """Updates the usage counts for the zones and connections when a drone
        moves from 'frm' to 'to'"""
        self.zone_usage[frm] = self.zone_usage.get(frm, 0) - 1
        self.zone_usage[to] = self.zone_usage.get(to, 0) + 1

        con = self.graph.get_connection(frm, to)
        link = con.get_hash()
        self.link_usage[link] = self.link_usage.get(link, 0) + 1
