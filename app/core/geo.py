"""
Geospatial helpers.
"""

from __future__ import annotations

import math
from typing import Iterable, List, Tuple


EARTH_RADIUS_M = 6371000.0


def haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance in meters using the Haversine formula."""
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)

    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return EARTH_RADIUS_M * c


def pairwise_haversine(points: Iterable[Tuple[float, float]]) -> List[List[float]]:
    """Compute a full pairwise Haversine distance matrix."""
    pts = list(points)
    n = len(pts)
    matrix = [[0.0 for _ in range(n)] for _ in range(n)]

    for i in range(n):
        lat1, lon1 = pts[i]
        for j in range(i + 1, n):
            lat2, lon2 = pts[j]
            d = haversine_m(lat1, lon1, lat2, lon2)
            matrix[i][j] = d
            matrix[j][i] = d
    return matrix
