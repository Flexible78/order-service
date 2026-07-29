"""Single entry point for runtime configuration.

Callers ask for a name and do not care where the value is stored.
Resolution order: the service secret (AWS Secrets Manager) first, then the
process environment. Bootstrap variables are environment-only, because the
secret cannot be located without them.
"""

import logging
import os

from src.shared.config.secrets import get_service_secret
from src.shared.errors.app_error import AppError

logger = logging.getLogger(__name__)

# Cannot come from the secret: they are needed to find and read the secret.
BOOTSTRAP_VARS = frozenset({"SERVICE_SECRET_ARN", "AWS_REGION"})


def _from_secret(name: str) -> str | None:
    """Return the value of *name* from the service secret, or ``None``.

    Raises:
        AppError(500, "CONFIGURATION_ERROR"): when the secret exists
            (``SERVICE_SECRET_ARN`` is set) but cannot be read.
    """
    try:
        secret = get_service_secret()
    except RuntimeError as exc:
        raise AppError(
            500,
            "CONFIGURATION_ERROR",
            "Failed to load service secret",
        ) from exc
    return secret.get(name)


def get_config(name: str, default: str | None = None) -> str | None:
    """Return a configuration value, or *default* when it is not set anywhere.

    Resolution order: secret first, then the process environment.
    Bootstrap variables (``SERVICE_SECRET_ARN``, ``AWS_REGION``) are only ever
    read from the environment because the secret cannot be located without them.

    Blank and whitespace-only values are treated as "not set".
    """
    # Bootstrap variables are environment-only by necessity.
    if name in BOOTSTRAP_VARS:
        value = os.environ.get(name, "")
        return value.strip() or default

    # 1. Try the service secret.
    secret_value = _from_secret(name)
    if secret_value is not None and secret_value.strip():
        return secret_value

    # 2. Fall back to the process environment.
    env_value = os.environ.get(name, "")
    if env_value.strip():
        return env_value

    return default


def get_required_config(name: str) -> str:
    """Return a non-empty configuration value or raise ``AppError``.

    Same resolution order as :func:`get_config`.  When the value is missing
    in both locations the function raises ``AppError(500,
    "CONFIGURATION_ERROR", ...)`` so every handler gets a consistent,
    structured error shape.
    """
    value = get_config(name)
    if not value:
        raise AppError(
            500,
            "CONFIGURATION_ERROR",
            f"Configuration value {name!r} is not set",
        )
    return value
