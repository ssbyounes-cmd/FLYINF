import tkinter as tk
from graph import Graph
from zone import Zone


class Visualizer:
    """Implements the visualization of the simulation using Tkinter, rendering
    the zones, connections, and drones at each turn, and providing navigation
    controls to step through the turns of the simulation."""

    def __init__(self, graph: Graph, turns: list[dict[str, str]]):
        self.graph = graph
        self.turns = turns
        self.turn_index = 0
        self.radius = 28

        self.link_caps = {}
        for c in self.graph.connections:
            key = c.get_hash()
            self.link_caps[key] = int(c.max_link_capacity)

        self.root = tk.Tk()
        self.root.title("Fly-in Mission Control")

        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        self.root.geometry(f"{int(screen_w*0.95)}x{int(screen_h*0.85)}")

        self.canvas = tk.Canvas(self.root, bg="#111111", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)

        nav = tk.Frame(self.root, bg="#222222")
        nav.pack(fill=tk.X, side=tk.BOTTOM)

        tk.Button(nav, text=" ◀ PREV ", command=self.prev_turn,
                  bg="#444", fg="white").pack(side=tk.LEFT, padx=20, pady=10)

        self.lbl = tk.Label(nav, text="", bg="#222222",
                            fg="white", font=("Courier", 14, "bold"))
        self.lbl.pack(side=tk.LEFT, expand=True)

        tk.Button(nav, text=" NEXT ▶ ", command=self.next_turn,
                  bg="#444", fg="white").pack(side=tk.RIGHT, padx=20, pady=10)

        self.root.update()
        self.render()
        self.root.mainloop()

    def get_pos(self, x: int, y: int) -> tuple:
        """Converts graph coordinates to canvas pixel coordinates, applying
        padding and scaling to fit the graph within the canvas while
        maintaining relative positions."""
        pad_x = 120
        pad_y = 100
        w, h = self.canvas.winfo_width(), self.canvas.winfo_height()

        zs = list(self.graph.zones.values())
        min_x, max_x = min(z.x for z in zs), max(z.x for z in zs)
        min_y, max_y = min(z.y for z in zs), max(z.y for z in zs)

        nx = pad_x + ((x - min_x) / (max_x - min_x or 1)) * (w - 2 * pad_x)
        ny = pad_y + ((y - min_y) / (max_y - min_y or 1)) * (h - 2 * pad_y)
        return nx, ny

    def get_safe_color(self, color_name: str, fallback: str = "#444444"
                       ) -> str:
        """Tests if Tkinter recognizes the color name. Returns fallback if
        invalid."""
        if not color_name or color_name.lower() == "none":
            return fallback
        try:
            self.root.winfo_rgb(color_name)
            return color_name
        except tk.TclError:
            return fallback

    def render(self) -> None:
        """Renders the current turn's state on the canvas, including zones,
        connections, and drones, with visual indicators for occupancy and
        transit, and updates"""
        self.canvas.delete("all")
        curr = self.turns[self.turn_index]
        self.lbl.config(text=f"TURN: {self.turn_index} / {len(self.turns)-1}")

        # Current Occupancy
        zone_counts = {z.name: 0 for z in self.graph.zones.values()}
        conn_counts = {k: 0 for k in self.link_caps.keys()}

        for pos in curr.values():
            if "-" in pos:
                zn1, zn2 = pos.split("-")
                con = self.graph.get_connection(zn1, zn2)
                key = con.get_hash()
                if key in conn_counts:
                    conn_counts[key] += 1
            else:
                if pos in zone_counts:
                    zone_counts[pos] += 1

        # Draw Connections & Transit Data
        for c in self.graph.connections:
            z1: Zone = self.graph.get_zone(c.from_)
            z2: Zone = self.graph.get_zone(c.to)
            x1, y1 = self.get_pos(z1.x, z1.y)
            x2, y2 = self.get_pos(z2.x, z2.y)

            self.canvas.create_line(x1, y1, x2, y2, fill="#333333", width=2)

            key = c.get_hash()
            in_transit = conn_counts.get(key, 0)
            if in_transit > 0:
                max_cap = self.link_caps[key]

                if abs(z1.x - z2.x) <= 1 and y1 == y2:
                    mid_x, mid_y = (x1 + x2) / 2, (y1 + y2) / 2 - 35
                else:
                    mid_x, mid_y = (x1 + x2) / 2, (y1 + y2) / 2

                self.canvas.create_oval(
                    mid_x-10, mid_y-10, mid_x+10, mid_y+10, fill="orange",
                    outline="white", width=1.5)
                self.canvas.create_text(
                    mid_x, mid_y, text="✈", fill="black", font=("Arial", 10))

                color = "#ff4444" if in_transit >= max_cap else "#00ff00"
                self.canvas.create_text(
                    mid_x, mid_y - 18, text=f"{in_transit}/{max_cap}",
                    fill=color, font=("Consolas", 9, "bold"))

        # Draw Hubs & Zone Data
        for i, z in enumerate(self.graph.zones.values()):
            cx, cy = self.get_pos(z.x, z.y)

            safe_color = self.get_safe_color(z.color)

            outline = "white" if z.kind in ["start_hub", "end_hub"] else "gray"
            self.canvas.create_oval(
                cx-self.radius, cy-self.radius, cx+self.radius, cy+self.radius,
                fill=safe_color, outline=outline, width=1.5)

            if i % 3 == 0:
                y_off = - (self.radius + 15)
            elif i % 3 == 1:
                y_off = (self.radius + 15)
            else:
                y_off = (self.radius + 28)

            self.canvas.create_text(
                cx, cy + y_off, text=z.name.upper(),
                fill="#aaaaaa", font=("Arial", 7, "bold"))

            occupants = zone_counts[z.name]
            if occupants > 0:
                max_cap = int(z.max_drones)

                self.canvas.create_oval(
                    cx-12, cy-12, cx+12, cy+12, fill="#fbbf24",
                    outline="black", width=1.5)
                self.canvas.create_text(
                    cx, cy, text="✈", fill="black", font=("Arial", 11))

                fraction_color = (
                    "#ff4444" if occupants >= max_cap else "#00ff00")
                self.canvas.create_text(
                    cx, cy - self.radius - 5, text=f"{occupants}/{max_cap}",
                    fill=fraction_color, font=("Consolas", 10, "bold"))

    def next_turn(self) -> None:
        """Advances to the next turn in the simulation, if available, and
        re-renders the state."""
        if self.turn_index < len(self.turns) - 1:
            self.turn_index += 1
            self.render()

    def prev_turn(self) -> None:
        """Goes back to the previous turn in the simulation, if available, and
        re-renders the state."""
        if self.turn_index > 0:
            self.turn_index -= 1
            self.render()
