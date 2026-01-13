"""
TSP problem wrapper using ORSM distance matrix.
"""

from __future__ import annotations

from typing import List

from .orsm import ORSM


class TSPProblem:
    def __init__(self, orsm: ORSM, closed_tour: bool = True):
        self.orsm = orsm
        self.closed_tour = closed_tour
        self.num_nodes = len(self.orsm.points)

    def route_distance(self, route: List[int]) -> float:
        if len(route) != self.num_nodes:
            raise ValueError("Route length does not match number of nodes")
        total = 0.0
        for i in range(len(route) - 1):
            total += self.orsm.distance(route[i], route[i + 1])
        if self.closed_tour:
            total += self.orsm.distance(route[-1], route[0])
        return total
