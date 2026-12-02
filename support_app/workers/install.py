"""Install and uninstall Macrosoft Connect."""

import ctypes
import os
import subprocess
import sys
import time
import urllib.request

from PySide6.QtCore import QObject, Signal, Slot

from support_app import app_config
from support_app.installer_verification import log_signature_result, verify_authenticode
from support_app.macrosoft_connect import (
    app_executable_path,
    create_service_manager,
    installer_download_url,
    read_rustdesk_id,
    start_application,
    uninstall_shortcut_path,
)
from support_app.settings import DEFAULT_ACCESS_CODE
from support_app.system_info import check_installation, is_app_running, is_service_running


class InstallWorker(QObject):
    """Download, install/uninstall Macrosoft Connect and manage its service."""

    progress_changed = Signal(float, str)
    log = Signal(str)
    finished = Signal(dict)
    selfUninstallTriggered = Signal()

    def __init__(self):
        super().__init__()
        self.result_data = {
            "app_installed": False,
            "app_service_on": False,
            "rust_id": DEFAULT_ACCESS_CODE,
        }
        self.manager = create_service_manager()
        self.process_name = "installation"

    @Slot()
    def handle_install(self):
        if check_installation():
            self.uninstall_app()
        else:
            self.install_app()

    def install_app(self):
        self.log.emit("Začínam proces inštalácie...")
        temp_dir = os.environ.get("TEMP", app_config.FALLBACK_DOWNLOAD_DIR)
        os.makedirs(temp_dir, exist_ok=True)
        installer_path = os.path.join(temp_dir, f"{app_config.EXE_NAME}.exe")

        try:
            request = urllib.request.Request(
                installer_download_url(),
                headers=app_config.get_cloudflare_headers(),
            )
            with urllib.request.urlopen(
                request, timeout=app_config.DOWNLOAD_TIMEOUT_SECONDS
            ) as response:
                total_size = int(response.getheader("Content-Length", "0"))
                with open(installer_path, "wb") as file:
                    downloaded = 0
                    while True:
                        buffer = response.read(8192)
                        if not buffer:
                            break
                        file.write(buffer)
                        downloaded += len(buffer)
                        if total_size > 0:
                            self.progress_changed.emit(
                                (downloaded * 75) / total_size, self.process_name
                            )
        except Exception as e:
            self.log.emit(f"Chyba pri sťahovaní súboru: {e}")
            self.finished.emit(self.result_data)
            return

        self.log.emit("Overujem digitálny podpis inštalátora...")
        signature = verify_authenticode(installer_path)
        log_signature_result(installer_path, signature)
        if signature is None:
            self.log.emit("Digitálny podpis inštalátora sa nepodarilo overiť.")
        elif signature.is_valid:
            self.log.emit("Digitálny podpis inštalátora je platný.")
        else:
            self.log.emit(f"Upozornenie: digitálny podpis je {signature.status}.")

        try:
            self.log.emit("Inštaluje sa Macrosoft Connect...")
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            startupinfo.wShowWindow = 0
            subprocess.Popen(
                [installer_path, "--silent-install"],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                stdin=subprocess.DEVNULL,
                startupinfo=startupinfo,
            )
            time.sleep(5)
            self.result_data["app_installed"] = True
            self.progress_changed.emit(80, self.process_name)

            self.result_data["app_service_on"] = self.start_service()
            self.progress_changed.emit(94, self.process_name)

            if check_installation():
                self.result_data["rust_id"] = read_rustdesk_id()
                self.log.emit(f"Vaše ID je: {self.result_data['rust_id']}")

            self.progress_changed.emit(100, self.process_name)
        except Exception as e:
            self.log.emit(f"Chyba počas inštalácie: {e}")

        self.finished.emit(self.result_data)

    def uninstall_app(self):
        uninstall_path = uninstall_shortcut_path()
        if not os.path.exists(uninstall_path):
            self.log.emit("Odinštalačný súbor nebol nájdený.")
            self.finished.emit(self.result_data)
            return

        try:
            result = ctypes.windll.shell32.ShellExecuteW(
                None, "open", uninstall_path, None, None, 0
            )
            if result <= 32:
                raise Exception(f"ShellExecuteW zlyhalo s kódom {result}")

            app_path = app_executable_path()
            start_time = time.time()
            while os.path.exists(app_path):
                if time.time() - start_time > 120:
                    self.log.emit("Odinštalácia trvá príliš dlho.")
                    break
                time.sleep(1)
            self.log.emit(f"{app_config.NAME} bol odinštalovaný úspešne.")

            if app_config.get_user_type() == "client" and getattr(sys, 'frozen', False):
                main_uninstaller = os.path.join(
                    os.path.dirname(sys.executable), "unins000.exe"
                )
                if os.path.exists(main_uninstaller):
                    self.log.emit("Spúšťanie odinštalácie hlavnej aplikácie...")
                    subprocess.Popen([main_uninstaller, "/SILENT"])
                    self.selfUninstallTriggered.emit()
                else:
                    self.log.emit("Odinštalačný program (unins000.exe) nebol nájdený.")
        except Exception as e:
            self.log.emit(f"Nepodarilo sa spustiť odinštalátor: {e}")

        self.finished.emit(self.result_data)

    def start_service(self) -> bool:
        try:
            service_name = app_config.NAME
            if is_service_running(service_name):
                self.log.emit("Služba je spustená...")
                return True
            if not check_installation():
                self.log.emit("Aplikácia nie je nainštalovaná.")
                return False
            if not is_app_running():
                self.log.emit("Aplikácia nie je spustená. Spúšťa sa aplikácia...")
                if not start_application():
                    self.log.emit("Nepodarilo sa automaticky spustiť aplikáciu...")
                    return False
            if not self.manager.is_service_installed():
                self.log.emit("Vytváranie služby...")
                self.manager.create_service()
            self.manager.start_service()
            self.log.emit(f"Služba {service_name} je spustená.")
            return True
        except Exception as e:
            self.log.emit(f"Nepodarilo sa spustiť službu {app_config.NAME}., {e}")
            return False
