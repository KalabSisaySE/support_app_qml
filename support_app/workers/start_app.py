"""Start the installed Macrosoft Connect application."""

from PySide6.QtCore import QObject, Signal, Slot

from support_app import app_config
from support_app.macrosoft_connect import start_application
from support_app.system_info import check_installation


class StartAppWorker(QObject):
    """Launch the application hidden from a worker thread."""

    log = Signal(str)
    finished = Signal()

    @Slot()
    def start_app(self):
        if not check_installation():
            self.log.emit(f"{app_config.NAME} nie je nainštalovaný.")
            self.finished.emit()
            return

        if start_application():
            self.log.emit(f"{app_config.NAME} bol spustený.")
        else:
            self.log.emit(f"Nepodarilo sa spustiť {app_config.NAME}.")
        self.finished.emit()
