from scheduler import Scheduler
from drone import Drone
from graph import Graph
from pathfinding import Pathfinder


class Simulator:
    """Implements the simulation of the drones moving through the graph, using
    the scheduler to decide their moves at each turn, and tracking the state of
    the drones and the graph throughout the simulation."""

    def __init__(self, graph: Graph, pathfinder: Pathfinder, path: list
                 ) -> None:
        self.graph = graph
        self.scheduler = Scheduler(graph, pathfinder)
        if len(path) == 1:
            self.drones = [Drone(i, path[0]) for i in range(graph.nb_drones)]
        else:
            self.drones = [Drone(i, path[i % len(path)])
                           for i in range(graph.nb_drones)]

    def run(self) -> list:
        """Runs the simulation, advancing the drones according to the moves
        decided by the scheduler at each turn, and returns a list of the states
        of the drones at each turn for visualization purposes."""
        turn = 0
        turns: list[dict[str, str]] = [
            {f"D{d.id + 1}": d.path[d.index] for d in self.drones}]

        while not all(d.finished for d in self.drones):
            turn += 1
            moves = self.scheduler.decide_moves(self.drones)

            print(" ".join(f"D{d_id + 1}-{to}" for d_id,
                  to in moves), end="\n")

            turns.append(
                {f"D{d.id + 1}": f"{d.path[d.index]}-{d.path[d.index + 1]}"
                 f"" if d.hold else d.path[d.index] for d in self.drones})

        return turns
