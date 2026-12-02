"""Start/stop the Macrosoft Connect Windows service."""

from PySide6.QtCore import QObject, Signal, Slot

from support_app import app_config
from support_app.macrosoft_connect import create_service_manager, start_application
from support_app.system_info import check_installation, is_app_running, is_service_running


class ServiceWorker(QObject):
    """Toggle the background service, starting the app when necessary."""

    log = Signal(str)
    finished = Signal()

    def __init__(self):
        super().__init__()
        self.manager = create_service_manager()

    @Slot()
    def start_service(self):
        try:
            if not check_installation():
                self.log.emit("Aplikácia nie je nainštalovaná. Najprv ju nainštalujte...")
                self.finished.emit()
                return
            if not is_app_running():
                self.log.emit("Aplikácia nie je spustená. Spúšťa sa aplikácia...")
                if not start_application():
                    self.log.emit("Nepodarilo sa automaticky spustiť aplikáciu...")
                    self.finished.emit()
                    return
            if not self.manager.is_service_installed():
                self.log.emit("Vytváranie služby...")
                self.manager.create_service()
            self.manager.start_service()
            self.log.emit(f"Služba {app_config.NAME} je spustená.")
        except Exception as e:
            self.log.emit(f"Nepodarilo sa spustiť službu {app_config.NAME}., {e}")
        self.finished.emit()

    @Slot()
    def stop_service(self):
        try:
            if is_service_running(app_config.NAME):
                if is_app_running():
                    self.manager.stop_service()
                    self.log.emit(f"Služba {app_config.NAME} bola zastavená.")
                else:
                    self.log.emit("Služba nie je spustená...")
            else:
                self.log.emit("Služba nie je spustená...")
        except Exception as e:
            self.log.emit(f"Nepodarilo sa zastaviť službu {app_config.NAME}. {e}")
        self.finished.emit()
