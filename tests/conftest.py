import pytest

from support_app import app_config


@pytest.fixture(autouse=True)
def reset_identity():
    """Keep the lazily cached app identity from leaking into tests."""
    app_config.reset_identity_cache()
    yield
    app_config.reset_identity_cache()
