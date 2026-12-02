"""Application configuration and locally-resolved identity.

The clean edition has no online identity service: the user type comes from
``config.json`` or the ``USER_TYPE`` environment variable, defaulting to a
lecturer installation.
"""

import os

from support_app.settings import (
    APP_DATA_PATH,
    CONFIG_FILE_PATH,
    DEFAULT_ACCESS_CODE,
    INSTALLER_PATH_FILE_NAME,
    extract_installer_code,
    get_access_code,
    load_settings,
    save_login_info,
)

__all__ = [
    "APP_DATA_PATH",
    "APP_ROOT_PATH",
    "CF_ACCESS_CLIENT_ID",
    "CF_ACCESS_CLIENT_SECRET",
    "CONFIG_FILE_PATH",
    "DEFAULT_ACCESS_CODE",
    "DOWNLOAD_BASE_URL",
    "DOWNLOAD_TIMEOUT_SECONDS",
    "FALLBACK_DOWNLOAD_DIR",
    "INSTALLER_PATH_FILE_NAME",
    "extract_installer_code",
    "get_access_code",
    "get_cloudflare_headers",
    "get_user_type",
    "load_settings",
    "reset_identity_cache",
    "save_login_info",
]

APP_ROOT_PATH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FALLBACK_DOWNLOAD_DIR = os.path.join(APP_ROOT_PATH, "downloads")

# Adjustable at build/deploy time without storing credentials in source.
DOWNLOAD_BASE_URL = os.getenv(
    "MACROSOFT_DOWNLOAD_BASE_URL",
    "https://cloud.macrosoft.sk/support_app",
)
CF_ACCESS_CLIENT_ID = os.getenv("CF_ACCESS_CLIENT_ID", "")
CF_ACCESS_CLIENT_SECRET = os.getenv("CF_ACCESS_CLIENT_SECRET", "")
DOWNLOAD_TIMEOUT_SECONDS = 30.0

DEFAULT_USER_TYPE = "lectoure"


def get_cloudflare_headers() -> dict[str, str]:
    """Optional Cloudflare service-token headers for the download endpoint."""
    if CF_ACCESS_CLIENT_ID and CF_ACCESS_CLIENT_SECRET:
        return {
            "cf-access-client-id": CF_ACCESS_CLIENT_ID,
            "cf-access-client-secret": CF_ACCESS_CLIENT_SECRET,
        }
    return {}


def get_user_type() -> str:
    """Resolve the local user type (no network call)."""
    saved = load_settings()
    if saved.user_type in ("lectoure", "client"):
        return saved.user_type
    env_type = os.getenv("USER_TYPE")
    if env_type in ("lectoure", "client"):
        return env_type
    return DEFAULT_USER_TYPE


# --- Lazy application identity ---------------------------------------------
_USER_TYPE = None


def _resolve_identity() -> str:
    global _USER_TYPE
    if _USER_TYPE is None:
        user_type = get_user_type()
        if user_type == "client":
            globals()["NAME"] = "MacrosoftConnectQuickSupport"
            globals()["EXE_NAME"] = "macrosoftconnectquicksupport"
        else:
            globals()["NAME"] = "MacrosoftConnect"
            globals()["EXE_NAME"] = "macrosoftconnect"
        _USER_TYPE = user_type
    return _USER_TYPE


def reset_identity_cache() -> None:
    """Drop the cached identity (tests / runtime mode changes)."""
    global _USER_TYPE
    _USER_TYPE = None
    globals().pop("NAME", None)
    globals().pop("EXE_NAME", None)


def __getattr__(name):
    if name in ("NAME", "EXE_NAME"):
        _resolve_identity()
        return globals()[name]
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
