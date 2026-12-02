"""Read the installed Macrosoft Connect RustDesk id."""

from PySide6.QtCore import QObject, Signal, Slot

from support_app import app_config
from support_app.macrosoft_connect import read_rustdesk_id
from support_app.settings import DEFAULT_ACCESS_CODE
from support_app.system_info import check_installation


class RustIdWorker(QObject):
    """Return the local RustDesk id without contacting any server."""

    log = Signal(str)
    finished = Signal(dict)

    @Slot()
    def run(self):
        result = {"rust_id": DEFAULT_ACCESS_CODE}
        if not check_installation():
            self.log.emit(f"{app_config.NAME} nie je nainštalovaný.")
            self.finished.emit(result)
            return

        rust_id = read_rustdesk_id()
        result["rust_id"] = rust_id
        if rust_id == DEFAULT_ACCESS_CODE:
            self.log.emit("Nepodarilo sa získať ID.")
        else:
            self.log.emit(f"Vaše ID je: {rust_id}")
        self.finished.emit(result)
