"""Qt application bootstrap.

Keeps ``QApplication`` construction separate from the window itself so the main
window can be instantiated in tests without owning the application lifecycle.
"""

from __future__ import annotations

from PyQt6.QtWidgets import QApplication

from omlauncher import config
from omlauncher.ui.main_window import MainWindow


def build_application(argv: list[str]) -> QApplication:
    """Create and configure the ``QApplication`` instance."""
    app = QApplication(argv)
    app.setApplicationName(config.APP_NAME)
    app.setApplicationVersion(config.VERSION)
    app.setOrganizationName(config.ORG_NAME)
    return app


def run(argv: list[str]) -> int:
    """Start the GUI event loop and return the process exit code."""
    app = build_application(argv)
    window = MainWindow()
    window.show()
    return app.exec()
