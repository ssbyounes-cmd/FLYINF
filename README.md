*This project has been created as part of the 42 curriculum by <ychoucho>.*

## Description
**Fly-in** is an advanced drone traffic simulation and pathfinding engine built strictly in Python. The objective is to efficiently route a fleet of autonomous drones through a complex network of zones and connections from a central base to a target destination. The engine dynamically balances network load, respects strict node and edge capacities, and navigates specialized terrain (such as restricted and priority zones) to deliver the swarm in the fewest possible simulation turns.

## Instructions
**Prerequisites:**
Python 3.10+ and standard libraries. The visualizer runs on Python's native `tkinter` library.

**Installation:**
    make install

**Execution:**
To run the simulation and output the results directly to the terminal:
    make run ARGS="path/to/map.txt"

To run the simulation and redirect the output into a clean `log_output.txt` file for easier debugging and turn-by-turn analysis:
    make log ARGS="path/to/map.txt"

**Testing & Compliance:**
To verify code compliance against PEP 8 and static type checking rules:
    make lint

## Example Input & Expected Output
**Input Map (`example.txt`):**
A simple network routing 2 drones through a single bottleneck zone (default capacity of 1).
    nb_drones: 2
    start_hub: hub 0 0
    end_hub: goal 10 10
    hub: roof1 3 4
    connection: hub-roof1
    connection: roof1-goal

**Expected Output:**
Because `roof1` can only hold 1 drone at a time, Drone 2 waits at the `start_hub` until Drone 1 clears the bottleneck.
    D1-roof1
    D1-goal D2-roof1
    D2-goal

## Algorithm Choices & Implementation Strategy
The simulation engine falls under the category of **Multi-Agent Path Finding (MAPF)** and utilizes a hybrid architecture to maximize throughput without sacrificing computational efficiency. 

1. **Capacity-Aware BFS (Base Routing):** Instead of a heavy Dijkstra priority queue, the engine utilizes a customized Breadth-First Search (BFS) tailored to a binary cost system. Priority zones are sorted first, and 2-turn restricted zones are managed via an algorithmic delay cycle within the `O(1)` queue. The BFS collects the optimal paths and filters them to a `shortest + 1` length, providing a highly efficient baseline distribution for the swarm.

2. **Greedy Turn-by-Turn Scheduler (Traffic Controller):**
   A centralized controller dynamically pushes drones forward turn-by-turn based strictly on dynamic network availability (`max_drones` and `max_link_capacity`). 

3. **Dynamic Local Replanning (Safety Net):**
   If a drone is halted by a network bottleneck, it does not freeze indefinitely. The drone isolates its position, treats the occupied node ahead and the node behind it as temporarily blocked (to prevent ping-ponging), and calculates a localized detour. This dynamic repair mechanism ensures the swarm organically navigates complex edge cases.

## Visual Representation
To enhance the user experience and analyze traffic flow, the project features a custom-built graphical visualizer using `tkinter`. 

**Key UX Features:**
* **Dynamic Screen Scaling:** Automatically calculates the spatial spread of the graph and scales all coordinates proportionally to fit the entire map natively within the user's screen resolution.
* **Interactive Control Panel:** Features a pinned navigation UI with dedicated buttons allowing granular, step-by-step observation of the routing logic turn-by-turn.
* **Live Capacity Tracking:** Zones and transit connections actively display exact utilization fractions (e.g., `2/4`), dynamically changing from green to red when network saturation limits are reached.
* **Transit Indicators:** Distinctly visualizes drones caught in multi-turn transits (e.g., moving toward restricted zones) with midpoint markers on the connections.

## Resources
* **Graph Theory & Pathfinding:** [Breadth-First Search (BFS)](https://en.wikipedia.org/wiki/Breadth-first_search), [Multi-Agent Pathfinding (MAPF)](https://en.wikipedia.org/wiki/Multi-agent_pathfinding)
* **Python UI Documentation:** [Tkinter Native UI](https://docs.python.org/3/library/tkinter.html)
* **AI Usage:** AI assistance was utilized as an interactive tutor during this project. It was primarily used to debate architectural theories (e.g., evaluating Network Flow Theory vs. Dynamic Greedy Algorithms), to brainstorm the best ways to structure the codebase strictly under Object-Oriented paradigms without relying on external libraries, and to clarify edge-case behavior of standard tools like `flake8` and `mypy`.