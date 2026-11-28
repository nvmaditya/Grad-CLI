"""GradCLI was called GradBot. Checks files and settings written for the old name still work.

The public demo course (nvmaditya/gradbot-course-samples) is a separate repo
whose checks say ``import gradbot`` and whose instructions set ``GRADBOT_*``
variables, so these shims keep it grading.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

import gradcli
import gradcli.api
from gradcli.compiler import compile_solution
from gradcli.config import env_value, load
from gradcli.loader import load_checks
from gradcli.runner import run_suite
from tests.samples_repo import TWO_SUM_SOLUTION, SamplesRepo, write_problem

ADD_SOLUTION = "a, b = map(int, input().split())\nprint(a + b)\n"

# Written the way checks were written before the rename.
LEGACY_CHECKS = """\
import gradbot
from gradbot.api import CheckFailure

@gradbot.check("adds two numbers", points=2)
def adds():
    gradbot.expect_output(gradbot.run(input="2 3\\n").stdout, "5")

@gradbot.check("fails on purpose", depends_on="adds", points=1)
def fails():
    raise CheckFailure("wrong", hint="hint from a legacy checks file")
"""

LEGACY_TWO_SUM_CHECKS = """\
import gradbot

@gradbot.check("basic", points=1, hint="Use a hash map")
def test_basic():
    gradbot.expect_output(gradbot.run(input="4\\n2 7 11 15\\n9\\n").stdout, "0 1")
"""


# ── import gradbot ────────────────────────────────────────────────────


def _grade_legacy_suite(tmp_path: Path):
    suite = tmp_path / "suite"
    suite.mkdir()
    (suite / "suite.yaml").write_text('problem:\n  name: "Add"\n  topic: "Basics"\n', encoding="utf-8")
    (suite / "checks.py").write_text(LEGACY_CHECKS, encoding="utf-8")
    solution = tmp_path / "solution"
    solution.mkdir()
    (solution / "solution.py").write_text(ADD_SOLUTION, encoding="utf-8")
    config, checks = load_checks(suite)
    return run_suite(config, checks, solution, compile_solution(solution), "practice")


def test_a_checks_file_that_imports_gradbot_loads_and_grades(tmp_path):
    result = _grade_legacy_suite(tmp_path)
    assert [(c.slug, c.status) for c in result.checks] == [("adds", "pass"), ("fails", "fail")]
    assert (result.passed_points, result.total_points) == (2, 3)
    # A grader error would carry the generic set-up hint instead of this one.
    assert result.checks[1].hint == "hint from a legacy checks file"


def test_gradbot_names_are_the_gradcli_modules_themselves(tmp_path):
    _grade_legacy_suite(tmp_path)
    assert sys.modules["gradbot"] is gradcli
    assert sys.modules["gradbot.api"] is gradcli.api


# ── GRADBOT_* environment variables ───────────────────────────────────


def test_an_unset_gradcli_variable_falls_back_to_the_gradbot_name():
    assert env_value("GRADCLI_CLIENT_ID", {"GRADBOT_CLIENT_ID": "old-id"}) == "old-id"
    blank_new = {"GRADCLI_CLIENT_ID": " ", "GRADBOT_CLIENT_ID": "old-id"}
    assert env_value("GRADCLI_CLIENT_ID", blank_new) == "old-id"


def test_the_gradcli_name_wins_when_both_are_set():
    env = {"GRADCLI_CLIENT_ID": "new-id", "GRADBOT_CLIENT_ID": "old-id"}
    assert env_value("GRADCLI_CLIENT_ID", env) == "new-id"


def test_only_gradcli_names_have_a_fallback():
    assert env_value("NO_COLOR", {"GRADBOT_NO_COLOR": "1"}) is None
    assert env_value("GRADCLI_CLIENT_ID", {}) is None


def test_settings_load_from_gradbot_variables_alone(tmp_path):
    settings = load(
        {
            "GRADBOT_PUBLIC_REPO": "acme/old-samples",
            "GRADBOT_CONFIG_DIR": str(tmp_path / "config"),
            "GRADBOT_APP_TOKEN": "faculty-token",
        }
    )
    assert settings.public_repo == "acme/old-samples"
    assert settings.config_dir == tmp_path / "config"
    assert settings.app_token == "faculty-token"


# ── both together, through the installed command ──────────────────────


@pytest.mark.e2e
def test_grade_run_with_only_gradbot_variables_and_old_checks(tmp_path):
    repo = SamplesRepo(tmp_path)
    write_problem(repo.work, "arrays/two_sum", checks=LEGACY_TWO_SUM_CHECKS)
    repo.commit()
    repo.publish()
    student = tmp_path / "student"
    student.mkdir()
    (student / "solution.py").write_text(TWO_SUM_SOLUTION, encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if not k.startswith("GRADCLI_")}
    env.update(
        {
            "NO_COLOR": "1",
            "GRADBOT_PUBLIC_REPO": str(repo.bare),
            "GRADBOT_LOCAL_DIR": str(tmp_path / "cache"),
            "GRADBOT_CONFIG_DIR": str(tmp_path / "config"),
        }
    )
    grade = shutil.which("grade", path=str(Path(sys.executable).parent)) or shutil.which("grade")
    assert grade, "`grade` is not installed; run pip install -e ."
    done = subprocess.run(
        [grade, "run", "arrays/two_sum"],
        cwd=student,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=120,
    )
    assert done.returncode == 0, done.stdout + done.stderr
    assert "Score: 1 / 1" in done.stdout
    assert (tmp_path / "cache").is_dir()
