"""Unit tests for the unified configuration entry point (FDS-42).

Covers ``get_config`` and ``get_required_config`` from
``src.shared.config``.
"""

from __future__ import annotations

import pytest

from src.shared.config import get_config, get_required_config
from src.shared.errors.app_error import AppError

# ---------------------------------------------------------------------------
# Fixture: reset the secret cache before each test so tests do not interfere
# with each other.
# ---------------------------------------------------------------------------


@pytest.fixture(autouse=True)
def _reset_secret_cache() -> None:
    import src.shared.config.secrets as _secrets

    _secrets._secret_cache = None


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _patch_secret(monkeypatch: pytest.MonkeyPatch, values: dict) -> None:
    """Make ``get_service_secret`` return *values*."""

    def _fake() -> dict:
        return values

    monkeypatch.setattr("src.shared.config.get_service_secret", _fake)


# ---------------------------------------------------------------------------
# 1. value present only in the environment -> returned
# ---------------------------------------------------------------------------


def test_get_config_env_only(monkeypatch: pytest.MonkeyPatch) -> None:
    _patch_secret(monkeypatch, {})
    monkeypatch.setenv("MY_KEY", "from-env")
    assert get_config("MY_KEY") == "from-env"


def test_get_required_config_env_only(monkeypatch: pytest.MonkeyPatch) -> None:
    _patch_secret(monkeypatch, {})
    monkeypatch.setenv("MY_KEY", "from-env")
    assert get_required_config("MY_KEY") == "from-env"


# ---------------------------------------------------------------------------
# 2. value present only in the secret -> returned
# ---------------------------------------------------------------------------


def test_get_config_secret_only(monkeypatch: pytest.MonkeyPatch) -> None:
    _patch_secret(monkeypatch, {"MY_KEY": "from-secret"})
    monkeypatch.delenv("MY_KEY", raising=False)
    assert get_config("MY_KEY") == "from-secret"


def test_get_required_config_secret_only(monkeypatch: pytest.MonkeyPatch) -> None:
    _patch_secret(monkeypatch, {"MY_KEY": "from-secret"})
    monkeypatch.delenv("MY_KEY", raising=False)
    assert get_required_config("MY_KEY") == "from-secret"


# ---------------------------------------------------------------------------
# 3. value present in both -> the secret wins
# ---------------------------------------------------------------------------


def test_get_config_secret_wins(monkeypatch: pytest.MonkeyPatch) -> None:
    _patch_secret(monkeypatch, {"MY_KEY": "from-secret"})
    monkeypatch.setenv("MY_KEY", "from-env")
    assert get_config("MY_KEY") == "from-secret"


def test_get_required_config_secret_wins(monkeypatch: pytest.MonkeyPatch) -> None:
    _patch_secret(monkeypatch, {"MY_KEY": "from-secret"})
    monkeypatch.setenv("MY_KEY", "from-env")
    assert get_required_config("MY_KEY") == "from-secret"


# ---------------------------------------------------------------------------
# 4. value blank or whitespace in both -> get_config returns the default
# ---------------------------------------------------------------------------


def test_get_config_blank_default(monkeypatch: pytest.MonkeyPatch) -> None:
    _patch_secret(monkeypatch, {"MY_KEY": ""})
    monkeypatch.setenv("MY_KEY", "")
    assert get_config("MY_KEY") is None
    assert get_config("MY_KEY", "fallback") == "fallback"


def test_get_config_whitespace_default(monkeypatch: pytest.MonkeyPatch) -> None:
    _patch_secret(monkeypatch, {"MY_KEY": "   "})
    monkeypatch.setenv("MY_KEY", "   ")
    assert get_config("MY_KEY") is None
    assert get_config("MY_KEY", "fallback") == "fallback"


# ---------------------------------------------------------------------------
# 5. value missing -> get_required_config raises AppError 500
# ---------------------------------------------------------------------------


def test_get_required_config_missing_raises(monkeypatch: pytest.MonkeyPatch) -> None:
    _patch_secret(monkeypatch, {})
    monkeypatch.delenv("MY_KEY", raising=False)
    with pytest.raises(AppError) as exc:
        get_required_config("MY_KEY")
    assert exc.value.status_code == 500
    assert exc.value.code == "CONFIGURATION_ERROR"
    assert "MY_KEY" in exc.value.message


def test_get_required_config_blank_raises(monkeypatch: pytest.MonkeyPatch) -> None:
    _patch_secret(monkeypatch, {"MY_KEY": ""})
    monkeypatch.setenv("MY_KEY", "")
    with pytest.raises(AppError) as exc:
        get_required_config("MY_KEY")
    assert exc.value.status_code == 500
    assert exc.value.code == "CONFIGURATION_ERROR"


# ---------------------------------------------------------------------------
# 6. SERVICE_SECRET_ARN and AWS_REGION are never read from the secret
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("bootstrap_var", ["SERVICE_SECRET_ARN", "AWS_REGION"])
def test_bootstrap_vars_never_from_secret(
    monkeypatch: pytest.MonkeyPatch, bootstrap_var: str
) -> None:
    """Put a value in the secret — it must be ignored for bootstrap vars."""
    _patch_secret(monkeypatch, {bootstrap_var: "value-from-secret"})
    monkeypatch.setenv(bootstrap_var, "value-from-env")
    assert get_config(bootstrap_var) == "value-from-env"


@pytest.mark.parametrize("bootstrap_var", ["SERVICE_SECRET_ARN", "AWS_REGION"])
def test_bootstrap_vars_env_only_when_secret_has_value(
    monkeypatch: pytest.MonkeyPatch, bootstrap_var: str
) -> None:
    """Even when the secret has the key, a missing env var returns default."""
    _patch_secret(monkeypatch, {bootstrap_var: "secret-val"})
    monkeypatch.delenv(bootstrap_var, raising=False)
    assert get_config(bootstrap_var) is None
    assert get_config(bootstrap_var, "fallback") == "fallback"


# ---------------------------------------------------------------------------
# 7. get_service_secret raising RuntimeError -> AppError 500
# ---------------------------------------------------------------------------


def test_secret_runtime_error_propagates(monkeypatch: pytest.MonkeyPatch) -> None:
    """When the secret is unreachable, get_required_config must fail cleanly."""

    def _raise() -> dict:
        raise RuntimeError("Simulated secret load failure")

    monkeypatch.setattr("src.shared.config.get_service_secret", _raise)
    monkeypatch.delenv("MY_KEY", raising=False)

    with pytest.raises(AppError) as exc:
        get_required_config("MY_KEY")
    assert exc.value.status_code == 500
    assert exc.value.code == "CONFIGURATION_ERROR"


def test_secret_runtime_error_in_get_config(monkeypatch: pytest.MonkeyPatch) -> None:
    """get_config also propagates the error when the secret is broken."""

    def _raise() -> dict:
        raise RuntimeError("Simulated secret load failure")

    monkeypatch.setattr("src.shared.config.get_service_secret", _raise)
    monkeypatch.delenv("MY_KEY", raising=False)

    with pytest.raises(AppError) as exc:
        get_config("MY_KEY")
    assert exc.value.status_code == 500
    assert exc.value.code == "CONFIGURATION_ERROR"
