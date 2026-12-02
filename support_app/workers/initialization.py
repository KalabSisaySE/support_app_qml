"""Initial service/application state discovery worker."""

from PySide6.QtCore import QObject, Signal, Slot

from support_app import app_config
from support_app.macrosoft_connect import read_rustdesk_id
from support_app.settings import DEFAULT_ACCESS_CODE, get_access_code
from support_app.system_info import check_installation, is_service_running


class InitializeApp(QObject):
    """Collect local installation, service and RustDesk state."""

    complete = Signal(dict)

    @Slot()
    def start(self):
        code = get_access_code()
        installed = check_installation()
        self.complete.emit({
            "access_code": code,
            "user_type": app_config.get_user_type(),
            "rust_id": read_rustdesk_id() if installed else DEFAULT_ACCESS_CODE,
            "is_app_installed": installed,
            "is_app_service_running": is_service_running(app_config.NAME) if installed else False,
        })
