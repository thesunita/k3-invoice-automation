import pytest

from k3.config import Settings


def test_settings_read_env_prefix(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("K3_ENV", "ci")
    monkeypatch.setenv("K3_LLM_API_KEY", "dummy-test-value")

    settings = Settings(_env_file=None)

    assert settings.env == "ci"
    # The secret is usable but never printed.
    assert settings.llm_api_key.get_secret_value() == "dummy-test-value"
    assert "dummy-test-value" not in repr(settings)


def test_settings_reject_unknown_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("K3_ENV", "production")

    with pytest.raises(ValueError):
        Settings(_env_file=None)
