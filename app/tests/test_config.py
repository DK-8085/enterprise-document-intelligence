
from app.core.config import Settings


def test_validate_default_settings():
    settings = Settings(
        _env_file=None,
        database_url="postgresql+psycopg://test:test@localhost/test_db",
    )

    assert settings.app_name == "Enterprise Document Intelligence"
    assert settings.environment == "development"
    assert settings.debug is True
    assert settings.api_version == "v1"


def test_validate_with_custom_settings():
    settings = Settings(
        _env_file=None,
        app_name="Test Application",
        environment="testing",
        debug=False,
        api_version="v2",
        database_url="postgresql+psycopg://test:test@localhost/test_db",
    )

    assert settings.app_name == "Test Application"
    assert settings.environment == "testing"
    assert settings.debug is False
    assert settings.api_version == "v2"
