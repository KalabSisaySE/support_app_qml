from support_app import app_config
from support_app.settings import AppSettings


def test_identity_is_lazy():
    app_config.reset_identity_cache()
    assert "NAME" not in vars(app_config)
    assert "EXE_NAME" not in vars(app_config)


def test_identity_for_client(monkeypatch):
    monkeypatch.setattr(
        app_config, "get_user_type", lambda: "client"
    )
    app_config.reset_identity_cache()

    assert app_config.NAME == "MacrosoftConnectQuickSupport"
    assert app_config.EXE_NAME == "macrosoftconnectquicksupport"


def test_identity_for_lecturer(monkeypatch):
    monkeypatch.setattr(app_config, "get_user_type", lambda: "lectoure")
    app_config.reset_identity_cache()

    assert app_config.NAME == "MacrosoftConnect"
    assert app_config.EXE_NAME == "macrosoftconnect"


def test_user_type_comes_from_settings(monkeypatch):
    monkeypatch.setattr(
        app_config, "load_settings", lambda: AppSettings(user_type="client")
    )
    monkeypatch.delenv("USER_TYPE", raising=False)

    assert app_config.get_user_type() == "client"


def test_user_type_env_fallback(monkeypatch):
    monkeypatch.setattr(app_config, "load_settings", lambda: AppSettings())
    monkeypatch.setenv("USER_TYPE", "client")

    assert app_config.get_user_type() == "client"


def test_cloudflare_headers_are_optional(monkeypatch):
    monkeypatch.setattr(app_config, "CF_ACCESS_CLIENT_ID", "")
    monkeypatch.setattr(app_config, "CF_ACCESS_CLIENT_SECRET", "")

    assert app_config.get_cloudflare_headers() == {}
