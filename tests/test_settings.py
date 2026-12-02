import json
import sys

from support_app import settings


def test_extract_installer_code():
    assert settings.extract_installer_code(
        "Installer Path: MacrosoftSupportInstaller_ABC123_.exe"
    ) == "ABC123"
    assert settings.extract_installer_code("unrelated.txt") is None


def test_load_settings_missing_file(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "CONFIG_FILE_PATH", str(tmp_path / "missing.json"))
    loaded = settings.load_settings()
    assert loaded.user_type is None
    assert loaded.dark_theme is None


def test_load_settings_reads_user_type_and_theme(tmp_path, monkeypatch):
    config = tmp_path / "config.json"
    config.write_text(
        json.dumps({"user_type": "client", "dark_theme": False}), encoding="utf-8"
    )
    monkeypatch.setattr(settings, "CONFIG_FILE_PATH", str(config))

    loaded = settings.load_settings()

    assert loaded.user_type == "client"
    assert loaded.dark_theme is False


def test_load_settings_migrates_legacy_is_lectoure(tmp_path, monkeypatch):
    config = tmp_path / "config.json"
    config.write_text(json.dumps({"is_lectoure": False}), encoding="utf-8")
    monkeypatch.setattr(settings, "CONFIG_FILE_PATH", str(config))

    assert settings.load_settings().user_type == "client"


def test_load_settings_ignores_invalid_values(tmp_path, monkeypatch):
    config = tmp_path / "config.json"
    config.write_text(json.dumps({"user_type": "admin", "dark_theme": "yes"}), encoding="utf-8")
    monkeypatch.setattr(settings, "CONFIG_FILE_PATH", str(config))

    loaded = settings.load_settings()
    assert loaded.user_type is None
    assert loaded.dark_theme is None


def test_save_settings_preserves_unknown_keys(tmp_path, monkeypatch):
    config = tmp_path / "config.json"
    config.write_text(json.dumps({"unrelated": 42, "is_lectoure": True}), encoding="utf-8")
    monkeypatch.setattr(settings, "CONFIG_FILE_PATH", str(config))

    settings.save_settings(settings.AppSettings(user_type="lectoure", dark_theme=True))

    data = json.loads(config.read_text(encoding="utf-8"))
    assert data == {"unrelated": 42, "user_type": "lectoure", "dark_theme": True}
    assert "is_lectoure" not in data


def test_save_login_info_and_get_access_code(tmp_path, monkeypatch):
    monkeypatch.setattr(sys, "argv", [str(tmp_path / "MacrosoftSupport.exe")])

    settings.save_login_info("CODE42")

    contents = (tmp_path / settings.INSTALLER_PATH_FILE_NAME).read_text(encoding="utf-8")
    assert contents == "Installer Path: MacrosoftSupportInstaller_CODE42_.exe\n"
    assert settings.get_access_code() == "CODE42"
