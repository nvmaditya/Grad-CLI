"""Shared fixtures. Every test runs with a clean GRADCLI_* environment."""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from gradcli.config import ENV_PREFIX, LEGACY_ENV_PREFIX

# Both prefixes: an unset GRADCLI_* variable falls back to the legacy name.
_OUR_PREFIXES = (ENV_PREFIX, LEGACY_ENV_PREFIX)

# The developer's real settings, captured before any test strips them.
# Only the live smoke tests (tests/test_live.py) read this.
REAL_ENV: dict[str, str] = {
    key: value for key, value in os.environ.items() if key.startswith(_OUR_PREFIXES)
}


@pytest.fixture(autouse=True)
def _isolated_gradcli_env(tmp_path_factory: pytest.TempPathFactory, monkeypatch: pytest.MonkeyPatch):
    """Keep tests off the developer's real config, token, and clone cache."""
    for key in list(os.environ):
        if key.startswith(_OUR_PREFIXES) or key == "NO_COLOR":
            monkeypatch.delenv(key, raising=False)
    home = tmp_path_factory.mktemp("gradcli-home")
    monkeypatch.setenv("GRADCLI_CONFIG_DIR", str(home))
    monkeypatch.setenv("GRADCLI_LOCAL_DIR", str(home / "local"))
    yield home


@pytest.fixture
def gradcli_home(_isolated_gradcli_env: Path) -> Path:
    """The per-test config directory (GRADCLI_CONFIG_DIR)."""
    return _isolated_gradcli_env
