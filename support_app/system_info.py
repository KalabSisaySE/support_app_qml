"""Windows process, service and installation checks."""

import ctypes
import os

import psutil

from support_app import app_config
from support_app.logging_setup import get_logger

logger = get_logger(__name__)


def is_app_running() -> bool:
    """True when the installed Macrosoft Connect process is running."""
    process_name = f"{app_config.EXE_NAME}.exe"
    for proc in psutil.process_iter(['name']):
        try:
            if proc.info['name'] and process_name.lower() == proc.info['name'].lower():
                return True
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass
    return False


def is_service_running(service_name: str) -> bool:
    try:
        service = psutil.win_service_get(service_name)
        return service.status() == 'running'
    except psutil.NoSuchProcess:
        return False
    except Exception as e:
        logger.debug("Could not query service %s: %s", service_name, e)
        return False


def is_user_admin() -> bool:
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception as e:
        logger.debug("Could not determine admin state: %s", e)
        return False


def check_installation() -> bool:
    """True when the Macrosoft Connect executable exists in Program Files."""
    from support_app.macrosoft_connect import app_executable_path
    return os.path.exists(app_executable_path())
