"""The application's main window.

Phase 0 placeholder: this currently renders a stub so that the project skeleton
is runnable end to end. The real form (executable picker, time-range inputs,
run button, log console, result plot) is assembled here in later phases.
"""

from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QLabel, QMainWindow, QVBoxLayout, QWidget

from omlauncher import config


class MainWindow(QMainWindow):
    """Top-level window hosting the simulation launcher form."""

    def __init__(self) -> None:
        """Build the window and its child widgets."""
        super().__init__()
        self.setWindowTitle(config.APP_NAME)
        self.resize(900, 640)
        self._build_ui()

    def _build_ui(self) -> None:
        """Lay out the central widget."""
        central = QWidget(self)
        layout = QVBoxLayout(central)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        placeholder = QLabel(
            f"{config.APP_NAME}\nv{config.VERSION}\n\nSkeleton ready.",
            central,
        )
        placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(placeholder)

        self.setCentralWidget(central)
