"""
PyQt5 main window with 4 quadrants.
"""

from __future__ import annotations

import os
from typing import List, Optional

from PyQt5 import QtCore, QtWidgets

from app.core.ga import GAConfig, GeneticAlgorithm
from app.core.orsm import ORSM
from app.core.tsp import TSPProblem
from app.ui.map_view import FoliumMapView
from app.ui.plots import ConvergencePlot, RoutePlot
from app.ui.tkinter_panel import TkinterEmbedWidget


class GAWorker(QtCore.QObject):
    generation = QtCore.pyqtSignal(int, float, list, list)
    finished = QtCore.pyqtSignal(list, float, list)
    message = QtCore.pyqtSignal(str)

    def __init__(self, config: GAConfig, problem: TSPProblem):
        super().__init__()
        self.config = config
        self.problem = problem
        self._stop = False

    def stop(self):
        self._stop = True

    def run(self):
        self.message.emit("GA started")
        ga = GeneticAlgorithm(self.config, self.problem.route_distance)
        ga.initialize_population(self.problem.num_nodes)
        best = min(ga.population, key=lambda i: i.fitness)
        ga.history_best = [best.fitness]
        self.generation.emit(0, best.fitness, best.genes, ga.history_best.copy())

        for gen in range(1, self.config.generations + 1):
            if self._stop:
                self.message.emit("GA stopped")
                break
            best = ga.evolve_generation()
            self.generation.emit(gen, best.fitness, best.genes, ga.history_best.copy())

        self.finished.emit(best.genes, best.fitness, ga.history_best.copy())
        self.message.emit("GA finished")


class MainWindow(QtWidgets.QMainWindow):
    def __init__(self, base_dir: str):
        super().__init__()
        self.base_dir = base_dir
        self.outputs_dir = os.path.join(base_dir, "outputs")
        self.data_path = os.path.join(base_dir, "data", "points.csv")

        self.orsm = self._load_orsm()
        self.problem = TSPProblem(self.orsm, closed_tour=True)
        self.points_xy = self.orsm.to_cartesian()

        self.current_config = GAConfig()
        self.best_route: Optional[List[int]] = None
        self.best_distance: Optional[float] = None
        self.history: List[float] = []

        self.worker_thread: Optional[QtCore.QThread] = None
        self.worker: Optional[GAWorker] = None

        self._build_ui()
        self._wire_initial_state()

    def _load_orsm(self) -> ORSM:
        if os.path.exists(self.data_path):
            return ORSM.from_csv(self.data_path)
        return ORSM.from_bing_maps_sample()

    def _build_ui(self):
        self.setWindowTitle("AG TSP - Maarif (Casablanca)")
        self.resize(1400, 900)

        central = QtWidgets.QWidget()
        self.setCentralWidget(central)
        grid = QtWidgets.QGridLayout(central)
        grid.setContentsMargins(6, 6, 6, 6)
        grid.setSpacing(6)

        self.q1_panel = TkinterEmbedWidget(
            on_apply=self.apply_config,
            on_run=self.run_ga,
            on_stop=self.stop_ga,
            on_reset=self.reset_ui,
            on_export=self.export_results,
        )
        self.q2_plot = ConvergencePlot()
        self.q3_plot = RoutePlot()
        self.q4_map = FoliumMapView(self.outputs_dir)
        self.q4_map.set_points([(p.lat, p.lon) for p in self.orsm.points])

        grid.addWidget(self._wrap("Q1 - HPO Settings", self.q1_panel), 0, 0)
        grid.addWidget(self._wrap("Q2 - Convergence", self.q2_plot), 0, 1)
        grid.addWidget(self._wrap("Q3 - Cartesian Route", self.q3_plot), 1, 0)
        grid.addWidget(self._wrap("Q4 - GPS Map (Folium)", self.q4_map), 1, 1)

        self.status = QtWidgets.QStatusBar()
        self.setStatusBar(self.status)
        self.status.showMessage("Ready")

    def _wrap(self, title: str, widget: QtWidgets.QWidget) -> QtWidgets.QGroupBox:
        box = QtWidgets.QGroupBox(title)
        layout = QtWidgets.QVBoxLayout(box)
        layout.addWidget(widget)
        return box

    def _wire_initial_state(self):
        self.q2_plot.reset()
        self.q3_plot.update_route(self.points_xy, list(range(len(self.points_xy))))
        self.q4_map.generate_map()

    def apply_config(self, config: GAConfig):
        self.current_config = config
        self.problem.closed_tour = self.q1_panel.get_closed_tour()
        self.status.showMessage("Config applied")

    def run_ga(self):
        if self.worker_thread and self.worker_thread.isRunning():
            self.status.showMessage("GA already running")
            return

        self.history = []
        self.worker = GAWorker(self.current_config, self.problem)
        self.worker_thread = QtCore.QThread()
        self.worker.moveToThread(self.worker_thread)

        self.worker_thread.started.connect(self.worker.run)
        self.worker.generation.connect(self.on_generation)
        self.worker.finished.connect(self.on_finished)
        self.worker.message.connect(self.status.showMessage)
        self.worker_thread.start()

    def stop_ga(self):
        if self.worker:
            self.worker.stop()
            self.status.showMessage("Stopping GA...")

    def reset_ui(self):
        self.stop_ga()
        self.history = []
        self.best_route = None
        self.best_distance = None
        self.q2_plot.reset()
        self.q3_plot.update_route(self.points_xy, list(range(len(self.points_xy))))
        self.q4_map.route = None
        self.q4_map.generate_map()
        self.status.showMessage("Reset complete")

    @QtCore.pyqtSlot(int, float, list, list)
    def on_generation(self, gen: int, best_distance: float, route: List[int], history: List[float]):
        self.best_route = route
        self.best_distance = best_distance
        self.history = history
        self.q2_plot.update_history(history)
        self.q3_plot.update_route(self.points_xy, route)
        if gen % 10 == 0:
            self.q4_map.update_route(route)
            self.q4_map.generate_map()

    @QtCore.pyqtSlot(list, float, list)
    def on_finished(self, route: List[int], best_distance: float, history: List[float]):
        self.best_route = route
        self.best_distance = best_distance
        self.history = history
        self.q4_map.update_route(route)
        self.q4_map.generate_map()
        self.status.showMessage(f"Finished: best = {best_distance:.2f} m")
        if self.worker_thread:
            self.worker_thread.quit()
            self.worker_thread.wait()

    def export_results(self):
        if not self.best_route or self.best_distance is None:
            self.status.showMessage("No results to export")
            return
        json_path, csv_path = self.orsm.export_results(
            self.best_route, self.best_distance, self.history, self.outputs_dir
        )
        self.status.showMessage(f"Exported: {json_path} | {csv_path}")
