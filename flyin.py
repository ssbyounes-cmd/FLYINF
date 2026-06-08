from map_parser import Parser
from zone import Zone
from connection import Connection
from graph import Graph
from simulator import Simulator
from visualizer import Visualizer
from scheduler import Scheduler
from pathfinding import Pathfinder
from errors import PathfindingError
from typing import Any
import sys


def main() -> None:
    """Entry point of the program. Parses the map file, initializes the graph,
    pathfinder, scheduler, and simulator, and runs the simulation while
    visualizing it."""
    if len(sys.argv) == 2:
        map_file = sys.argv[1]
    else:
        raise ValueError("Usage: python flyin.py <map_file>")
    try:
        data: dict[str, Any] = Parser(map_file).parsing_all()
    except OSError as e:
        print(f"File Error: Could not read '{map_file}'. ({e.strerror})")
        sys.exit(1)

    graph = Graph(data["nb_drones"],
                  {zone["name"]: Zone(**zone) for zone in data["zones"]},
                  [Connection(**conn) for conn in data["connections"]])
    if graph.get_zone(graph.start).is_blocked():
        raise PathfindingError("Pathfinding Error: Start zone is blocked.")
    pathfinder = Pathfinder(graph)
    path = pathfinder.find_routes(graph.start)
    if not path:
        raise PathfindingError("Pathfinding Error: No path found from start "
                               "to end.")

    scheduler = Scheduler(graph, pathfinder)
    shortest = scheduler.moves_count(path[0])
    path = list(filter(lambda x: scheduler.moves_count(x) <= shortest + 1,
                       path))

    simulator = Simulator(graph, pathfinder, path)
    turns = simulator.run()

    Visualizer(graph, turns)


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, Exception) as e:
        print(e)
        sys.exit(1)
