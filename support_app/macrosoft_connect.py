"""Paths, Windows service and executable helpers for Macrosoft Connect."""

import os
import subprocess

from support_app import app_config
from support_app.rust_service_manager import ServiceManager
from support_app.settings import DEFAULT_ACCESS_CODE

PROGRAM_FILES_DIR = r"C:\Program Files"


def app_install_dir() -> str:
    return os.path.join(PROGRAM_FILES_DIR, app_config.NAME)


def app_executable_path() -> str:
    return os.path.join(app_install_dir(), f"{app_config.EXE_NAME}.exe")


def uninstall_shortcut_path() -> str:
    return os.path.join(app_install_dir(), f"Uninstall {app_config.NAME}.lnk")


def service_binary_path() -> str:
    return f'"{app_executable_path()}" --service'


def create_service_manager() -> ServiceManager:
    return ServiceManager(
        service_name=f"{app_config.NAME}",
        display_name=f"{app_config.NAME} Service",
        binary_path=service_binary_path(),
    )


def query_rustdesk_id(app_path: str | None = None) -> str:
    """Return the installed executable's RustDesk id (or '' when empty)."""
    path = app_path or app_executable_path()
    result = subprocess.run(
        [path, "--get-id"],
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout.strip() if result.stdout else ""


def read_rustdesk_id() -> str:
    """Best-effort RustDesk id read that never raises."""
    path = app_executable_path()
    if not os.path.exists(path):
        return DEFAULT_ACCESS_CODE
    try:
        return query_rustdesk_id(path) or DEFAULT_ACCESS_CODE
    except Exception:
        return DEFAULT_ACCESS_CODE


def start_application() -> bool:
    """Launch the installed application hidden; True when started."""
    path = app_executable_path()
    if not os.path.exists(path):
        return False
    try:
        subprocess.Popen(
            [path],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        return True
    except Exception:
        return False


def installer_download_url() -> str:
    return f"{app_config.DOWNLOAD_BASE_URL}/{app_config.EXE_NAME}.exe"
