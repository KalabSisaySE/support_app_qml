import pytest

import support_app.backend as backend_module
from support_app.backend import MacrosoftBackend
from support_app.settings import AppSettings


@pytest.fixture
def backend(monkeypatch):
    monkeypatch.setattr(backend_module.settings, "load_settings", lambda: AppSettings())
    monkeypatch.setattr(backend_module, "is_service_running", lambda name: False)
    monkeypatch.setattr(MacrosoftBackend, "app_init", lambda self: None)
    return MacrosoftBackend()


def test_defaults(backend):
    assert backend.app_version == "2.0.0"
    assert backend.is_user_lectoure is True
    assert backend.is_dark_theme is True
    assert backend.app_installation_status == "disabled"
    assert backend.is_app_install_btn_enabled is True
    assert backend.is_app_start_btn_enabled is False


def test_install_disables_buttons_and_starts_worker(backend, monkeypatch):
    calls = []
    monkeypatch.setattr(backend, "_start_worker", lambda **kwargs: calls.append(kwargs))

    backend.install_or_uninstall()

    assert calls[0]["task_name"] == "installation"
    assert backend.is_app_install_btn_enabled is False
    assert backend.is_app_start_btn_enabled is False


def test_toggle_service_starts_when_stopped(backend, monkeypatch):
    calls = []
    monkeypatch.setattr(backend, "is_service_on", lambda: False)
    monkeypatch.setattr(backend, "_start_worker", lambda **kwargs: calls.append(kwargs))

    backend.toggle_service()

    assert calls[0]["start_method_name"] == "start_service"


def test_toggle_service_stops_when_running(backend, monkeypatch):
    calls = []
    monkeypatch.setattr(backend, "is_service_on", lambda: True)
    monkeypatch.setattr(backend, "_start_worker", lambda **kwargs: calls.append(kwargs))

    backend.toggle_service()

    assert calls[0]["start_method_name"] == "stop_service"


def test_installation_finished_updates_status(backend):
    backend.on_installation_finished(
        {"app_installed": True, "app_service_on": True, "rust_id": "123456"}
    )

    assert backend.app_installation_status == "enabled"
    assert backend.app_service_status == "enabled"
    assert backend.rust_id == "123456"
    assert backend.is_app_start_btn_enabled is True


def test_uninstallation_finished_disables_actions(backend):
    backend.on_installation_finished({"app_installed": False})

    assert backend.app_installation_status == "disabled"
    assert backend.is_app_start_btn_enabled is False
    assert backend.is_app_service_btn_enabled is False


def test_rust_id_result_updates_property(backend):
    backend.on_get_rustid_finished({"rust_id": "987654"})

    assert backend.rust_id == "987654"


def test_toggle_theme_persists(backend, monkeypatch):
    saved = []
    changes = []
    monkeypatch.setattr(backend_module.settings, "save_settings", saved.append)
    backend.themeChanged.connect(changes.append)

    backend.toggle_theme()

    assert backend.is_dark_theme is False
    assert changes == [False]
    assert saved and saved[0].dark_theme is False
