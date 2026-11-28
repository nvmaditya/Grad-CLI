# GradCLI

**Grade coding assignments for free, without handing students the tests.**

Automatic grading needs tests. If students can read the tests, some will
write code that prints the expected answers instead of solving the problem.
If the tests sit on a server instead, someone has to pay for that server and
keep it secure. Hosted grading services take care of both for a fee, and
plenty of universities, schools, bootcamps, offline courses and volunteer-run
clubs can't pay it.

GradCLI is a free command-line autograder, a Python package you install with
pip. It was built so that any of them can grade programming assignments
without giving the tests away. Students practise against public checks on
their own computer. The checks that decide the grade stay with the teacher.
You run them on your own computer over the folders students hand in, or,
once you write and host a small course App (not included yet), in GitHub
Actions on a free GitHub organization, once per student submit. It grades
Python, C, C++ and Java.

[![CI](https://github.com/nvmaditya/Grad-CLI/actions/workflows/ci.yml/badge.svg)](https://github.com/nvmaditya/Grad-CLI/actions/workflows/ci.yml)
[![License: GPL-3.0-only](https://img.shields.io/badge/license-GPL--3.0--only-blue.svg)](LICENSE)
[![Python 3.10–3.14](https://img.shields.io/badge/python-3.10%E2%80%933.14-3776AB.svg)](pyproject.toml)

![Two terminal scenes. On the student's laptop, cat solution.py shows a program that looks up hard-coded answers, and grade run arrays/two_sum scores 4 / 4. On the teacher's grader, grade dev runs the same solution with the hidden checks: the public checks pass 4 / 4, the hidden check Pair far apart fails with a hint, Score 0 / 4, Hidden checks failed. Then grep -c "0 4" faculty.json student.json prints faculty.json:3 and student.json:0.](docs/media/hidden-checks.gif)

<sub>A student hard-codes the answers the public checks expect. Practice gives 4 / 4. The grader's hidden checks, which the student never downloaded, score 0 / 4, and the hidden answer appears only in the teacher's report. Recorded <code>grade</code> output, replayed as an animation. The hidden checks are an example written for this demo (the bundled problems ship without any), and the grader step ran without Docker; in GitHub Actions, <code>grade.yml</code> runs the same command with <code>--sandbox docker</code>.</sub>

## Who it's for

| You are | What GradCLI gives you |
|---|---|
| A professor or TA with no autograder budget | Checks written in plain Python. One command splits a problem into a public part for students and a private part for grading. A roster keyed by GitHub account, one graded submit per student per problem, and `grade reset` when someone deserves a second try. Graded submits on GitHub also need a course App, a small web service that for now you write and host yourself ([where it stands](#where-it-stands)). |
| An instructor of an offline or in-person course, bootcamp or club | Grading with no GitHub account or Actions: collect solution folders however you like and grade them on your own computer with the hidden checks. On Linux with Docker, student programs run in a sandbox away from those checks once you cut each folder down to source files; C and C++ builds are still a gap ([how](#grading-on-your-own-computer)). Students can practise offline after one download, or from a git copy of the public checks on a shared drive (point `GRADCLI_PUBLIC_REPO` at its absolute path). |
| A student | Practise as often as you like and get the teacher's hint when a check fails. `--verbose` shows expected and actual output on practice checks. Python, C, C++ or Java. No course yet? The [quickstart](#try-it-in-two-minutes) grades a sample Two Sum solution, and five sample problems ship in [`problems/`](problems/). |

## Three ways to use it, and what each costs

| Setup | You need | Cost |
|---|---|---|
| **1. Practice only.** Students run `grade run` against your public checks. | A public git repo of checks | $0. Runs on students' computers and uses no GitHub Actions minutes. |
| **2. Grade on your own computer.** Students practise, then hand in a folder (email, your LMS, a USB stick). | GradCLI, your hidden checks, and Linux with Docker to run student programs in a sandbox, with each folder cut down to source files first ([why](#grading-on-your-own-computer)) | $0. No GitHub account or Actions. |
| **3. Graded submits on GitHub.** Students practise, then `grade submit` once per problem. | A free GitHub organization with a public samples repo, a private tests repo and a submissions repo; a GitHub OAuth app for student login and a faculty token ([how to create them](docs/faculty-guide.md#the-oauth-app-and-the-faculty-token)); and a course App you write and host | $0 for GradCLI, and no paid GitHub plan. Grading uses your organization's included Actions minutes (below). Hosting the App is the one cost GradCLI can't promise is zero. |

Graded runs in setup 3 use your organization's included GitHub Actions
minutes: $12 of compute a month on GitHub Free, about 2,000 minutes on a
standard Linux runner. Each grade costs at least one minute, so that is at
most 2,000 grades a month, and fewer if a grade takes longer (nobody has
timed one on GitHub yet). With no payment method on file, GitHub stops the
runs when the allowance runs out instead of billing you.

<details>
<summary>The billing details</summary>

- Graded runs happen in your private tests repo, so they count against the
  organization's included usage. Standard Linux runners cost $0.006 a minute,
  and GitHub rounds every job up to a whole minute.
- Each grade is capped at 10 minutes.
- With a payment method on file, minutes past the allowance are billed unless
  a budget stops them.
- The two small JSON reports each grade keeps count toward the plan's 500 MB
  of artifact storage, which is shared with GitHub Packages.
- Practice uses none of this.

Figures from GitHub's [Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)
and [runner pricing](https://docs.github.com/en/billing/reference/actions-runner-pricing)
docs, checked November 2026.

</details>

## How GradCLI stops cheating

The recording at the top shows the obvious trick and why it fails. Here is
what else a student might try.

| If a student tries to… | GradCLI… |
|---|---|
| Read the graded tests | Never puts them on the student's computer. `grade publish` copies the problem statement and public checks into your public samples repo's folder, and the hidden checks into your private tests repo's folder; you push both. |
| Hard-code the answers the public checks expect | Grades with hidden checks whose inputs the student never saw, as in the recording at the top. |
| Dig the expected output out of the report | Keeps it in the teacher's copy. The student's copy has pass or fail, points and hints, without the fields that hold expected output. |
| Submit again and again until it passes | Allows one graded submit per student per problem. A second one is refused until the teacher runs `grade reset`. |
| Submit as someone else, or for a friend who isn't enrolled | Reads identity from the student's own GitHub login, never from what the request claims. The roster stores GitHub's numeric id, so a renamed account keeps its place. |
| Make the program download answers, or send the tests out | Runs the student's program during grading in a Docker container with no network, capped memory, CPU and processes, that sees only its own folder. C, C++ and Java are compiled outside the container ([see below](#what-it-doesnt-catch)). |
| Read the teacher's token from the environment | Drops environment variables whose names look like secrets (TOKEN, SECRET, PASSWORD and similar) before the program runs. In Docker the program gets none of the host's environment. |
| Fake a perfect score on their own machine | Ignores practice scores. `grade submit` sends source files, never a score, and the grade is computed in the teacher's private repo. |

<details>
<summary>The exact rules, and four more ways in</summary>

During grading the container runs with `--network none`, 512 MB of memory,
256 processes, 1 CPU and `no-new-privileges`, as the grading machine's own
user (not root on GitHub-hosted runners). Only that check's copy of the
student's folder is mounted. The secret filter removes every variable whose
name contains TOKEN, SECRET, PASSWORD, PASSWD, CREDENTIAL, API_KEY or
PRIVATE_KEY. The grading step also blanks `GITHUB_TOKEN` and
`GRADCLI_APP_TOKEN`, and checkouts keep no credentials. The one-submit lock
is a git ref named after the problem and the student's GitHub id, which the
course App creates after the identity and roster checks and before it
commits or dispatches anything. The student's report drops the
`cause` and `log` fields, where expected output lives.

| If a student tries to… | GradCLI… |
|---|---|
| Smuggle a checks file or a workflow into the submission | Sends source files only (`.py .c .h .cpp .cc .cxx .hpp .java`) in a zip of at most 1 MB. `grade submit` leaves out `checks.py`, dot-folders such as `.github` and symlinks, and stops if it finds a `checks_hidden.py`. The course App's `accept_zip` refuses path escapes, `checks.py`, `checks_hidden.py` and anything under `.github`. |
| Run the graded checks as practice | Refuses. `grade run` rejects `submit/...` slugs and any folder that holds a `checks_hidden.py`. |
| Freeze or fork-bomb the grader | Stops each program run at the problem's time limit (5 s by default), caps the container at 256 processes and the whole grading run at 10 minutes. A crash inside a check is reported as an error and the run carries on. |
| Inject shell commands through the problem name | Passes workflow inputs to the shell only through environment variables and refuses `..`. `grade submit` sends only `topic/problem` names; your App should check that too, because `accept_zip` does not. |

</details>

### What it doesn't catch

GradCLI stops students from gaming the grader. It does not detect copying
between classmates, AI-written code or someone else at the keyboard, and it
has no plagiarism check or proctoring. Also:

- C, C++ and Java are compiled outside the container, on the grading
  machine. A crafted C or C++ build that guesses where the hidden checks sit
  on that machine can pull them into the program and score full marks. For
  graded problems where this matters, set `problem.languages` to
  `[python, java]` in `suite.yaml` ([writing a problem](docs/problem-authoring.md)). C and C++
  programs are then never run, but gcc and g++ still compile them first, and
  the first compiler error goes into the student's report as the hint. That
  error can quote text from a file the code `#include`s.
- Folders you collect yourself are graded as they are. Cut them down to
  source files and delete symlinks first ([how](#grading-on-your-own-computer)).
  Otherwise a Java folder can carry a compiled annotation processor that
  javac runs on your machine as you, and a symlink is copied as the file it
  points to, which can be your hidden checks. `--sandbox docker` helps with
  neither. `grade submit` and the course App's `accept_zip` already keep
  source files only.
- Without `--sandbox docker`, a student's program runs as you, with
  internet access. It can read, upload, change or delete anything you can,
  `checks_hidden.py` and your SSH keys included. Docker mode needs Linux;
  elsewhere, grade in a throwaway virtual machine or a separate user account
  with no credentials.
- Hints are visible. Students see each hidden check's name, result,
  points and hint, so keep inputs and answers out of check names and hint
  text.

## How it works

Every problem has two paths. Practice happens on the student's computer, any
time. The graded run happens out of the student's reach, once per problem.

```mermaid
flowchart LR
    subgraph practice["Practice, any time"]
        direction TB
        samples[("Public samples repo<br/>no hidden checks")] -->|"git fetch, no login"| run["grade run arrays/two_sum<br/>on the student's computer"]
        run --> local["✓ ✗ ○ with score and hints"]
    end
    subgraph graded["Graded, once per problem"]
        direction TB
        submit["grade submit arrays/two_sum"] -->|"source files + login"| app["Course App<br/>(you write and host it)"]
        app -->|"roster check, one slot"| wf["GitHub Actions, private repo<br/>runs checks_hidden.py"]
        wf -->|"runs the program in"| box["Docker<br/>no network"]
        wf --> out["Student report<br/>no expected output"]
    end
    practice ~~~ graded
```

1. You write a problem: a folder with `suite.yaml`, public checks in
   `checks.py` and graded checks in `checks_hidden.py`. Checks are plain
   Python functions.
2. `grade publish` splits it into a public samples repo (no hidden checks,
   no sample solution) and a private tests repo that also gets the grader
   workflow, `grade.yml`.
3. Students practise with `grade run topic/problem`. It fetches the public
   checks without logging in, runs them against the student's code in a
   fresh copy, and works `--offline` after the first fetch.
4. Students submit once with `grade login` (GitHub, `read:user` only) and
   `grade submit topic/problem`. Your course App checks the roster and takes
   the one slot for that student and problem.
5. GitHub Actions grades in your private repo. It runs the public and hidden
   checks, with the student's program in a no-network container, and keeps
   two reports: everything for you, and pass/fail, points and hints for the
   student. Each report has two scores, one for the public checks and one
   for the hidden checks.

No GitHub? Skip steps 4 and 5. Collect folders however you like and run the
hidden checks on your own computer ([how](#grading-on-your-own-computer)).

The module-by-module tour, the error model and the trust boundaries are in
[docs/architecture.md](docs/architecture.md).

## Try it in two minutes

![A terminal running grade run arrays/two_sum: four green checks and Score 4 / 4. The print line in solution.py is edited to swap the two indexes, the next run fails the first check with the teacher's hint and skips the three checks that depend on it, and a run with --verbose shows Expected '0 1', Actual '1 0'.](docs/media/practice-run.gif)

<sub>Pass, break one line, get the teacher's hint, then <code>--verbose</code> shows expected vs actual. Recorded <code>grade run</code> output on the bundled Two Sum problem (public checks from a local copy), replayed as an animation. The solution.py panel shows the one-line edit made between runs.</sub>

macOS or Linux, with Git and Python 3.10 or newer (check `python3 --version`;
the `python3` that ships with macOS is 3.9, so use one from python.org or
Homebrew):

```bash
git clone https://github.com/nvmaditya/Grad-CLI && cd Grad-CLI
python3 -m venv .venv && source .venv/bin/activate
pip install .
grade dev problems/arrays/two_sum --solution problems/arrays/two_sum/sample_solution
cd problems/arrays/two_sum/sample_solution && grade run arrays/two_sum
```

The fourth line grades the bundled sample solution against the bundled
checks, offline. The fifth needs internet: it fetches the public demo course
from GitHub and grades the same solution the way a student would.

On Debian or Ubuntu, install `python3-venv` first if `python3 -m venv`
fails. Windows hasn't been tested yet. If you try it, use PowerShell:
`py -m venv .venv`, then `.venv\Scripts\Activate.ps1`, then the same
`pip install .` and `grade` lines, splitting the lines joined with `&&` into
two commands each.

## For teachers

### A check is a Python function

```python
# checks.py: public. Students can run it any time.
import gradcli

@gradcli.check("Basic case", points=1, hint="Try every pair first.")
def test_basic():
    result = gradcli.run(input="4\n2 7 11 15\n9\n")
    gradcli.expect_output(result.stdout, "0 1")
```

```python
# checks_hidden.py: the same API, with inputs students never see.
import gradcli

@gradcli.check("Pair far apart", points=2,
               hint="The two numbers are not always next to each other.")
def test_far_apart():
    result = gradcli.run(input="5\n3 9 1 8 4\n7\n")
    gradcli.expect_output(result.stdout, "0 4")
```

`gradcli.run` feeds input to the student's program, whatever its language,
and enforces the time limit. `depends_on=` skips a check when an earlier one
fails. Hints are shown to students on purpose. Every key and function is in
[writing a problem](docs/problem-authoring.md).

### Check it, then publish it

```bash
grade dev problems/arrays/two_sum --solution problems/arrays/two_sum/sample_solution
grade publish problems/arrays/two_sum \
  --tests ../course-tests --samples ../course-samples --slug arrays/two_sum
```

`grade dev` runs the public checks, then the hidden ones, and tells you which
set failed. `grade publish` splits the folder:

```mermaid
flowchart LR
    folder["Your problem folder<br/>checks.py, checks_hidden.py,<br/>sample_solution/, ..."]
    folder -->|"grade publish"| tests[("Tests repo, private<br/>all but sample_solution/<br/>+ grade.yml workflow")]
    folder -->|"grade publish"| samples[("Samples repo, public<br/>suite.yaml, statement.md<br/>and checks.py only")]
    samples --> students["Students practise<br/>grade run"]
    tests --> grader["Graded submits<br/>grade.yml"]
```

It writes nothing if the samples tree already contains a `checks_hidden.py`
anywhere. Push both trees with git, keep the tests repo private, and give
students the samples repo name.

### Grading on your own computer

For a course with no internet in the room, or no GitHub accounts, collect one
folder per student and grade them all against your problem folder, hidden
checks included:

```bash
# On a copy of the collected folders: drop symlinks and every non-source file.
find submissions -type l -delete
find submissions -type f ! \( -name '*.py' -o -name '*.java' -o -name '*.c' -o -name '*.h' \
  -o -name '*.cpp' -o -name '*.cc' -o -name '*.cxx' -o -name '*.hpp' \) -delete
mkdir -p results
for s in submissions/*/; do
  name=$(basename "$s")
  grade dev my-course/arrays/two_sum --solution "$s" \
    --output "results/$name.json" --student-output "results/$name.student.json" > /dev/null
  echo "$name: exit $?"
done
```

`exit 0` means every public and hidden check passed, and `exit 1` means at
least one failed. Each report holds two scores, public and hidden, as
`passed_points` and `total_points`. How you weight them in your gradebook is
up to you; a score book is on the roadmap. Each `.student.json` can go back
to the student as it is, with no expected output.

These are your students' programs running on your computer. Without
`--sandbox docker`, they run as you, with internet access, and can read,
upload, change or delete anything you can, including `checks_hidden.py`,
which is enough to score full marks. On Linux with Docker, add
`--sandbox docker` to run each program in a container with no network that
sees only its own folder (Docker downloads its images once, the first time).
Without Linux and Docker, grade in a throwaway virtual machine or a separate
user account with no credentials.

Docker covers running a program, not preparing it. GradCLI copies each
folder and compiles C, C++ and Java on your machine first, which is why the
script starts by cutting the folders down to source files. Otherwise a Java
folder could carry a compiled annotation processor that javac runs as you,
and a symlink would be copied, into the container too, as the file it
points to, such as your `checks_hidden.py`. Only Python runs fully inside
Docker; even a source-only C or C++ file can pull in the hidden checks while
it compiles if it guesses their path
([what it doesn't catch](#what-it-doesnt-catch)). In this setup you control
collection, so the one-submit rule and the roster don't apply.

### One graded submit per problem

![Two terminal scenes. On the student's laptop: grade login prints a GitHub device code and saves the token; grade submit arrays/two_sum prints Submitted arrays/two_sum. accepted; the same command again prints The course App did not take this submit (409): already submitted. On the teacher's laptop: grade reset ada arrays/two_sum deletes the slot ref and says ada can submit arrays/two_sum once more.](docs/media/one-submit.gif)

<sub>Recorded <code>grade</code> commands, run against GradCLI's local test stand-ins for GitHub and the course App. This path has not run on a real course yet.</sub>

Students log in once with GitHub and submit once per problem. Today you
write the course App yourself. Its rules ship in this package as
`gradcli.policy.accept_zip`, and `tests/test_e2e.py` has an in-memory
stand-in (`CourseApp`) that shows the five operations `accept_zip` needs
(identity, create_ref, delete_ref, commit, dispatch) and the HTTP replies
`grade submit` expects. A real App implements each one against GitHub.
`grade roster add` enrols students by GitHub id and `grade reset` gives one a
second chance.

<details>
<summary>What happens during one submit</summary>

```mermaid
sequenceDiagram
    autonumber
    actor S as Student
    participant C as grade submit
    participant A as Course App
    participant G as GitHub
    S->>C: grade submit arrays/two_sum
    Note over C: zip source files only
    C->>A: POST zip + login token
    Note over A: zip rules: no checks files,<br/>no .github, 1 MB max
    A->>G: GET /user (student's token)
    G-->>A: numeric id 583231
    Note over A: id on the roster?
    A->>G: create the slot ref (lock)
    alt ref already exists
        A-->>C: 409 already submitted
    else first submit
        A->>G: commit to submissions repo
        A->>G: dispatch grade.yml
        A-->>C: 200 accepted
    end
```

</details>

The [faculty guide](docs/faculty-guide.md) covers the App's interface, the
roster, and the settings the grader workflow needs.

## Where it stands

GradCLI is v1.0 beta. There is no release tag yet (see the last row).

| Part | Status |
|---|---|
| Practice, `grade dev`, `grade publish`, all four languages, grading folders on your own computer | Works. Covered by the offline test suite. |
| `grade login`, `grade submit`, the one-submit rule, the roster, `grade reset` | Tested end to end against a local fake GitHub and an in-memory course App built on the real `accept_zip` rules. Not yet used on a real course. |
| The `grade.yml` grader workflow | Never dispatched on GitHub. Its structure is tested, and CI's Docker job runs its Grade step's script and the sandbox tests against a real Docker daemon. |
| Compiling C and C++ during grading | Happens on the grading machine, outside the container ([what it doesn't catch](#what-it-doesnt-catch)). |
| The course App | Not built. You write and host it (see [one graded submit](#one-graded-submit-per-problem)). |
| Getting the graded result to the student | Not built. The student's report is kept as a run artifact in the private tests repo, and for now the teacher shares it (`grade results` prints it without expected output). |
| The `v1.0.0` release tag that `grade.yml` installs from | Not cut yet. Until it exists, set the tests repo variable `GRADCLI_PIP_SPEC` to another pip requirement, such as a commit of this repo. |

## Documentation

- [Student guide](docs/student-guide.md): install, practise, submit, and what each message means.
- [Faculty guide](docs/faculty-guide.md): write, check and publish problems, run graded submits.
- [Writing a problem](docs/problem-authoring.md): every `suite.yaml` key and check function.
- [Reference](docs/reference.md): all commands, environment variables and how the project is tested.
- [Architecture](docs/architecture.md): modules, error model and trust boundaries.

## Roadmap

Planned, not built:

- A reference course App around `gradcli.policy.accept_zip`, so graded
  submits work without writing your own, plus a way to send each student
  their graded report.
- Running a whole course from one private repo on a free GitHub
  organization: team invites by GitHub id, starter repos, tag-based submits,
  a score book and a static classroom page. `grade course` and
  `grade assignment` already write its classroom files, as a preview.
- Memory limits in local runs, and an output size cap for programs that
  print without end. The Docker sandbox already caps memory at 512 MB.
- Windows in CI. The code has Windows branches, but no Windows run has been
  verified.
- A faculty authoring prompt that turns a question into problem files in
  any chat.

## Credits and license

Built by Aditya Khandelwal. The planned single-repo course setup borrows ideas from
[Classroom 50](https://github.com/foundation50/classroom50)'s architecture;
no Classroom 50 code is used. YAML parsing by [PyYAML](https://pyyaml.org/).

GradCLI is free software under the [GNU GPL v3.0 only](LICENSE). See
[CONTRIBUTING.md](CONTRIBUTING.md) and the [CHANGELOG](CHANGELOG.md).
