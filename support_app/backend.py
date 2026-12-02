"""QML facade for the clean service-management application."""

import os
import platform
from datetime import datetime

from PySide6.QtCore import Property, QObject, QThread, QTimer, Signal, Slot
from PySide6.QtGui import QGuiApplication

from support_app import app_config, diagnostics, settings
from support_app.logging_setup import get_logger, log_files
from support_app.qt_bindings import notifying_property
from support_app.status import Status
from support_app.system_info import is_service_running
from support_app.tasks import TaskRunner
from support_app.version import __version__
from support_app.workers import (
    InitializeApp,
    InstallWorker,
    RustIdWorker,
    ServiceWorker,
    StartAppWorker,
)

logger = get_logger(__name__)


class MacrosoftBackend(QObject):
    """Local service status and actions exposed to QML."""

    showDialog = Signal(str, str, bool)
    progressChanged = Signal(float)
    themeChanged = Signal(bool)
    userTypeChanged = Signal(bool)
    appInstallationStatusChanged = Signal(str)
    appServiceStatusChanged = Signal(str)
    appInstallBtnEnabledChanged = Signal(bool)
    appStartBtnEnabledChanged = Signal(bool)
    appServiceBtnEnabledChanged = Signal(bool)
    appRustIdBtnEnabledChanged = Signal(bool)
    newLogAdded = Signal(str)
    rustIdChanged = Signal(str)
    accessCodeChanged = Signal(str)

    def __init__(self):
        super().__init__()
        self._user_type = app_config.get_user_type()
        self._is_user_admin = self._user_type == "lectoure"

        saved = settings.load_settings()
        self._is_dark_theme = True if saved.dark_theme is None else saved.dark_theme

        self._progress = 0
        self._running_progress = {}
        self._task_runner = TaskRunner(
            on_progress=self.update_progress,
            on_log=self.add_log,
            on_self_uninstall=self.quit_application,
            on_task_error=self._on_worker_error,
        )
        self._app_installation_status = Status.DISABLED
        self._app_service_status = Status.DISABLED
        self._is_app_install_btn_enabled = True
        self._is_app_start_btn_enabled = False
        self._is_app_service_btn_enabled = False
        self._is_app_rust_id_btn_enabled = False
        self._access_code = settings.DEFAULT_ACCESS_CODE
        self._rust_id = settings.DEFAULT_ACCESS_CODE
        self.app_init_thread = None

        self.app_init()

    # --- Properties -----------------------------------------------------
    @Property(str, constant=True)
    def app_version(self):
        return __version__

    is_user_lectoure = notifying_property(bool, "_is_user_admin", "userTypeChanged")
    is_dark_theme = notifying_property(bool, "_is_dark_theme", "themeChanged")
    progress = notifying_property(float, "_progress", "progressChanged")
    rust_id = notifying_property(str, "_rust_id", "rustIdChanged")
    access_code = notifying_property(str, "_access_code", "accessCodeChanged")
    app_installation_status = notifying_property(
        str, "_app_installation_status", "appInstallationStatusChanged"
    )
    app_service_status = notifying_property(
        str, "_app_service_status", "appServiceStatusChanged"
    )
    is_app_install_btn_enabled = notifying_property(
        bool, "_is_app_install_btn_enabled", "appInstallBtnEnabledChanged"
    )
    is_app_start_btn_enabled = notifying_property(
        bool, "_is_app_start_btn_enabled", "appStartBtnEnabledChanged"
    )
    is_app_service_btn_enabled = notifying_property(
        bool, "_is_app_service_btn_enabled", "appServiceBtnEnabledChanged"
    )
    is_app_rust_id_btn_enabled = notifying_property(
        bool, "_is_app_rust_id_btn_enabled", "appRustIdBtnEnabledChanged"
    )

    # --- Logging / support ----------------------------------------------
    @Slot(str)
    def add_log(self, message):
        logger.info("%s", message)
        self.newLogAdded.emit(message)

    @Slot()
    def copy_rust_id(self):
        QGuiApplication.clipboard().setText(self._rust_id)
        self.add_log(f"ID {self._rust_id} bolo skopírované do schránky.")

    @Slot()
    def create_diagnostics_bundle(self):
        summary = diagnostics.build_summary({
            "Generated": datetime.now().isoformat(timespec="seconds"),
            "App version": __version__,
            "Platform": platform.platform(),
            "User type": self._user_type,
            "Access code": self._access_code,
            "RustDesk ID": self._rust_id,
            "App installation": self._app_installation_status,
            "App service": self._app_service_status,
        })
        try:
            archive_path = diagnostics.create_diagnostics_archive(
                os.path.join(settings.APP_DATA_PATH, "diagnostics"),
                summary,
                log_files=log_files(),
            )
        except Exception as e:
            logger.exception("Could not create the diagnostics bundle")
            self.add_log(f"Diagnostický balík sa nepodarilo vytvoriť: {e}")
            self.showDialog.emit("Chyba", "Diagnostický balík sa nepodarilo vytvoriť.", False)
            return
        self.add_log(f"Diagnostický balík bol vytvorený: {archive_path}")
        self.showDialog.emit("Diagnostický balík", f"Vytvorený súbor:\n{archive_path}", True)

    @Slot()
    def toggle_theme(self):
        self.is_dark_theme = not self._is_dark_theme
        saved = settings.load_settings()
        saved.dark_theme = self._is_dark_theme
        try:
            settings.save_settings(saved)
        except Exception as e:
            logger.warning("Could not persist the theme preference: %s", e)
        self.add_log("Téma: tmavá." if self._is_dark_theme else "Téma: svetlá.")

    # --- Service actions -------------------------------------------------
    @Slot()
    def install_or_uninstall(self):
        self._disable_action_buttons()
        self._start_worker(
            task_name="installation",
            worker_class=InstallWorker,
            start_method_name="handle_install",
            finished_slot=self.on_installation_finished,
        )

    @Slot()
    def start_app(self):
        self._disable_action_buttons()
        self._start_worker(
            task_name="start_app",
            worker_class=StartAppWorker,
            start_method_name="start_app",
            finished_slot=self.on_start_app_finished,
        )

    @Slot()
    def toggle_service(self):
        method = "stop_service" if self.is_service_on() else "start_service"
        self._disable_action_buttons()
        self._start_worker(
            task_name="service",
            worker_class=ServiceWorker,
            start_method_name=method,
            finished_slot=self.on_toggle_service_finished,
        )

    @Slot()
    def get_rustid(self):
        self._is_app_rust_id_btn_enabled = False
        self._start_worker(
            task_name="rust_id",
            worker_class=RustIdWorker,
            start_method_name="run",
            finished_slot=self.on_get_rustid_finished,
        )

    @Slot()
    def refresh_status(self):
        installed = self.app_installation_status == Status.ENABLED
        self.app_service_status = (
            Status.ENABLED if installed and is_service_running(app_config.NAME) else Status.DISABLED
        )
        self.add_log("Stav služby bol obnovený.")

    # --- Worker results --------------------------------------------------
    @Slot(dict)
    def on_installation_finished(self, result):
        if result.get("app_installed"):
            self.app_installation_status = Status.ENABLED
            self.app_service_status = (
                Status.ENABLED if result.get("app_service_on") else Status.DISABLED
            )
            if result.get("rust_id"):
                self.rust_id = result["rust_id"]
            self.showDialog.emit(
                "Inštalácia Úspešná",
                "Aplikácia Macrosoft Connect bola úspešne nainštalovaná.",
                True,
            )
        else:
            self.app_installation_status = Status.DISABLED
            self.app_service_status = Status.DISABLED
            self.showDialog.emit(
                "Odinštalovanie Dokončené",
                "Aplikácia bola úspešne odinštalovaná.",
                True,
            )
        self._refresh_buttons()

    @Slot()
    def on_start_app_finished(self):
        self._refresh_buttons()

    @Slot()
    def on_toggle_service_finished(self):
        self.app_service_status = (
            Status.ENABLED if is_service_running(app_config.NAME) else Status.DISABLED
        )
        self._refresh_buttons()

    @Slot(dict)
    def on_get_rustid_finished(self, result):
        rust_id = result.get("rust_id")
        if rust_id:
            self.rust_id = rust_id
        self._refresh_buttons()

    def _refresh_buttons(self):
        installed = self.app_installation_status == Status.ENABLED
        self.is_app_install_btn_enabled = True
        self.is_app_start_btn_enabled = installed
        self.is_app_service_btn_enabled = installed
        self.is_app_rust_id_btn_enabled = installed

    def _disable_action_buttons(self):
        self.is_app_install_btn_enabled = False
        self.is_app_start_btn_enabled = False
        self.is_app_service_btn_enabled = False
        self.is_app_rust_id_btn_enabled = False

    # --- Progress / tasks ------------------------------------------------
    @Slot(float, str)
    def update_progress(self, value, process_name):
        self._running_progress[process_name] = value
        average = sum(self._running_progress.values()) / len(self._running_progress)
        self.progress = average
        if average == 100:
            self._running_progress = {}
            QTimer.singleShot(100, self.reset_progress)

    def reset_progress(self):
        if not self._running_progress:
            self.progress = 0

    def _start_worker(
        self, task_name, worker_class, start_method_name, finished_slot, worker_args=None
    ):
        self._task_runner.start(
            task_name,
            worker_class,
            start_method_name,
            finished_slot,
            worker_args=worker_args,
        )

    def _on_worker_error(self, task_name: str, error: BaseException) -> None:
        logger.error("Worker task %s failed: %s", task_name, error)
        self.add_log(f"Operácia zlyhala ({task_name}): {error}")
        self._refresh_buttons()
        self.showDialog.emit(
            "Chyba",
            "Operáciu sa nepodarilo dokončiť. Skontrolujte protokol aplikácie.",
            False,
        )

    # --- Initialization --------------------------------------------------
    def app_init(self):
        if self.app_init_thread and self.app_init_thread.isRunning():
            self.app_init_thread.quit()
            self.app_init_thread.wait()

        self.app_init_thread = QThread()
        worker = InitializeApp()
        worker.moveToThread(self.app_init_thread)
        self.app_init_thread.started.connect(worker.start)
        worker.complete.connect(self.on_app_init_complete)
        self._app_init_worker = worker
        self.app_init_thread.start()

    @Slot(dict)
    def on_app_init_complete(self, data):
        self.app_init_thread.quit()
        self.app_init_thread.wait()
        self.app_init_thread.deleteLater()
        self.app_init_thread = None
        self._app_init_worker.deleteLater()
        self._app_init_worker = None

        self.access_code = data["access_code"]
        self.rust_id = data["rust_id"]
        self.app_installation_status = (
            Status.ENABLED if data["is_app_installed"] else Status.DISABLED
        )
        self.app_service_status = (
            Status.ENABLED if data["is_app_service_running"] else Status.DISABLED
        )
        self._refresh_buttons()

    def is_service_on(self) -> bool:
        return is_service_running(app_config.NAME)

    @Slot()
    def quit_application(self):
        self.add_log("Aplikácia sa zatvára na základe požiadavky na odinštalovanie.")
        QGuiApplication.instance().quit()

    def cleanup(self):
        if self.app_init_thread and self.app_init_thread.isRunning():
            self.app_init_thread.quit()
            self.app_init_thread.wait()
