import subprocess

from support_app import app_config, macrosoft_connect
from support_app.settings import DEFAULT_ACCESS_CODE


def test_paths_use_identity(monkeypatch):
    monkeypatch.setattr(app_config, "get_user_type", lambda: "lectoure")
    app_config.reset_identity_cache()

    assert macrosoft_connect.app_install_dir() == r"C:\Program Files\MacrosoftConnect"
    assert macrosoft_connect.app_executable_path().endswith("macrosoftconnect.exe")
    assert macrosoft_connect.uninstall_shortcut_path().endswith("Uninstall MacrosoftConnect.lnk")
    assert macrosoft_connect.service_binary_path().endswith('--service')


def test_service_manager_uses_identity(monkeypatch):
    monkeypatch.setattr(app_config, "get_user_type", lambda: "client")
    app_config.reset_identity_cache()

    manager = macrosoft_connect.create_service_manager()

    assert manager.service_name == "MacrosoftConnectQuickSupport"
    assert manager.display_name == "MacrosoftConnectQuickSupport Service"


def test_read_rustdesk_id_requires_installation(monkeypatch):
    monkeypatch.setattr(macrosoft_connect.os.path, "exists", lambda path: False)

    assert macrosoft_connect.read_rustdesk_id() == DEFAULT_ACCESS_CODE


def test_read_rustdesk_id(monkeypatch):
    monkeypatch.setattr(macrosoft_connect.os.path, "exists", lambda path: True)
    monkeypatch.setattr(macrosoft_connect, "query_rustdesk_id", lambda path: "123456")

    assert macrosoft_connect.read_rustdesk_id() == "123456"


def test_read_rustdesk_id_handles_failure(monkeypatch):
    monkeypatch.setattr(macrosoft_connect.os.path, "exists", lambda path: True)

    def boom(path):
        raise OSError("failed")

    monkeypatch.setattr(macrosoft_connect, "query_rustdesk_id", boom)

    assert macrosoft_connect.read_rustdesk_id() == DEFAULT_ACCESS_CODE


def test_start_application_requires_installation(monkeypatch):
    monkeypatch.setattr(macrosoft_connect.os.path, "exists", lambda path: False)

    assert macrosoft_connect.start_application() is False


def test_start_application(monkeypatch):
    calls = []
    monkeypatch.setattr(macrosoft_connect.os.path, "exists", lambda path: True)
    monkeypatch.setattr(subprocess, "Popen", lambda *a, **kw: calls.append((a, kw)))

    assert macrosoft_connect.start_application() is True
    assert calls


def test_installer_url_uses_download_base(monkeypatch):
    monkeypatch.setattr(app_config, "get_user_type", lambda: "lectoure")
    app_config.reset_identity_cache()
    monkeypatch.setattr(app_config, "DOWNLOAD_BASE_URL", "https://example.test/app")

    assert macrosoft_connect.installer_download_url() == "https://example.test/app/macrosoftconnect.exe"
