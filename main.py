"""
Entry point for AG TSP Maarif project.
"""

from __future__ import annotations

import os
import sys

from PyQt5 import QtCore, QtWidgets

from app.ui.qt_main import MainWindow


def main() -> int:
    QtCore.QCoreApplication.setAttribute(QtCore.Qt.AA_EnableHighDpiScaling, True)
    app = QtWidgets.QApplication(sys.argv)
    base_dir = os.path.dirname(os.path.abspath(__file__))
    window = MainWindow(base_dir)
    window.show()
    return app.exec_()


if __name__ == "__main__":
    raise SystemExit(main())
