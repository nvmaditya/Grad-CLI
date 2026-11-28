# Changelog

All notable changes to GradCLI. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow
[Semantic Versioning](https://semver.org/).

## [Unreleased]

### Changed

- **GradBot is now GradCLI.** GradCLI was previously called GradBot; the
  entries below are written with the new names. The package and the
  distribution are `gradcli` (`import gradcli`, `python -m gradcli`), the
  second console script is `gradcli` instead of `GradBot`, and `grade` is
  unchanged. Environment variables are `GRADCLI_*`, the config folder is
  `~/.gradcli`, git refs are `refs/gradcli/slots/...` and
  `refs/gradcli-cache/...`, the submit header is `X-GradCLI-Slug`, and the
  User-Agent is `gradcli/<version>`. The project lives at
  https://github.com/nvmaditya/Grad-CLI.
- The `grade.yml` that `grade publish` writes reads the secret
  `GRADCLI_APP_TOKEN` and the variable `GRADCLI_SUBMISSIONS_REPO`; both
  grader workflows read `GRADCLI_PIP_SPEC` and install `gradcli`. Set those
  names on the tests repo before publishing again.
- `~/.gradbot` is not read any more. Run `grade login` again; practice
  clones are fetched again on the next run.

### Deprecated

- Checks files that say `import gradbot` still load and grade: while
  loading checks, `gradbot` and `gradbot.*` resolve to the `gradcli`
  modules themselves. The public demo course,
  `nvmaditya/gradbot-course-samples`, is a separate repo that keeps its
  name and its `import gradbot`, and grades unchanged. New checks should
  `import gradcli`.
- Each `GRADCLI_*` variable falls back to its old `GRADBOT_*` name when it
  is unset, so existing shells and course instructions keep working.

## [1.0.0] - 2026-11-01

The first release that is tested end to end. Every bug below has a
regression test that failed before its fix. [VERIFICATION_REPORT.md](VERIFICATION_REPORT.md)
lists the test that covers each feature.

### Fixed

- Python solutions ran `python` from PATH. Where there is none (pipx,
  Homebrew, stock Ubuntu) every Python solution scored zero. They now run
  under the interpreter running GradCLI.
- The default practice repo did not exist, so the README quickstart failed.
  It is now the public demo course `nvmaditya/gradbot-course-samples`.
- `@tag` and `@commit` refs failed to check out and the run then graded the
  cached `main` while printing "Couldn't reach GitHub". Each ref now has its
  own cache entry and is never substituted.
- A failed first fetch left an empty folder that later runs treated as a
  cache. Missing repo, missing ref and network failure now get separate
  messages; only a network failure falls back to the cache.
- The author's `hint=` on `@gradcli.check` was never shown for an output
  mismatch, the most common failure. Order is now: the failing call's hint,
  then the check's hint, then a generic one.
- A plain `assert` message became the student-visible hint, which could
  leak the expected answer. It now goes to the faculty result only.
- A folder with `solution.py` and a helper ran whichever file sorted first.
- Compiling wrote binaries, `.class` files and `__pycache__` into the
  student's folder, and loading checks wrote `__pycache__` into the suite.
- Program output that was not valid UTF-8 was reported as a grader error,
  and a correct solution printing non-ASCII text failed under an ASCII
  locale.
- The CLI crashed with a traceback on a terminal that could not print ✓.
- `--timeout`, `time_limit`, `languages` and `hints.general` were parsed
  and ignored. They now work as documented.
- In the Docker sandbox, Java compiled by a JDK newer than 21 could not run
  on the image's Java 21 runtime, so correct solutions failed. Docker-mode
  Java is now compiled with `--release 21`, the grader workflows install JDK
  21, and an older `javac` is a grader error rather than the student's
  compile error.
- A folder of several Python files ran whichever one merely mentioned
  `__main__`, even in a comment. Only a real top-level
  `if __name__ == "__main__":` now counts.
- A program stopped at the time limit was reported as a wrong answer, with
  nothing telling the student it ran out of time. The hint now starts with
  the time limit, and the faculty result says the run timed out.
- The Docker sandbox passed host paths into the container and never
  forwarded stdin, and a timed-out container kept running.
- The grader workflow written by `grade publish` had no Python setup or
  install step, interpolated inputs into the shell, and left checkout
  credentials on disk.
- `login`, `submit`, `roster add`, `reset` and `results` reported every
  network failure or odd reply as "a bug in Grade".
- `submit` zipped `.git` and binaries, so the 1 MB cap could refuse a tiny
  solution. It also skipped `.cxx` files that practice compiles.
- `publish --slug ../../x` wrote outside both repos, and `expected/` folders
  never reached the tests repo.
- Duplicate check names produced a false "circular dependency" error, and a
  malformed `suite.yaml` was reported as a crash.

### Security

- The student's program no longer inherits environment variables whose names
  contain TOKEN, SECRET, PASSWORD, CREDENTIAL, API_KEY or PRIVATE_KEY.
  Before, `grade dev` on a submission handed it `GRADCLI_APP_TOKEN`.
- The login token is stored with mode 0600, and `submit` refuses to send it
  over plain HTTP.
- git runs with `GIT_TERMINAL_PROMPT=0`. Refs starting with `-` or containing
  `..` are refused before git sees them.
- Docker runs get memory, process and CPU limits, `no-new-privileges`, and
  the caller's uid instead of root.
- The grader workflow fails when grading itself breaks, instead of passing
  silently.

### Added

- `gradcli/config.py`: every environment variable in one place, read at
  call time, with `.env.example` kept in step by a test.
- `GRADCLI_PUBLIC_REPO` accepts a git URL or a local path.
  `GRADCLI_GITHUB_URL` and `GRADCLI_GITHUB_API_URL` support GitHub Enterprise
  Server.
- `grade dev` warns when `scoring.total_points` disagrees with the checks.
- `grade --help` lists every subcommand.
- Test suite: unit, integration against a local fake GitHub and bare git
  repos, end-to-end runs of the installed `grade` command, real C, C++ and
  Java compilation, Docker sandbox tests, and opt-in live smoke tests.
- GitHub Actions CI: ruff, mypy, tests on Python 3.10–3.14 and macOS, the
  Docker sandbox, and a clean wheel install.

### Changed

- Packaging moved to `pyproject.toml` with pinned dev tools. The
  distribution is `gradcli`, and `--version` prints the name and version.
- `scoring.pass_threshold` and `problem.memory_limit_mb` are no longer read
  (the first contradicted the full-marks exit code; the second is on the
  roadmap).
- Docs live in `docs/`; design history is in `docs/design/`.

### Removed

- The `rich`, `responses` and `pytest-mock` dependencies, which nothing
  imported, and helpers nothing called (`working_area`, `cd`, `cache_key`,
  `credential_for`, `student_can_read_private_repo`).

## Before 1.0.0 (2026-10-11 to 2026-10-18)

Initial development, recorded in the git history:

- The local grading engine: check API, dependency ordering, Python, C, C++
  and Java, the terminal report, JSON output.
- Hidden checks kept off student machines: `checks_hidden.py`, `grade dev`,
  `grade publish`, student-safe JSON.
- The submit rules (`gradcli.policy`): roster by GitHub id, one slot ref,
  zip checks, rollback on failure; device login, roster and reset commands.
- The first two steps of the course-repo design: classroom files and the
  grade workflow text.

[Unreleased]: https://github.com/nvmaditya/Grad-CLI/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/nvmaditya/Grad-CLI/releases/tag/v1.0.0
