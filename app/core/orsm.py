"""
ORSM (Optimization Routing System Model): points loading, cost matrix, exports.
"""

from __future__ import annotations

import csv
import json
import math
import os
from dataclasses import dataclass
from datetime import datetime
from typing import Iterable, List, Optional, Tuple

from .geo import pairwise_haversine, EARTH_RADIUS_M


@dataclass(frozen=True)
class Point:
    idx: int
    name: str
    lat: float
    lon: float


class ORSM:
    """Optimization Routing System Model for GPS points and routing costs."""

    def __init__(self, points: Iterable[Point]):
        self.points: List[Point] = list(points)
        if not self.points:
            raise ValueError("No points provided to ORSM")
        self.distance_matrix = pairwise_haversine([(p.lat, p.lon) for p in self.points])

    @classmethod
    def from_csv(cls, csv_path: str) -> "ORSM":
        points = []
        with open(csv_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                points.append(
                    Point(
                        idx=int(row["id"]),
                        name=row["name"],
                        lat=float(row["lat"]),
                        lon=float(row["lon"]),
                    )
                )
        return cls(points)

    @staticmethod
    def from_bing_maps_sample() -> "ORSM":
        """Sample points similar to what a Bing Maps query could return."""
        sample_points = [
            Point(0, "Maarif-Center", 33.5880, -7.6350),
            Point(1, "AlMassira", 33.5905, -7.6305),
            Point(2, "Abdelmoumen", 33.5892, -7.6215),
            Point(3, "BdZerktouni", 33.5878, -7.6238),
            Point(4, "AnfaPlace", 33.5860, -7.6385),
            Point(5, "StadeHonneur", 33.5852, -7.6320),
            Point(6, "DerbGhallef", 33.5845, -7.6228),
            Point(7, "TwinCenter", 33.5859, -7.6348),
            Point(8, "BdRachidi", 33.5932, -7.6312),
            Point(9, "BdGhandi", 33.5920, -7.6370),
            Point(10, "AcimaMaarif", 33.5870, -7.6290),
            Point(11, "RuedeNormandie", 33.5868, -7.6402),
            Point(12, "PlaceDesNations", 33.5898, -7.6415),
            Point(13, "RuedeRome", 33.5838, -7.6360),
            Point(14, "HopitalMaarif", 33.5910, -7.6255),
            Point(15, "ParcMurdoch", 33.5885, -7.6430),
            Point(16, "CliniqueMaarif", 33.5840, -7.6285),
            Point(17, "RuedeMarseille", 33.5825, -7.6335),
            Point(18, "BdBirAnzarane", 33.5865, -7.6205),
            Point(19, "QuartierRoudani", 33.5900, -7.6268),
        ]
        return ORSM(sample_points)

    @staticmethod
    def explain_bing_maps_source() -> str:
        """Describe how to obtain points from Bing Maps API (no API call)."""
        return (
            "Use Bing Maps REST Locations API with a bounding box around Maarif. "
            "Parse returned POIs/addresses, then extract lat/lon to build points.csv. "
            "This project uses a static sample list to avoid API keys."
        )

    def distance(self, i: int, j: int) -> float:
        return self.distance_matrix[i][j]

    def to_cartesian(self) -> List[Tuple[float, float]]:
        """Project GPS points to local cartesian (meters) for plotting."""
        lat0 = sum(p.lat for p in self.points) / len(self.points)
        lon0 = sum(p.lon for p in self.points) / len(self.points)

        lat0_rad = lat0 * 3.141592653589793 / 180.0
        scale = EARTH_RADIUS_M
        coords = []
        for p in self.points:
            x = (p.lon - lon0) * scale * math.cos(lat0_rad) * (3.141592653589793 / 180.0)
            y = (p.lat - lat0) * scale * (3.141592653589793 / 180.0)
            coords.append((x, y))
        return coords

    def export_results(
        self,
        route: List[int],
        total_distance: float,
        history: List[float],
        outputs_dir: str,
    ) -> Tuple[str, str]:
        """Export results to JSON and CSV in outputs directory."""
        os.makedirs(outputs_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        json_path = os.path.join(outputs_dir, f"results_{timestamp}.json")
        csv_path = os.path.join(outputs_dir, f"results_{timestamp}.csv")

        route_points = [self.points[i] for i in route]
        payload = {
            "total_distance_m": total_distance,
            "route_indices": route,
            "route_names": [p.name for p in route_points],
            "history_best": history,
            "points": [p.__dict__ for p in self.points],
        }

        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2)

        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["order", "id", "name", "lat", "lon"])
            for order, p in enumerate(route_points, start=1):
                writer.writerow([order, p.idx, p.name, p.lat, p.lon])

        return json_path, csv_path

