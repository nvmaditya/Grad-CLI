# GradCLI for faculty

You write two check files per problem. Students run the public one
(`checks.py`) on their own computers. The hidden one (`checks_hidden.py`)
runs on your computer and, for graded submits, on a grader that students
cannot read. Students never receive a copy of it.

Install GradCLI the same way students do (see the
[student guide](student-guide.md#install)). Docker is needed only if you run
the grader's sandbox yourself; for Java submissions that also needs JDK 21 or
newer, because Java is compiled for the sandbox image's Java 21 runtime
(`javac --release 21`).

## Author and check a problem

A problem folder has `suite.yaml`, `checks.py`, optionally
`checks_hidden.py`, `statement.md` and `sample_solution/`. The
[authoring guide](problem-authoring.md) covers every key and function.

```bash
grade dev problems/arrays/two_sum --solution problems/arrays/two_sum/sample_solution
```

`grade dev` prints a **Public checks** section, then a **Hidden checks**
section, then which set failed, if any. It exits 0 only when both pass. It
also warns when `scoring.total_points` disagrees with the points the public
checks award.

| Option | |
|---|---|
| `--output FILE` | Full JSON result, including each failure's `cause` and `log` (the expected output). |
| `--student-output FILE` | The same result with `cause` and `log` removed: what a student may see. |
| `--verbose` | Expected output and logs in the terminal. |
| `--timeout SECONDS` | Overrides the problem's `time_limit`. |
| `--sandbox docker` | Run the program in Docker with no network (Linux only; this is what the grader uses). |

`grade results faculty.json` prints a result with every `cause` and `log`
removed, for pasting where students can see it.

`--sandbox docker` covers running the program, not building it: C, C++ and
Java are compiled on your machine first. Before you grade folders you
collected yourself, cut them down to source files and delete symlinks
([how, and why](../README.md#grading-on-your-own-computer)).

Keep expected answers out of hint text. Hints are shown to students on
purpose.

## Publish

Publishing splits one folder into two trees:

```bash
grade publish problems/arrays/two_sum \
  --tests ../course-tests --samples ../course-samples --slug arrays/two_sum
```

| Tree | Gets | Who can read it |
|---|---|---|
| `--tests` | everything except `sample_solution/`, and `.github/workflows/grade.yml` | faculty and the grader (make the repo private) |
| `--samples` | `suite.yaml`, `statement.md`, `checks.py` | students (make the repo public; practice sends no token) |

`publish` refuses a slug that is not `topic/problem`, and stops without
writing anything if the samples tree already contains a `checks_hidden.py`
anywhere. Commit and push both trees with the tool you already use, then tell
students the samples repo name (`GRADCLI_PUBLIC_REPO`).

## Graded submits: what exists and what you write and host

One graded submit per student per problem works like this:

```
student                   course App (you write and host it)   GitHub
grade login  ───────────────────────────────────────────▶  device flow, scope read:user
grade submit ──zip + token──▶ accept_zip()
                              ├ identity: GET /user with the student token
                              ├ roster check by numeric id
                              ├ create refs/gradcli/slots/<slug>/<id>  (the lock)
                              ├ commit the files to the submissions repo
                              └ dispatch grade.yml in the tests repo ──▶ hidden checks, program in Docker
```

**In this repository and tested:** the `login` and `submit` client, the
submit rules in `gradcli.policy.accept_zip`, `grade roster add`,
`grade reset`, and the `grade.yml` template.

**Not in this repository:** the course App, the service at
`GRADCLI_SUBMIT_URL`. Nothing here listens on that URL. Until you deploy one,
`grade submit` tells students graded submits are not on yet.

The App receives a `POST` with the zip as the body,
`Authorization: Bearer <student token>` and `X-GradCLI-Slug: topic/problem`,
and calls:

```python
from gradcli.policy import PolicyError, accept_zip, parse_roster

roster = parse_roster(roster_yml_text)
try:
    result = accept_zip(ops, token, slug, zip_bytes, roster)
except PolicyError as exc:  # a refused zip; no ref was created
    respond(400, {"accepted": False, "reason": str(exc)})
else:
    # result.reason: "accepted", "not on roster", "already submitted", "retry", ...
    status = 200 if result.accepted else (401 if result.reason == "unknown token" else 409)
    respond(status, {"accepted": result.accepted, "reason": result.reason})
```

`respond` stands for however your web framework sends a reply.

`ops` is your GitHub client with five methods: `identity(token)` returning
`Identity(user_id, login)` (raise `PolicyError` for a bad token),
`create_ref(ref)` returning `False` if it exists (this must be atomic; GitHub's
create-ref call is), `delete_ref(ref)`, `commit(slug, user_id, login, files)`
and `dispatch(slug, user_id)`. `accept_zip` checks the zip before any ref
exists: no path escapes, no `checks.py`, `checks_hidden.py` or `.github`, at
most 1 MB. A zip that breaks these rules (or is not a zip) raises
`PolicyError` instead of returning a result. Then it looks up the student,
checks the roster, and creates the slot ref before it commits or dispatches
anything. If `commit` or `dispatch` raises, it deletes the ref so the student
can retry. Once dispatched, the slot stays used even if the program fails.
Reply with HTTP 200 for accepted, 400 for a refused zip, 401 for a bad token
and 409 for any other refusal, and a JSON body
`{"accepted": ..., "reason": ...}`. `grade submit` shows the reason to the
student.

`tests/test_e2e.py` contains a working in-memory App (`CourseApp`) that does
exactly this, driven by the real `grade` command. Use it as the reference.

### The OAuth app and the faculty token

Graded submits need two things from GitHub besides the three repos.

**An OAuth app, for `grade login`.** Create it under your organization's
Settings, Developer settings, OAuth Apps (or your own account's). The
homepage and callback URLs are not used by `grade login`, so any URL of
yours will do. After creating it, tick **Enable Device Flow** in the app's
settings, or `grade login` cannot start. Its Client ID is
`GRADCLI_CLIENT_ID`, which you give students. Students need no client secret.

**A faculty token, `GRADCLI_APP_TOKEN`.** `grade roster add` uses it to look
up a login's numeric id, `grade reset` uses it to delete a slot ref in the
submissions repo, and the grader workflow uses it, as a tests-repo secret,
to check out the submission. A fine-grained personal access token covers
that: resource owner your organization, access to the submissions repo only,
and the repository permission Contents set to read and write (Metadata read
is added automatically). Avoid a classic token with the `repo` scope, which
reaches every repository you can. Note the token's expiry date: once it
expires, resets and grading stop. Your course App needs its own credentials
for its five operations, including running `grade.yml` in the tests repo.

Nobody has set these up for a live course yet, so if a GitHub settings page
looks different, follow GitHub's own docs for OAuth apps and fine-grained
tokens.

### Roster and second chances

```bash
export GRADCLI_APP_TOKEN=...                       # faculty token, never on a student machine
grade roster add octocat --roster roster.yml       # looks up the numeric id on GitHub

export GRADCLI_SUBMISSIONS_REPO=your-org/course-submissions
grade reset octocat arrays/two_sum                 # deletes the slot ref: one more submit
```

The roster is keyed by GitHub's numeric id (the login is kept next to it
only as a label), so a renamed account keeps its place and a typed id can
never enroll the wrong person.

### The grader workflow

`grade publish` writes `.github/workflows/grade.yml` into the tests tree. It
runs only on `workflow_dispatch` with `slug`, `user_id` and
`submission_path`, and:

1. checks out the tests repo and the submission (with `GRADCLI_APP_TOKEN`,
   only in that step, and without leaving credentials in `.git/config`),
2. installs Python 3.12, JDK 21 (Java is compiled on the runner with
   `--release 21` for the sandbox image's Java 21 runtime) and GradCLI,
3. runs `grade dev --sandbox docker` with every token cleared: the student
   program runs in a container with no network, 512 MB, 256 processes, as
   the runner's own user (not root on GitHub-hosted runners), with only the
   solution folder mounted. C, C++ and Java are compiled on the runner,
   outside the container, so a crafted C or C++ build can read the hidden
   checks (see the README's
   [what it doesn't catch](../README.md#what-it-doesnt-catch)),
4. fails the run if grading itself broke (no `student.json`), but not when
   the student's program fails,
5. keeps `faculty.json` and `student.json` as a run artifact.

Set on the tests repo: the secret `GRADCLI_APP_TOKEN`, and the variable
`GRADCLI_SUBMISSIONS_REPO`. The workflow installs
`gradcli @ git+https://github.com/nvmaditya/Grad-CLI@v1.0.0`. That tag must
exist, or set the repository variable `GRADCLI_PIP_SPEC` to another pip
requirement (a fork, a commit).

The template's structure is tested, and a Docker-only test runs its Grade
step's script against a published tree (CI's Docker job runs it). The
workflow itself has not yet been dispatched on GitHub.

## Classroom files (preview)

```bash
grade course add cs-fall --name "CS Fall"
grade course roster-add cs-fall --id 583231 --username octocat
grade assignment add cs-fall hello --name "Hello"
grade assignment test-add cs-fall hello --name "prints hello" --type io --points 2
```

These write `classroom.json`, `roster.csv` and `assignments.json` under
`gradecli/` (that spelling is intended; change it with `--root`). They are a preview of running a course from one private
repo on a free GitHub organization. Creating that repo, team invites, starter
repos, tag-based submits and a score book are on the
[roadmap](../README.md#roadmap).
