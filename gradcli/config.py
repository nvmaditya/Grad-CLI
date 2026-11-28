# SPDX-License-Identifier: GPL-3.0-only
"""Every environment variable GradCLI reads, in one place.

Values are read when a command runs, not when a module is imported, so a
test or a wrapper script can change them between calls. ``.env.example``
documents the same list; ``tests/test_config.py`` keeps the two in step.

GradCLI used to be called GradBot. Each ``GRADCLI_*`` variable that is unset
falls back to its old ``GRADBOT_*`` name (see ``env_value``), so shells and
course instructions written before the rename keep working.
"""

from __future__ import annotations

import os
import re
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from gradcli.errors import UserError

# The public demo course. It is a separate repo that still carries the old name.
DEFAULT_PUBLIC_REPO = "nvmaditya/gradbot-course-samples"
DEFAULT_GITHUB_URL = "https://github.com"
DEFAULT_GITHUB_API_URL = "https://api.github.com"


@dataclass(frozen=True, slots=True)
class Variable:
    name: str
    needed_by: str          # the commands that read it
    required: bool          # True: those commands stop without it
    default: str | None
    description: str


VARIABLES: tuple[Variable, ...] = (
    Variable("GRADCLI_PUBLIC_REPO", "grade run", False, DEFAULT_PUBLIC_REPO,
             "Public samples repo for practice: owner/repo on GitHub, a git URL, or a local path."),
    Variable("GRADCLI_LOCAL_DIR", "grade run", False, "~/.gradcli/local",
             "Where practice clones are cached."),
    Variable("GRADCLI_CONFIG_DIR", "grade login, grade submit", False, "~/.gradcli",
             "Where the login token is stored."),
    Variable("GRADCLI_CLIENT_ID", "grade login", True, None,
             "Client id of the course's GitHub OAuth app (device flow, scope read:user)."),
    Variable("GRADCLI_SUBMIT_URL", "grade submit", True, None,
             "HTTPS endpoint of the course App that receives a submission zip."),
    Variable("GRADCLI_APP_TOKEN", "grade roster add, grade reset", True, None,
             "Faculty GitHub token. Never give this to students."),
    Variable("GRADCLI_SUBMISSIONS_REPO", "grade reset", True, None,
             "owner/repo that holds the one-submit slot refs."),
    Variable("GRADCLI_GITHUB_URL", "grade login", False, DEFAULT_GITHUB_URL,
             "GitHub web URL. Change it for GitHub Enterprise Server."),
    Variable("GRADCLI_GITHUB_API_URL", "grade roster add, grade reset", False, DEFAULT_GITHUB_API_URL,
             "GitHub REST API URL. Change it for GitHub Enterprise Server."),
    Variable("NO_COLOR", "all commands", False, None,
             "Any value turns off coloured output (https://no-color.org)."),
)

ENV_PREFIX = "GRADCLI_"
LEGACY_ENV_PREFIX = "GRADBOT_"  # read only as a fallback, by env_value()
_OWNER_REPO = re.compile(r"^[A-Za-z0-9_.][A-Za-z0-9_.-]*/[A-Za-z0-9_.-]+$")
_URL_PREFIXES = ("https://", "http://", "ssh://", "git://", "file://", "git@")


class ConfigError(UserError):
    """A required setting is missing or malformed."""


@dataclass(frozen=True, slots=True)
class Settings:
    public_repo: str
    local_dir: Path
    config_dir: Path
    client_id: str | None
    submit_url: str | None
    app_token: str | None
    submissions_repo: str | None
    github_url: str = DEFAULT_GITHUB_URL
    github_api_url: str = DEFAULT_GITHUB_API_URL

    @property
    def token_file(self) -> Path:
        return self.config_dir / "github_token"


def load(environ: Mapping[str, str] | None = None) -> Settings:
    env = os.environ if environ is None else environ
    home = Path.home() / ".gradcli"
    return Settings(
        public_repo=_public_repo(env_value("GRADCLI_PUBLIC_REPO", env) or DEFAULT_PUBLIC_REPO),
        local_dir=Path(env_value("GRADCLI_LOCAL_DIR", env) or home / "local").expanduser(),
        config_dir=Path(env_value("GRADCLI_CONFIG_DIR", env) or home).expanduser(),
        client_id=env_value("GRADCLI_CLIENT_ID", env),
        submit_url=env_value("GRADCLI_SUBMIT_URL", env),
        app_token=env_value("GRADCLI_APP_TOKEN", env),
        submissions_repo=env_value("GRADCLI_SUBMISSIONS_REPO", env),
        github_url=(env_value("GRADCLI_GITHUB_URL", env) or DEFAULT_GITHUB_URL).rstrip("/"),
        github_api_url=(env_value("GRADCLI_GITHUB_API_URL", env) or DEFAULT_GITHUB_API_URL).rstrip("/"),
    )


def env_value(name: str, environ: Mapping[str, str] | None = None) -> str | None:
    """The value of ``name`` with spaces stripped; None when it is unset or blank.

    An unset or blank ``GRADCLI_X`` falls back to the legacy ``GRADBOT_X``
    (the product's old name), so existing setups keep working.
    """
    env = os.environ if environ is None else environ
    value = env.get(name, "").strip()
    if not value and name.startswith(ENV_PREFIX):
        value = env.get(LEGACY_ENV_PREFIX + name.removeprefix(ENV_PREFIX), "").strip()
    return value or None


def require(value: str | None, name: str, why: str) -> str:
    """Return ``value`` or stop with a message that names the variable and why it's needed."""
    if not value:
        raise ConfigError(f"{name} is not set. {why}")
    return value


def require_owner_repo(value: str | None, name: str, why: str) -> str:
    """Like require(), and the value must be owner/repo."""
    value = require(value, name, why)
    if not is_owner_repo(value):
        raise ConfigError(f"{name} is '{value}'. It must be owner/repo, for example acme/course-submissions.")
    return value


def is_owner_repo(value: str) -> bool:
    return bool(_OWNER_REPO.match(value)) and ".." not in value


def is_url_or_path(value: str) -> bool:
    return value.startswith(_URL_PREFIXES) or Path(value).is_absolute()


def _public_repo(value: str) -> str:
    if is_owner_repo(value) or is_url_or_path(value):
        return value
    raise ConfigError(
        f"GRADCLI_PUBLIC_REPO is '{value}'. It must be owner/repo "
        f"(for example {DEFAULT_PUBLIC_REPO}), a git URL, or an absolute path."
    )
