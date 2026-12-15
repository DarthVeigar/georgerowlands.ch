---
title: uv
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [reference]
status: draft
hidden: true
sources: ["src:daafc69359"]
---

# uv

> One tool where Python previously needed five.

`uv` manages projects, dependencies, virtual environments, tools and Python interpreters themselves, replacing the roles of `pip`, `venv`, `pip-tools`, `pipx` and `pyenv`.

## Projects

```bash
uv init my-project        # create a project
uv add requests           # add a dependency
uv remove requests        # remove one
uv run main.py            # run, in the right environment
```

`uv run` is the command that makes the rest disappear. It creates a virtual environment matching the Python version and the dependencies in `pyproject.toml` if one does not exist, brings it up to date if it does, and then runs — so there is nothing to activate and no way to run against the wrong environment.

```bash
uv sync                   # make the environment match the lock file
uv tree                   # show the dependency tree
uv pip list               # list installed packages
```

(`uv list` is not a command; the source has it. `uv tree` is what answers the question it is asked for, and `uv pip list` is the flat form.)

## Locking

```bash
uv lock                              # pin every dependency to an exact version
uv lock --upgrade-package requests   # re-resolve just this one
uv lock --upgrade                    # re-resolve everything
```

The lock file is what makes an install reproducible: `pyproject.toml` records the constraints a human wrote, `uv.lock` records the exact versions they resolved to. Both belong in version control, and `uv sync` installs from the second.

## Workspaces

A **workspace** is several projects in one repository that share a single lock file and a single virtual environment — the right model for a monorepo, where the parts are developed together and must resolve to one consistent set of versions.

`uv init` inside an existing workspace joins it. `uv init --no-workspace` creates a standalone project instead.

## Tools

Tools are commands rather than dependencies — a linter, a formatter — and belong in their own isolated environment, not in the project's. This is `pipx`'s job, and `uv` does it:

```bash
uvx ruff check            # run it without installing anything, in an ephemeral environment
uv tool run ruff check    # the same command, spelled out

uv tool install ruff      # install it persistently
uv tool upgrade ruff
uv tool uninstall ruff
```

`uvx` for something used occasionally, `uv tool install` for something used constantly.

## Python versions

`uv` also installs interpreters. It checks whether the required version is present, and downloads it if not, so a project's Python version is as declaratively managed as its dependencies:

```bash
uv python list            # every version, installed or available
uv python install 3.12    # install one
```

The project's version is recorded in `.python-version`.
