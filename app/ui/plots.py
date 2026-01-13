"""
Matplotlib plotting widgets for PyQt5.
"""

from __future__ import annotations

from typing import List, Tuple

from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure


class ConvergencePlot(FigureCanvas):
    def __init__(self, parent=None):
        self.figure = Figure(figsize=(5, 4), dpi=100)
        self.ax = self.figure.add_subplot(111)
        super().__init__(self.figure)
        self.setParent(parent)
        self.reset()

    def reset(self):
        self.ax.clear()
        self.ax.set_title("Convergence Curve")
        self.ax.set_xlabel("Generation")
        self.ax.set_ylabel("Distance (m)")
        self.ax.grid(True, alpha=0.3)
        self.draw()

    def update_history(self, history: List[float]):
        self.ax.clear()
        self.ax.plot(list(range(len(history))), history, color="blue", linewidth=2)
        self.ax.set_title("Convergence Curve")
        self.ax.set_xlabel("Generation")
        self.ax.set_ylabel("Distance (m)")
        self.ax.grid(True, alpha=0.3)
        self.draw()


class RoutePlot(FigureCanvas):
    def __init__(self, parent=None):
        self.figure = Figure(figsize=(5, 4), dpi=100)
        self.ax = self.figure.add_subplot(111)
        super().__init__(self.figure)
        self.setParent(parent)
        self.reset()

    def reset(self):
        self.ax.clear()
        self.ax.set_title("TSP Route (Cartesian)")
        self.ax.set_xlabel("X (m)")
        self.ax.set_ylabel("Y (m)")
        self.ax.grid(True, alpha=0.3)
        self.draw()

    def update_route(self, points_xy: List[Tuple[float, float]], route: List[int]):
        if not points_xy or not route:
            self.reset()
            return
        xs = [points_xy[i][0] for i in route] + [points_xy[route[0]][0]]
        ys = [points_xy[i][1] for i in route] + [points_xy[route[0]][1]]

        self.ax.clear()
        self.ax.scatter([p[0] for p in points_xy], [p[1] for p in points_xy], c="red", s=40)
        self.ax.plot(xs, ys, color="green", linewidth=2)
        for idx, (x, y) in enumerate(points_xy):
            self.ax.text(x, y, str(idx), fontsize=8)
        self.ax.set_title("TSP Route (Cartesian)")
        self.ax.set_xlabel("X (m)")
        self.ax.set_ylabel("Y (m)")
        self.ax.grid(True, alpha=0.3)
        self.ax.set_aspect("equal", adjustable="box")
        self.draw()
