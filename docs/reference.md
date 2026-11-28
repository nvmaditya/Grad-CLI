# GradCLI reference

Every command, every setting and how the project is tested, in one place.
For a walk-through, start with the [student guide](student-guide.md) or the
[faculty guide](faculty-guide.md).

## Commands

`grade` and `gradcli` are the same program, and `python -m gradcli` starts it
too.

| Command | What it does |
|---|---|
| `grade run topic/problem[@ref]` | Practise against the public checks. `@ref` picks a branch, tag or commit. Add `--offline` to use the copy downloaded earlier. |
| `grade dev PROBLEM_DIR --solution DIR` | Faculty: run the public checks, then the hidden checks, and say which set failed. |
| `grade publish PROBLEM_DIR --tests T --samples S --slug topic/problem` | Faculty: split a problem into the private tests tree and the public samples tree, and write `grade.yml`. |
| `grade login` | Student: log in with GitHub (device flow, scope `read:user`). |
| `grade submit topic/problem` | Student: the one graded submit. Sends source files only. |
| `grade roster add LOGIN --roster roster.yml` | Faculty: enrol a student by GitHub's numeric id. |
| `grade reset LOGIN topic/problem` | Faculty: give a student one more graded submit. |
| `grade results FILE` | Print a JSON result with every `cause` and `log` removed, safe to show students. |
| `grade course …`, `grade assignment …` | Preview: classroom, roster and assignment files for running a course from one repo (see the [roadmap](../README.md#roadmap)). |

`grade COMMAND --help` lists each command's options. The ones you will use
most with `grade run` and `grade dev`:

| Option | |
|---|---|
| `--verbose`, `-v` | Show expected output and logs. In `grade run` this covers the public checks only. |
| `--timeout SECONDS` | Override the problem's `time_limit`. |
| `--no-color` | Plain output. Colour is also off when output is not a terminal, or when `NO_COLOR` is set. |
| `--output FILE` | Write the full JSON result, including expected output. |
| `--student-output FILE` | Write the student's view: the same result without `cause` and `log`. |
| `--sandbox docker` (`dev`) | Run the program in Docker with no network (Linux only). This is what the grader uses. |

### Exit codes

`grade run` exits 0 only on full marks. `grade dev` exits 0 only when both
the public and the hidden checks pass. Any refusal or error exits non-zero
with a message that says what to do, never a traceback.

## Configuration

GradCLI reads environment variables only. [`.env.example`](../.env.example)
lists each one with whether it is required, and a test keeps that file in
sync with the code.

| Variable | Needed by | Default |
|---|---|---|
| `GRADCLI_PUBLIC_REPO` | `grade run` | `nvmaditya/gradbot-course-samples` (the demo course). `owner/repo`, a git URL, or an absolute path to a local git repo. |
| `GRADCLI_LOCAL_DIR` | `grade run` | `~/.gradcli/local` |
| `GRADCLI_CONFIG_DIR` | `grade login`, `grade submit` | `~/.gradcli` |
| `GRADCLI_CLIENT_ID` | `grade login` (required) | none |
| `GRADCLI_SUBMIT_URL` | `grade submit` (required, https) | none |
| `GRADCLI_APP_TOKEN` | `grade roster add`, `grade reset` (required) | none |
| `GRADCLI_SUBMISSIONS_REPO` | `grade reset` (required) | none |
| `GRADCLI_GITHUB_URL`, `GRADCLI_GITHUB_API_URL` | login, roster, reset | github.com (set both for GitHub Enterprise Server) |
| `NO_COLOR` | everything | none |

A missing required variable stops the command with its name and what it is
for. A malformed one (for example `GRADCLI_PUBLIC_REPO=not a repo`) is refused
the same way.

A local `GRADCLI_PUBLIC_REPO` must be a git repository with the ref (default
`main`) committed. A plain folder of files is refused with "Couldn't find the
problem repo".

The grader workflow reads two settings from the private tests repo: the
secret `GRADCLI_APP_TOKEN` and the variable `GRADCLI_SUBMISSIONS_REPO`. The
optional variable `GRADCLI_PIP_SPEC` overrides where it installs GradCLI from
(by default the `v1.0.0` tag of this repository).

## Coming from GradBot?

GradCLI used to be called GradBot. Settings and checks written for the old
name keep working: an unset `GRADCLI_*` variable falls back to its
`GRADBOT_*` name, and checks files that `import gradbot` still load. The demo
course repository kept its old name, `nvmaditya/gradbot-course-samples`.

## Testing

```bash
pip install -e ".[dev]"
pytest                                   # offline suite: unit, integration, end to end
pytest --cov                             # with line and branch coverage
ruff check gradcli tests && mypy         # lint and types
pytest -m docker                         # the Docker sandbox (needs a Docker daemon)
GRADCLI_LIVE=1 pytest -m live            # smoke tests against the real GitHub
```

The default run needs no network and no secrets. GitHub, the course App and
the samples repo are replaced by a local HTTP server and bare git repos on
disk, so the tests are deterministic and free. End-to-end tests drive the
installed `grade` command as a subprocess through every main flow, including
login, submit, a refused second submit, reset, and submit again. Language
tests compile and run real C, C++ and Java, and skip with a reason if a
toolchain is missing. CI requires them.

The CI workflow runs lint, types and the suite on Python 3.10 to 3.14
(Ubuntu) and 3.12 (macOS), the Docker tests against a real daemon, and a
clean wheel install. The README's
[where it stands](../README.md#where-it-stands) says which parts have not
yet run on GitHub or on a real course.
