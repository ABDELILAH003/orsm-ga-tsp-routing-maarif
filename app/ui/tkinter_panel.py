"""
Tkinter HPO panel embedded into a PyQt5 widget.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk
from typing import Callable

from PyQt5 import QtCore, QtGui, QtWidgets

from app.core.ga import GAConfig


class TkinterHPOPanel(ttk.Frame):
    def __init__(self, parent, on_apply: Callable[[GAConfig], None], on_run, on_stop, on_reset, on_export):
        super().__init__(parent)
        self.on_apply = on_apply
        self.on_run = on_run
        self.on_stop = on_stop
        self.on_reset = on_reset
        self.on_export = on_export

        self._build_ui()

    def _build_ui(self):
        title = ttk.Label(self, text="HPO Settings", font=("Arial", 12, "bold"))
        title.pack(pady=5)

        self.vars = {}

        def add_entry(label, key, default):
            frame = ttk.Frame(self)
            frame.pack(fill=tk.X, pady=2)
            ttk.Label(frame, text=label, width=22).pack(side=tk.LEFT)
            var = tk.StringVar(value=str(default))
            ttk.Entry(frame, textvariable=var, width=10).pack(side=tk.LEFT)
            self.vars[key] = var

        def add_combo(label, key, options, default):
            frame = ttk.Frame(self)
            frame.pack(fill=tk.X, pady=2)
            ttk.Label(frame, text=label, width=22).pack(side=tk.LEFT)
            var = tk.StringVar(value=default)
            ttk.Combobox(frame, textvariable=var, values=options, width=18, state="readonly").pack(side=tk.LEFT)
            self.vars[key] = var

        add_entry("Population Size", "population_size", 60)
        add_entry("Generations", "generations", 200)
        add_entry("Mutation Rate", "mutation_rate", 0.12)
        add_entry("Elitism Rate", "elitism_rate", 0.1)
        add_entry("Tournament Size", "tournament_size", 4)
        add_entry("Seed", "seed", 42)

        add_combo("Selection Method", "selection_method", ["tournament", "roulette", "rank", "elitism"], "tournament")
        add_combo("Crossover Method", "crossover_method", ["order_crossover_OX", "pmx", "one_point", "two_point"], "order_crossover_OX")
        add_combo("Mutation Method", "mutation_method", ["swap", "inversion"], "swap")

        self.closed_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(self, text="Closed Tour (return to start)", variable=self.closed_var).pack(pady=4)

        btn_row = ttk.Frame(self)
        btn_row.pack(fill=tk.X, pady=6)
        ttk.Button(btn_row, text="Apply", command=self._apply).pack(side=tk.LEFT, padx=4)
        ttk.Button(btn_row, text="Run GA", command=self.on_run).pack(side=tk.LEFT, padx=4)
        ttk.Button(btn_row, text="Stop", command=self.on_stop).pack(side=tk.LEFT, padx=4)
        ttk.Button(btn_row, text="Reset", command=self.on_reset).pack(side=tk.LEFT, padx=4)
        ttk.Button(btn_row, text="Export Results", command=self.on_export).pack(side=tk.LEFT, padx=4)

    def _apply(self):
        try:
            population_size = int(self.vars["population_size"].get())
            generations = int(self.vars["generations"].get())
            mutation_rate = float(self.vars["mutation_rate"].get())
            elitism_rate = float(self.vars["elitism_rate"].get())
            tournament_size = int(self.vars["tournament_size"].get())
            seed_raw = self.vars["seed"].get().strip()
            seed = int(seed_raw) if seed_raw else None
        except ValueError:
            messagebox.showerror("Invalid input", "Please enter numeric values for all parameters.")
            return

        if population_size < 4:
            messagebox.showerror("Invalid input", "Population size must be >= 4.")
            return
        if generations < 1:
            messagebox.showerror("Invalid input", "Generations must be >= 1.")
            return

        if mutation_rate > 1.0:
            if mutation_rate <= 100.0:
                mutation_rate = mutation_rate / 100.0
            else:
                messagebox.showerror("Invalid input", "Mutation rate must be between 0 and 1 (or 0-100%).")
                return

        if elitism_rate > 1.0:
            if elitism_rate <= 100.0:
                elitism_rate = elitism_rate / 100.0
            else:
                messagebox.showerror("Invalid input", "Elitism rate must be between 0 and 1 (or 0-100%).")
                return

        if tournament_size < 2 or tournament_size > population_size:
            messagebox.showerror("Invalid input", "Tournament size must be between 2 and population size.")
            return

        config = GAConfig(
            population_size=population_size,
            generations=generations,
            mutation_rate=mutation_rate,
            selection_method=self.vars["selection_method"].get(),
            crossover_method=self.vars["crossover_method"].get(),
            mutation_method=self.vars["mutation_method"].get(),
            elitism_rate=elitism_rate,
            tournament_size=tournament_size,
            seed=seed,
        )
        self.on_apply(config)

    def get_closed_tour(self) -> bool:
        return bool(self.closed_var.get())


class TkinterEmbedWidget(QtWidgets.QWidget):
    """Embed a Tkinter root window into a PyQt5 widget."""

    def __init__(self, on_apply, on_run, on_stop, on_reset, on_export, parent=None):
        super().__init__(parent)
        self.tk_root = tk.Tk()
        self.tk_root.overrideredirect(True)
        self.panel = TkinterHPOPanel(self.tk_root, on_apply, on_run, on_stop, on_reset, on_export)
        self.panel.pack(fill=tk.BOTH, expand=True)
        self.tk_root.update_idletasks()

        wid = self.tk_root.winfo_id()
        window = QtGui.QWindow.fromWinId(wid)
        container = QtWidgets.QWidget.createWindowContainer(window, self)
        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(container)

        self.timer = QtCore.QTimer(self)
        self.timer.timeout.connect(self._poll_tk)
        self.timer.start(30)

    def _poll_tk(self):
        try:
            self.tk_root.update()
        except tk.TclError:
            self.timer.stop()

    def get_closed_tour(self) -> bool:
        return self.panel.get_closed_tour()
