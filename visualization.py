"""Interactive graphical interface for the maze-solving agent."""

import tkinter as tk
from tkinter import ttk, messagebox

from maze import (
    WALL,
    random_maze,
    risk_tradeoff_maze,
    narrow_corridor_maze
)
from search import bfs, ucs, astar


# Colours represent increasing hazard levels from 0 to 5.
RISK_COLORS = [
    "#f0fdf4",
    "#bbf7d0",
    "#fef08a",
    "#fdba74",
    "#f87171",
    "#dc2626"
]

WALL_COLOR = "#1f2937"
PATH_COLOR = "#2563eb"
EXPLORED_COLOR = "#64748b"
START_COLOR = "#16a34a"
GOAL_COLOR = "#9333ea"

ALGORITHMS = {
    "BFS": bfs,
    "UCS": ucs,
    "A*": astar
}


class MazeApp:
    """Display the maze and provide interactive search controls."""

    def __init__(self, root):
        self.root = root
        self.root.title("Risk-Aware Maze Solver")
        self.root.geometry("1100x780")
        self.root.minsize(850, 600)

        self.maze = risk_tradeoff_maze()
        self.result = None

        # Variables connected to the interface controls.
        self.algorithm = tk.StringVar(value="A*")
        self.risk_weight = tk.StringVar(value="3")
        self.scenario = tk.StringVar(value="Risk trade-off")
        self.size = tk.StringVar(value="20")
        self.density = tk.StringVar(value="20")
        self.seed = tk.StringVar(value="42")

        self.metrics = tk.StringVar(
            value="Run an algorithm to view its performance."
        )

        self.create_widgets()
        self.draw_maze()

    def create_widgets(self):
        """Create the controls, maze canvas and results display."""

        header = ttk.Frame(self.root, padding=12)
        header.pack(fill="x")

        ttk.Label(
            header,
            text="Risk-Aware Maze Solver",
            font=("Segoe UI", 22, "bold")
        ).pack()

        ttk.Label(
            header,
            text="COMP 3106 - Introduction to Artificial Intelligence",
            font=("Segoe UI", 11)
        ).pack()

        controls = ttk.LabelFrame(
            self.root,
            text="Search Configuration",
            padding=12
        )
        controls.pack(fill="x", padx=15, pady=5)

        ttk.Label(controls, text="Algorithm:").grid(
            row=0, column=0, padx=5, pady=5
        )

        ttk.Combobox(
            controls,
            textvariable=self.algorithm,
            values=list(ALGORITHMS),
            state="readonly",
            width=10
        ).grid(row=0, column=1, padx=5)

        ttk.Label(controls, text="Risk weight:").grid(
            row=0, column=2, padx=5
        )

        ttk.Spinbox(
            controls,
            from_=0,
            to=10,
            increment=0.5,
            textvariable=self.risk_weight,
            width=8
        ).grid(row=0, column=3, padx=5)

        ttk.Label(controls, text="Scenario:").grid(
            row=0, column=4, padx=5
        )

        ttk.Combobox(
            controls,
            textvariable=self.scenario,
            values=[
                "Risk trade-off",
                "Narrow corridor",
                "Random maze"
            ],
            state="readonly",
            width=18
        ).grid(row=0, column=5, padx=5)

        ttk.Label(controls, text="Grid size:").grid(
            row=1, column=0, padx=5, pady=5
        )

        ttk.Combobox(
            controls,
            textvariable=self.size,
            values=["20", "40"],
            state="readonly",
            width=10
        ).grid(row=1, column=1, padx=5)

        ttk.Label(controls, text="Wall density (%):").grid(
            row=1, column=2, padx=5
        )

        ttk.Combobox(
            controls,
            textvariable=self.density,
            values=["10", "20", "30"],
            state="readonly",
            width=8
        ).grid(row=1, column=3, padx=5)

        ttk.Label(controls, text="Random seed:").grid(
            row=1, column=4, padx=5
        )

        ttk.Entry(
            controls,
            textvariable=self.seed,
            width=20
        ).grid(row=1, column=5, padx=5)

        buttons = ttk.Frame(self.root, padding=8)
        buttons.pack(fill="x")

        ttk.Button(
            buttons,
            text="Load Maze",
            command=self.load_maze
        ).pack(side="left", padx=5)

        ttk.Button(
            buttons,
            text="Run Search",
            command=self.run_search
        ).pack(side="left", padx=5)

        ttk.Button(
            buttons,
            text="Clear Results",
            command=self.clear_results
        ).pack(side="left", padx=5)

        # The legend explains hazard levels and search markers.
        legend = ttk.Frame(self.root, padding=5)
        legend.pack(fill="x", padx=15)

        ttk.Label(legend, text="Hazard:").pack(side="left")

        for risk, color in enumerate(RISK_COLORS):
            tk.Label(
                legend,
                text=str(risk),
                background=color,
                foreground="black",
                width=3
            ).pack(side="left", padx=2)

        markers = [
            ("Wall", WALL_COLOR),
            ("Start", START_COLOR),
            ("Goal", GOAL_COLOR),
            ("Path", PATH_COLOR),
            ("Explored", EXPLORED_COLOR)
        ]

        for name, color in markers:
            tk.Label(
                legend,
                text=name,
                background=color,
                foreground="white",
                padx=6
            ).pack(side="left", padx=4)

        # The canvas automatically redraws when the window is resized.
        self.canvas = tk.Canvas(
            self.root,
            background="#e5e7eb",
            highlightthickness=0
        )

        self.canvas.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=10
        )

        self.canvas.bind(
            "<Configure>",
            lambda event: self.draw_maze()
        )

        results = ttk.LabelFrame(
            self.root,
            text="Search Results",
            padding=12
        )

        results.pack(fill="x", padx=15, pady=10)

        ttk.Label(
            results,
            textvariable=self.metrics,
            font=("Segoe UI", 11),
            justify="left"
        ).pack(anchor="w")

    def load_maze(self):
        """Load a demonstration scenario or generate a random maze."""

        try:
            scenario = self.scenario.get()

            if scenario == "Risk trade-off":
                self.maze = risk_tradeoff_maze()

            elif scenario == "Narrow corridor":
                self.maze = narrow_corridor_maze()

            else:
                size = int(self.size.get())
                density = float(self.density.get()) / 100
                seed = int(self.seed.get())

                self.maze = random_maze(size, density, seed)

            self.result = None
            self.metrics.set(
                f"Loaded {scenario} - "
                f"{self.maze.rows} x {self.maze.cols}. "
                "Ready to search."
            )

            self.draw_maze()

        except ValueError as error:
            messagebox.showerror("Invalid Configuration", str(error))

    def run_search(self):
        """Run the selected algorithm and display its results."""

        try:
            weight = float(self.risk_weight.get())
            algorithm = ALGORITHMS[self.algorithm.get()]

            self.result = algorithm(self.maze, weight)
            result = self.result

            if result.success:
                self.metrics.set(
                    f"Algorithm: {result.algorithm} | "
                    f"Risk weight: {weight:g} | Success: Yes\n"
                    f"Path length: {result.path_length} | "
                    f"Hazard exposure: {result.hazard_exposure} | "
                    f"Weighted cost: {result.total_cost:.2f}\n"
                    f"Nodes expanded: {result.nodes_expanded} | "
                    f"Runtime: {result.runtime_ms:.3f} ms"
                )

            else:
                self.metrics.set(
                    f"Algorithm: {result.algorithm} | "
                    f"Risk weight: {weight:g} | Success: No\n"
                    "No valid path exists.\n"
                    f"Nodes expanded: {result.nodes_expanded} | "
                    f"Runtime: {result.runtime_ms:.3f} ms"
                )

            self.draw_maze()

        except ValueError as error:
            messagebox.showerror("Invalid Risk Weight", str(error))

    def clear_results(self):
        """Remove the search overlays without changing the maze."""

        self.result = None
        self.metrics.set("Results cleared. Ready to search.")
        self.draw_maze()

    def draw_maze(self):
        """Draw hazard cells, walls, explored states and solution path."""

        self.canvas.delete("all")

        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()

        if width < 30 or height < 30:
            return

        # Calculate the largest cell size that fits the canvas.
        cell = min(
            (width - 20) / self.maze.cols,
            (height - 20) / self.maze.rows
        )

        offset_x = (width - cell * self.maze.cols) / 2
        offset_y = (height - cell * self.maze.rows) / 2

        def center(position):
            row, col = position

            return (
                offset_x + (col + 0.5) * cell,
                offset_y + (row + 0.5) * cell
            )

        # Draw the underlying maze and hazard values.
        for row in range(self.maze.rows):
            for col in range(self.maze.cols):

                value = self.maze.grid[row][col]

                x1 = offset_x + col * cell
                y1 = offset_y + row * cell

                color = (
                    WALL_COLOR
                    if value == WALL
                    else RISK_COLORS[value]
                )

                self.canvas.create_rectangle(
                    x1,
                    y1,
                    x1 + cell,
                    y1 + cell,
                    fill=color,
                    outline="#d1d5db"
                )

                # Display numbers when cells are large enough.
                if value != WALL and cell >= 22:
                    x, y = center((row, col))

                    self.canvas.create_text(
                        x, y,
                        text=str(value),
                        fill="white" if value == 5 else "black",
                        font=("Segoe UI", 9)
                    )

        if self.result is not None:

            # Small grey circles represent expanded states.
            for position in self.result.expanded:
                x, y = center(position)
                radius = cell * 0.13

                self.canvas.create_oval(
                    x - radius,
                    y - radius,
                    x + radius,
                    y + radius,
                    fill=EXPLORED_COLOR,
                    outline=""
                )

            # Draw a connected blue line along the solution path.
            if self.result.success and len(self.result.path) > 1:
                points = []

                for position in self.result.path:
                    x, y = center(position)
                    points.extend([x, y])

                self.canvas.create_line(
                    *points,
                    fill=PATH_COLOR,
                    width=max(2, cell * 0.16),
                    capstyle=tk.ROUND,
                    joinstyle=tk.ROUND
                )

        # Draw the start and goal above the search overlays.
        for position, color, label in [
            (self.maze.start, START_COLOR, "S"),
            (self.maze.goal, GOAL_COLOR, "G")
        ]:

            x, y = center(position)
            radius = cell * 0.40

            self.canvas.create_rectangle(
                x - radius,
                y - radius,
                x + radius,
                y + radius,
                fill=color,
                outline=""
            )

            self.canvas.create_text(
                x, y,
                text=label,
                fill="white",
                font=(
                    "Segoe UI",
                    max(7, min(16, int(cell * 0.4))),
                    "bold"
                )
            )
            