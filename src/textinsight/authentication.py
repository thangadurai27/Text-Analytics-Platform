"""Configurable public demo authentication helper for TextInsight Pro.

Note: This module provides lightweight session gating for public demonstration
and academic evaluation. It is NOT intended as enterprise-grade IAM.
"""

from __future__ import annotations

import hashlib
import hmac
import os
from collections.abc import Mapping
from dataclasses import dataclass

from textinsight.config import load_settings

PUBLIC_DEMO_USERNAME = "demo"
# SHA-256 hex digest of the public evaluator password ("TextInsight@2026").
PUBLIC_DEMO_PASSWORD_SHA256 = (
    "68329b746f40ec5c6252383619f20802f5420fc1327bfbb5f4df62dd8a27105a"
)


@dataclass(frozen=True)
class AuthConfig:
    """Resolved authentication configuration."""

    enabled: bool
    username: str
    password_sha256: str
    using_custom_credentials: bool


def hash_password(password: str) -> str:
    """Compute a SHA-256 hex digest for a password string."""
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def _resolve_secret(
    key: str,
    secrets: Mapping[str, object] | None = None,
) -> str | None:
    """Read a configuration key from environment variables or Streamlit secrets."""
    env_val = os.getenv(key)
    if env_val is not None and env_val.strip() != "":
        return env_val.strip()
    if secrets is not None and key in secrets:
        secret_val = str(secrets[key]).strip()
        if secret_val:
            return secret_val
    return None


def load_auth_config(secrets: Mapping[str, object] | None = None) -> AuthConfig:
    """Load authentication settings from environment variables or Streamlit secrets."""
    settings = load_settings(secrets=secrets)
    custom_username = _resolve_secret("TEXTINSIGHT_DEMO_USERNAME", secrets)
    custom_hash = _resolve_secret("TEXTINSIGHT_DEMO_PASSWORD_HASH", secrets)
    custom_plain = _resolve_secret("TEXTINSIGHT_DEMO_PASSWORD", secrets)

    username = custom_username or PUBLIC_DEMO_USERNAME

    if custom_hash:
        password_hash = custom_hash.lower()
        using_custom = True
    elif custom_plain:
        password_hash = hash_password(custom_plain)
        using_custom = True
    else:
        password_hash = PUBLIC_DEMO_PASSWORD_SHA256
        using_custom = bool(custom_username and custom_username != PUBLIC_DEMO_USERNAME)

    return AuthConfig(
        enabled=settings.auth_enabled,
        username=username,
        password_sha256=password_hash,
        using_custom_credentials=using_custom,
    )


def verify_credentials(
    username: str,
    password: str,
    secrets: Mapping[str, object] | None = None,
) -> tuple[bool, str]:
    """Validate submitted login credentials against configured hash digests.

    Returns:
        Tuple of (is_valid, status_message).
    """
    config = load_auth_config(secrets=secrets)
    if not config.enabled:
        return True, "Demo authentication is disabled for this deployment."

    clean_user = username.strip() if isinstance(username, str) else ""
    if not clean_user:
        return False, "Please enter a username."
    if not isinstance(password, str) or not password:
        return False, "Please enter a password."

    user_matches = hmac.compare_digest(clean_user, config.username)
    submitted_hash = hash_password(password)
    pass_matches = hmac.compare_digest(submitted_hash, config.password_sha256)

    if user_matches and pass_matches:
        return True, "Signed in successfully."

    return False, "Invalid username or password. Please check the demo credentials and try again."
