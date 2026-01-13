"""
Folium map view for PyQt5.
"""

from __future__ import annotations

import os
from typing import List, Optional, Tuple

import requests

from PyQt5 import QtCore, QtGui, QtWidgets

try:
    from PyQt5.QtWebEngineWidgets import QWebEngineView
    WEBENGINE_AVAILABLE = True
except Exception:
    QWebEngineView = None
    WEBENGINE_AVAILABLE = False


class FoliumMapView(QtWidgets.QWidget):
    def __init__(self, outputs_dir: str, parent=None):
        super().__init__(parent)
        self.outputs_dir = outputs_dir
        self.points: List[Tuple[float, float]] = []
        self.route: Optional[List[int]] = None
        self.map_path: Optional[str] = None

        layout = QtWidgets.QVBoxLayout(self)
        self.info_label = QtWidgets.QLabel("Folium map not generated yet.")
        layout.addWidget(self.info_label)

        self.web_view = None
        if WEBENGINE_AVAILABLE:
            self.web_view = QWebEngineView()
            layout.addWidget(self.web_view, 1)
        else:
            self.info_label.setText("PyQtWebEngine not installed. Use browser fallback.")

        button_row = QtWidgets.QHBoxLayout()
        self.btn_generate = QtWidgets.QPushButton("Generate Map")
        self.btn_open = QtWidgets.QPushButton("Open in Browser")
        button_row.addWidget(self.btn_generate)
        button_row.addWidget(self.btn_open)
        layout.addLayout(button_row)

        self.btn_generate.clicked.connect(self.generate_map)
        self.btn_open.clicked.connect(self.open_in_browser)

    def set_points(self, points: List[Tuple[float, float]]):
        self.points = points

    def update_route(self, route: List[int]):
        self.route = route

    def generate_map(self):
        if not self.points:
            self.info_label.setText("No GPS points loaded.")
            return

        try:
            import folium
        except Exception:
            self.info_label.setText("Folium not installed. Run pip install folium.")
            return

        lat_vals = [p[0] for p in self.points]
        lon_vals = [p[1] for p in self.points]
        center = [sum(lat_vals) / len(lat_vals), sum(lon_vals) / len(lon_vals)]

        fmap = folium.Map(location=center, zoom_start=14, tiles="OpenStreetMap")
        order_map = {}
        if self.route:
            for order, idx in enumerate(self.route, start=1):
                order_map[idx] = order

        for idx, (lat, lon) in enumerate(self.points):
            color = "green" if idx == 0 else "red"
            order_txt = f" | order {order_map[idx]}" if idx in order_map else ""
            folium.Marker(
                [lat, lon],
                popup=f"City {idx}{order_txt}",
                icon=folium.Icon(color=color),
            ).add_to(fmap)

        if self.route:
            path = self._route_path_osrm(self.route)
            if not path:
                path = [[self.points[i][0], self.points[i][1]] for i in self.route]
                path.append(path[0])
            folium.PolyLine(path, color="blue", weight=4, opacity=0.7).add_to(fmap)

        os.makedirs(self.outputs_dir, exist_ok=True)
        self.map_path = os.path.join(self.outputs_dir, "map_latest.html")
        fmap.save(self.map_path)
        self.info_label.setText(f"Map saved: {self.map_path}")

        if self.web_view:
            self.web_view.load(QtCore.QUrl.fromLocalFile(os.path.abspath(self.map_path)))

    def open_in_browser(self):
        if not self.map_path:
            self.generate_map()
        if not self.map_path:
            return
        QtGui.QDesktopServices.openUrl(QtCore.QUrl.fromLocalFile(os.path.abspath(self.map_path)))

    def _route_path_osrm(self, route: List[int]) -> List[List[float]]:
        """Fetch OSRM road geometry for the current route."""
        if not route or len(route) < 2:
            return []

        coords = [self.points[i] for i in route]
        coords.append(coords[0])
        full_path: List[List[float]] = []

        for i in range(len(coords) - 1):
            lat1, lon1 = coords[i]
            lat2, lon2 = coords[i + 1]
            url = (
                "https://router.project-osrm.org/route/v1/driving/"
                f"{lon1},{lat1};{lon2},{lat2}"
            )
            try:
                resp = requests.get(
                    url,
                    params={"overview": "full", "geometries": "geojson"},
                    timeout=10,
                )
                resp.raise_for_status()
                data = resp.json()
                geom = data["routes"][0]["geometry"]["coordinates"]
                segment = [[lat, lon] for lon, lat in geom]
                if full_path and segment:
                    full_path.extend(segment[1:])
                else:
                    full_path.extend(segment)
            except Exception:
                self.info_label.setText(
                    "OSRM routing failed; using straight lines."
                )
                return []

        self.info_label.setText("OSRM street routing enabled.")
        return full_path
