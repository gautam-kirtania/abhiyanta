# Contributing to Abhiyanta

Thank you for your interest in Abhiyanta. This guide explains how to report problems,
suggest ideas and send code changes. It is written for people outside the project, so it
assumes no inside knowledge.

Abhiyanta is at an early stage and is run by a small team. Changes to the code go through
pull requests that a maintainer reviews and merges. Anyone can fork the repository, open
issues and send pull requests.

Everyone taking part must follow the [code of conduct](CODE_OF_CONDUCT.md).

## Contents

- [Ways to help](#ways-to-help)
- [Security problems](#security-problems)
- [Reporting a bug](#reporting-a-bug)
- [Suggesting a feature](#suggesting-a-feature)
- [Asking a question](#asking-a-question)
- [Before you write code](#before-you-write-code)
- [Making a change, step by step](#making-a-change-step-by-step)
- [What a good pull request looks like](#what-a-good-pull-request-looks-like)
- [Commits and sign-off](#commits-and-sign-off)
- [Code standards](#code-standards)
- [Changing the database](#changing-the-database)
- [Changing the API](#changing-the-api)
- [AI-assisted contributions](#ai-assisted-contributions)
- [What happens after you open a pull request](#what-happens-after-you-open-a-pull-request)
- [Labels](#labels)
- [License](#license)

## Ways to help

You don't need to write code to help:

- Report bugs, with clear steps to reproduce them.
- Suggest features, explaining the problem they solve.
- Improve the documentation, including fixing typos and unclear wording.
- Try the quick start on your machine and report anything that didn't work.
- Review open pull requests and comment on them.
- Answer questions in issues.

If you want to write code, issues labelled
[`good first issue`](https://github.com/gautam-kirtania/abhiyanta/labels/good%20first%20issue) are small and well described.

## Security problems

**Never report a security problem in a public issue, pull request or discussion.**

Use **Report a vulnerability** on the repository's
[Security tab](https://github.com/gautam-kirtania/abhiyanta/security/advisories/new). Only the maintainers can see the report.
[SECURITY.md](SECURITY.md) explains what counts as a security problem.

Security problems include anything that lets one organization see or change another's
data, lets code in a sandbox reach the control plane or other sandboxes, or exposes stored
keys.

## Reporting a bug

1. **Search first.** Check [open and closed issues](https://github.com/gautam-kirtania/abhiyanta/issues?q=is%3Aissue) to see
   whether someone has already reported it. If so, add a comment with any new details
   instead of opening a new issue. A thumbs-up reaction is enough to show it affects you
   too.
2. **Use the latest code.** Check that the bug still happens on the `main` branch.
3. **Open an issue** with the **Bug report** form and fill in every required field.

A useful bug report contains:

- **What you did:** the exact steps, commands or clicks, in order.
- **What you expected** to happen.
- **What actually happened:** the full error message and relevant log lines, pasted as
  text, not as a screenshot.
- **Your environment:** operating system, how you ran Abhiyanta (Docker Compose or from
  source), and the commit or version.
- **How often it happens:** every time, or only sometimes.

Before pasting logs, remove passwords, API keys, tokens, email addresses and anything
else private. Issues are public and can't be fully deleted.

One bug per issue, please. Two unrelated problems in one issue are hard to track and
close.

## Suggesting a feature

1. Search existing issues to see if it has been suggested.
2. Read the [architecture overview](docs/architecture.md) so your idea fits the design.
3. Open an issue with the **Feature request** form.

Describe the **problem** before the solution. "I can't tell which sessions are waiting for
me without opening each one" is more useful than "add a red dot to the list", because there
may be a better way to solve it.

Large or design-changing ideas will be discussed before anyone writes code. Some ideas
will be declined even if they are good, to keep the project small enough to maintain. The
design document's "not in version 1" list covers things such as a full browser IDE and
version control other than GitHub.

## Asking a question

Open an issue with the **Question** form. Search existing issues first, and say what you
have already tried.

## Before you write code

**Open or comment on an issue before starting anything larger than a small fix.** This
avoids two people working on the same thing, and avoids you spending time on a change that
can't be accepted.

These need no issue first:

- Fixing typos, broken links or unclear documentation.
- Fixing an obvious small bug, a few lines long.
- Adding a missing test.

These need agreement in an issue first:

- New features or new API endpoints.
- Changes to the database schema or migrations.
- Changes to tenant isolation, authentication, permissions or sandboxing.
- New dependencies.
- Large refactors or file moves.

To claim an issue, comment that you would like to work on it and wait for a maintainer to
assign it to you. If you stop working on it, please say so, so someone else can pick it up.
An issue with no visible progress for two weeks may be reassigned.

## Making a change, step by step

You don't have write access to this repository, so you work on your own copy (a **fork**)
and then ask for your changes to be pulled in.

### 1. Fork and clone

Click **Fork** at the top of the repository page. Then, on your computer:

```sh
git clone https://github.com/<your-username>/abhiyanta.git
cd abhiyanta
git remote add upstream https://github.com/gautam-kirtania/abhiyanta.git
```

### 2. Set up your environment

You need:

- [Docker](https://docs.docker.com/get-docker/) with Compose, for PostgreSQL
- [uv](https://docs.astral.sh/uv/getting-started/installation/), for Python
- [Node.js](https://nodejs.org/) 22.22.2 or later in the 22 line, or 24.15 or later
- `make`, which macOS and most Linux systems already have

Then run:

```sh
make install   # install Python and web dependencies
make db        # start PostgreSQL in Docker
make migrate   # create the tables
make check     # run everything CI runs, except the container and browser tests
```

If `make check` passes, your setup is ready. If it fails on a fresh clone, that's a bug
worth reporting.

To run the app while you work, use two terminals:

```sh
make dev-api   # API on http://localhost:8000, interactive docs at /api/v1/docs
make dev-web   # web app on http://localhost:5173
```

### 3. Create a branch

Never work directly on `main`. Start each change from an up-to-date `main`:

```sh
git checkout main
git pull upstream main
git checkout -b fix-health-timeout
```

Name the branch after the change, with lowercase words and hyphens.

### 4. Make your change

- Keep the change focused on one thing.
- Add or update tests for the behaviour you change.
- Update the documentation if behaviour or setup changes.
- Run `make check` before every push.

### 5. Commit with sign-off

```sh
git add <files>
git commit -s -m "Fix health check hanging when the database is slow"
```

The `-s` is required. See [Commits and sign-off](#commits-and-sign-off).

### 6. Push and open a pull request

```sh
git push origin fix-health-timeout
```

GitHub will show a **Compare & pull request** button. Fill in the pull request form,
including the issue it closes, such as `Closes #12`.

### 7. Keep it up to date

If `main` has moved on and your pull request conflicts, update your branch:

```sh
git fetch upstream
git rebase upstream/main
git push --force-with-lease origin fix-health-timeout
```

Force-pushing is fine on your own branch. Never force-push to `main` in your fork if you
opened a pull request from it.

## What a good pull request looks like

- **Small.** Under about 400 changed lines is easiest to review. Split bigger work into a
  series of pull requests that each make sense on their own.
- **Focused.** One fix or feature. Don't mix in formatting changes or unrelated clean-up.
- **Linked.** It references the issue it addresses.
- **Explained.** The description says what changed, why, and how you tested it. Include
  screenshots for visible web changes.
- **Green.** All checks pass. A first-time contributor's checks start once a maintainer
  approves them, which is a GitHub safety feature for public repositories.
- **Complete.** No commented-out code, debug prints or unfinished `TODO`s without an
  issue number.

Mark a pull request as a **draft** if you want early feedback before it's finished.

## Commits and sign-off

Every commit must be signed off. Signing off certifies the
[Developer Certificate of Origin](https://developercertificate.org/): that you wrote the
change, or have the right to submit it under the project's license.

`git commit -s` adds a line like this to the end of the commit message:

```text
Signed-off-by: Your Name <you@example.com>
```

The name and email come from your Git settings. You can use your GitHub no-reply address
if you don't want to publish your email.

If you forgot, fix the last commit with `git commit --amend -s --no-edit`, or every commit
on your branch with `git rebase --signoff upstream/main`. Then force-push your branch.

Commit messages:

- Start with a short summary of up to about 72 characters, in the imperative mood: "Add",
  "Fix", "Remove", not "Added" or "Fixes".
- Leave a blank line, then explain why the change was needed, if it isn't obvious.
- Reference issues in the body, not the summary.

## Code standards

CI runs these checks, and `make check` runs them locally.

**Tests**

Every change in behaviour needs a test. CI runs all of these on every pull request, and a
pull request can't be merged unless they pass:

- Python tests on two PostgreSQL versions (16 and 17), with at least 95% code coverage
- web tests, with at least 95% line coverage
- browser tests against the full stack built from the Docker images
- a check that the web app's API types match the server

Tests that need PostgreSQL are skipped on your machine if it isn't running, but they
always run in CI. Put a test next to the code it covers, in that package's `tests` folder.

**Python** (in `backend/`)

- Formatting and linting by Ruff: `uv run ruff format .` and `uv run ruff check .`
- Strict type checking by Pyright: `uv run pyright`
- Tests with pytest: `uv run pytest`. Tests that need PostgreSQL run against a throwaway
  database called `abhiyanta_test`.
- Everything that does input or output is asynchronous. Never call blocking code from a
  request handler, because one blocking call stalls every live connection in that process.
- Put shared message and event types in `backend/protocol`, not in the server or runner.

**TypeScript** (in `web/`)

- Strict TypeScript: `npm run typecheck`
- Tests with Vitest: `npm test`, or `npm run test:coverage` to check coverage
- Browser tests with Playwright, in `web/e2e`: start the stack with `make up`, then run
  `make e2e` in a second terminal
- Never edit `web/src/api/schema.ts` or `web/src/api/openapi.json` by hand. See
  [Changing the API](#changing-the-api).

**General**

- Prefer clear names and small functions over comments that explain unclear code.
- Add a dependency only when it clearly saves work, is maintained, and has a compatible
  license. Explain why in the pull request.
- Never commit secrets, real API keys or `.env` files.

## Changing the database

Tenant isolation is the most important property of this project. Database changes get
the closest review.

Create a migration from `backend/`:

```sh
uv run alembic -c db/alembic.ini revision --autogenerate -m "describe the change"
```

Autogenerate does not write security policies or grants, so add them by hand. A new
tenant-owned table must:

- have an `org_id` column;
- enable and force row-level security, with a policy, in its migration;
- grant `abhiyanta_app` only the operations it needs;
- include `org_id` in every foreign key to another tenant-owned table, because
  PostgreSQL's foreign key checks ignore row-level security;
- be covered by the isolation tests in `backend/db/tests`.

A test fails if a table with `org_id` lacks row-level security, and CI fails if the
migrations don't match the models. Read
[decision record 1](docs/decisions/0001-tenant-isolation.md) for the reasoning.

Never edit a migration that is already on `main`. Add a new one.

## Changing the API

After changing a Pydantic model or endpoint in the server, regenerate the web app's types
and commit the result:

```sh
make api-types
```

CI fails if the committed types don't match the server. Endpoints live under `/api/v1`.
Breaking changes to existing endpoints need discussion in an issue first.

## AI-assisted contributions

You may use AI tools, but you are responsible for every line you submit:

- Understand and be able to explain all of your change.
- Run and test it yourself. Don't submit code you haven't run.
- Say in the pull request description that you used AI tools, and for what.
- Don't open pull requests or issues generated in bulk without human review. They will be
  closed.

## What happens after you open a pull request

1. **Automatic checks run.** For first-time contributors they start after a maintainer
   approves them.
2. **A maintainer reviews it.** This is a small project, so a first response may take
   several days. If you have heard nothing after two weeks, a polite comment on the pull
   request is welcome.
3. **You respond to feedback.** Push new commits to the same branch; don't open a new pull
   request. Reply to each comment, or mark it resolved once addressed.
4. **A maintainer merges it,** usually as a single squashed commit. Only maintainers can
   merge.

A pull request may be closed without merging if it duplicates other work, goes against an
agreed design, has no linked issue for a large change, or gets no response to review
comments for 30 days. Closing isn't personal, and you're welcome to reopen the discussion
in an issue.

## Labels

Maintainers add labels to sort issues and pull requests:

| Label | Meaning |
| --- | --- |
| `bug` | Something doesn't work as described |
| `enhancement` | A new feature or improvement |
| `documentation` | Changes to docs only |
| `question` | Asking for information |
| `good first issue` | Small and well described; a good place to start |
| `help wanted` | Maintainers would welcome a pull request |
| `duplicate` | Already reported elsewhere |
| `wontfix` | Won't be worked on, with the reason in a comment |
| `invalid` | Not a problem with this project |

## License

By contributing, you agree that your contributions are licensed under the
[Apache License 2.0](LICENSE), the same license as the project.
