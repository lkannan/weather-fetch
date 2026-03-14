# weather-fetch

A minimal Python CLI that fetches current weather for any city using the [open-meteo API](https://open-meteo.com/) — free, no API key needed.

Built as a hands-on introduction to **uv** — the modern Python package manager that replaces pyenv, venv, pip, pip-tools, and twine in one fast binary.

```
$ uv run main.py Bangalore
Bangalore: 28.4°C, windspeed 12.0 km/h

$ uv run main.py "New York"
New York: 4.2°C, windspeed 22.0 km/h
```

---

## Table of contents

- [What is uv?](#what-is-uv)
- [Project files explained](#project-files-explained)
- [Quickstart](#quickstart)
- [uv workflow reference](#uv-workflow-reference)
- [Key concepts](#key-concepts)
- [Common commands](#common-commands)
- [FAQ](#faq)

---

## What is uv?

uv is a single binary written in Rust that replaces the entire Python toolchain you used to need:

| Old way | uv equivalent |
|---|---|
| `pyenv install 3.12` | `uv python install 3.12` |
| `python -m venv .venv` | `uv venv` (or automatic on first `uv add`) |
| `pip install requests` | `uv add requests` |
| `pip-compile requirements.in` | `uv lock` |
| `pip install -r requirements.txt` | `uv sync` |
| `twine upload dist/*` | `uv publish` |

It is 10–100x faster than pip because packages are resolved and installed in parallel, and aggressively cached across projects.

Install it once, globally:

```bash
# macOS / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows (PowerShell)
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

# verify
uv --version
```

---

## Project files explained

After running `uv init weather-fetch`, six files are created. Here is what each one does and who owns it.

```
weather-fetch/
├── pyproject.toml      ← you edit this — declares deps, name, Python version
├── uv.lock             ← uv owns this — exact pinned versions + hashes, never edit manually
├── .python-version     ← you can edit — pins the local Python version (e.g. 3.12)
├── main.py             ← your code — uv doesn't care about this
├── .gitignore          ← pre-filled with .venv/ and __pycache__/
└── README.md           ← this file
```

`.venv/` is not listed because uv creates it lazily — it appears after your first `uv add` or `uv sync`, and `.gitignore` already excludes it from git.

### pyproject.toml

The single source of truth for your project. You declare what you want here — version ranges are fine.

```toml
[project]
name = "weather-fetch"
version = "0.1.0"
requires-python = ">=3.12"
dependencies = [
    "requests>=2.32.3",
]

[tool.uv.dev-dependencies]
dev = [
    "rich>=13.9.4",
]
```

uv updates this automatically when you run `uv add` or `uv remove`. You can also hand-edit it.

### uv.lock

Machine-generated. Records the exact resolved version and SHA256 hash of every package and every transitive dependency. Never edit this manually — run `uv lock` to regenerate it.

**Always commit this file.** It is what guarantees that a teammate running `uv sync` gets the exact same environment as you.

### .python-version

A one-line file containing just the Python version, e.g. `3.12`. uv reads this when creating the virtual environment. To switch Python versions:

```bash
# edit .python-version to say 3.13, then:
rm -rf .venv
uv sync          # uv auto-fetches 3.13 if not installed, recreates .venv
```

---

## Quickstart

Clone and run in under 30 seconds:

```bash
git clone https://github.com/lkannan/weather-fetch
cd weather-fetch

uv sync                        # installs exact deps from uv.lock
uv run main.py Tokyo           # run — no manual venv activation needed
```

That's it. `uv sync` reads `uv.lock` and installs the exact same packages regardless of what machine you're on.

---

## uv workflow reference

This is the standard workflow you will use for every uv project.

### Step 1 — create a project

```bash
uv init myapp                  # creates project scaffold in new folder
uv init myapp --python 3.12    # specify Python version upfront
uv init                        # initialise in the current directory
```

### Step 2 — add dependencies

```bash
uv add requests                # add a runtime dependency
uv add --dev pytest rich       # add dev-only dependencies (not shipped)
uv add "httpx>=0.27"           # add with a version constraint
uv add -r requirements.txt     # migrate from an existing requirements file
```

`uv add` does three things at once: installs the package, updates `pyproject.toml`, and updates `uv.lock`.

### Step 3 — install / sync the environment

```bash
uv sync                        # install all deps from uv.lock (creates .venv if missing)
uv sync --no-dev               # production only — skip dev dependencies
```

Use this after cloning a repo or after manually editing `pyproject.toml`.

### Step 4 — run your code

```bash
uv run main.py                 # runs inside the project venv — no activation needed
uv run main.py "New York"      # pass arguments normally
uv run pytest                  # run any command inside the venv
uv run python -c "import sys; print(sys.version)"
```

`uv run` auto-syncs if the environment is stale. You never need to `source .venv/bin/activate`.

### Step 5 — manage the lockfile

```bash
uv lock                        # regenerate uv.lock (after editing pyproject.toml manually)
uv lock --upgrade              # upgrade all packages to latest compatible versions
uv lock --upgrade-package rich # upgrade one specific package
uv tree                        # show the full dependency tree
```

### Step 6 — remove dependencies

```bash
uv remove requests             # remove a package (updates pyproject.toml + uv.lock)
```

---

## Key concepts

### pyproject.toml vs uv.lock

Think of them as a recipe vs a photograph:

- `pyproject.toml` is the recipe — you write `requests>=2.28` meaning "this version or newer is fine"
- `uv.lock` is the photograph — uv writes `requests==2.32.3` + a SHA256 hash, locking everything down exactly

Both files go into git. The lockfile is what makes `uv sync` on a teammate's machine produce an identical environment to yours.

### uv run vs activating the venv

You do not need to activate the virtual environment when using uv. `uv run <command>` handles activation transparently for that one command. This means you can never accidentally run code in the wrong environment.

If you do want to activate manually (e.g. for an IDE or interactive shell):

```bash
source .venv/bin/activate      # macOS / Linux
.venv\Scripts\activate         # Windows
```

### Runtime deps vs dev deps

```bash
uv add requests                # runtime — goes into [project] dependencies
                               # installed in production, shipped with your package

uv add --dev pytest rich       # dev only — goes into [tool.uv.dev-dependencies]
                               # skipped when someone pip-installs your package
                               # skipped by: uv sync --no-dev
```

### uvx — run tools without installing them

```bash
uvx ruff check main.py         # lint without adding ruff to your project
uvx black main.py              # format without installing black
uvx httpie https://api.example.com
```

`uvx` downloads the tool into a temporary cache, runs it, and discards it. Identical to `npx` in Node. Use it for tools you run occasionally and don't want polluting your `pyproject.toml`.

For tools you run constantly, install them globally instead:

```bash
uv tool install ruff           # install globally, available everywhere
uv tool list                   # see what's installed
```

### Switching Python versions

```bash
uv python list                 # see what versions uv knows about
uv python install 3.13         # download and install Python 3.13
uv python pin 3.13             # update .python-version to 3.13

rm -rf .venv && uv sync        # recreate venv with the new Python
uv run python --version        # verify
```

---

## Common commands

### Day-to-day

```bash
uv run main.py                 # run the project
uv add <package>               # add a dependency
uv remove <package>            # remove a dependency
uv sync                        # sync environment to lockfile
uv tree                        # inspect the dependency tree
```

### One-off tools

```bash
uvx ruff check .               # lint
uvx ruff format .              # format
uvx mypy main.py               # type check
```

### Python version management

```bash
uv python list                 # list available versions
uv python install 3.13         # install a version
uv python pin 3.13             # pin for this project
```

### Lockfile management

```bash
uv lock                        # update lockfile after manual pyproject.toml edits
uv lock --upgrade              # upgrade all packages
uv export --format requirements-txt > requirements.txt   # export for systems without uv
```

### Build and publish

```bash
uv build                       # build wheel + sdist into dist/
uv publish                     # upload to PyPI
uv publish --index testpypi    # upload to TestPyPI
```

### uv itself

```bash
uv self update                 # update uv to the latest version
uv --version                   # check current version
```

---

## FAQ

**Do I need to activate the venv?**
No. `uv run` handles it. Only activate manually if your IDE or an external tool specifically needs it.

**Should I commit uv.lock?**
Yes, always — for applications and scripts. It is what guarantees reproducible installs. The only exception is library packages intended for broad distribution, where you may want to let the installer resolve their own compatible versions.

**Should I commit .venv/?**
No. It is pre-listed in `.gitignore`. The lockfile is how you share the environment, not the folder.

**Can I still use pip inside a uv project?**
Yes. `uv pip install <package>` works as a drop-in replacement and operates on the same `.venv`. But prefer `uv add` so `pyproject.toml` and `uv.lock` stay in sync.

**What if a teammate doesn't have uv?**
Export a `requirements.txt` for them:
```bash
uv export --format requirements-txt > requirements.txt
```

**How do I update all packages?**
```bash
uv lock --upgrade
uv sync
```

**uv says it can't find Python 3.13 — what do I do?**
```bash
uv python install 3.13
uv sync
```
uv downloads and manages Python versions itself — no need for pyenv.

---

## Resources

- [uv documentation](https://docs.astral.sh/uv/)
- [open-meteo API docs](https://open-meteo.com/en/docs)
- [uv GitHub repository](https://github.com/astral-sh/uv)
- [pyproject.toml specification](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/)