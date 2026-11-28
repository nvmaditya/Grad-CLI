"""
GradCLI — A CLI grading tool for coding-cohort students, mainly DSA and competitive programming.

This package provides the core grading engine and a public API
for check suite authors to write problem checks.
"""

__version__ = "1.0.0"

# ── Public API re-exports for check suite authors ──────────────────────
# These are used inside checks.py files:
#   import gradcli
#   @gradcli.check(...)
#   def test_basic():
#       result = gradcli.run(input="...")
#       gradcli.expect_output(result.stdout, "expected")

from gradcli.api import (
    CheckFailure,
    RunResult,
    expect_exit,
    expect_output,
    expect_sequence,
    file_exists,
    run,
)
from gradcli.loader import check

__all__ = [
    "__version__",
    "check",
    "run",
    "expect_output",
    "expect_exit",
    "expect_sequence",
    "file_exists",
    "CheckFailure",
    "RunResult",
]
