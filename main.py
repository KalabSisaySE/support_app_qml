"""Entry point of the Macrosoft Connect Service Manager."""

import os
import sys

from PySide6.QtCore import QUrl
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuickControls2 import QQuickStyle

from support_app import app_config
from support_app.backend import MacrosoftBackend
from support_app.logging_setup import configure_logging, get_logger
from support_app.version import __version__

logger = get_logger(__name__)


def main():
    configure_logging()
    logger.info(
        "Macrosoft Connect Service Manager %s starting (name=%s, exe=%s)",
        __version__, app_config.NAME, app_config.EXE_NAME,
    )

    QQuickStyle.setStyle("Fusion")
    app = QGuiApplication(sys.argv)
    engine = QQmlApplicationEngine()

    backend = MacrosoftBackend()
    engine.rootContext().setContextProperty("backend", backend)

    app.setOrganizationName("Macrosoft s.r.o")
    app.setOrganizationDomain("https://online.macrosoft.sk/")

    qml_file = os.path.join(os.path.dirname(__file__), "qml/main.qml")
    engine.load(QUrl.fromLocalFile(qml_file))

    app.aboutToQuit.connect(backend.cleanup)

    if not engine.rootObjects():
        sys.exit(-1)
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
