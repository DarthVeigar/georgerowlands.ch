# notebooks/

A [uv workspace](https://docs.astral.sh/uv/concepts/projects/workspaces/) of small,
exploratory notebooks. Specific **cells** are embedded into wiki concept pages (code +
output) via the `notebook` fenced directive — see the `notebooks` skill in `.agents/skills/`.

Each subdirectory is a workspace **member** with its own `pyproject.toml` (its own
dependencies), all resolved into one shared `uv.lock` and `.venv`. Jupyter itself lives in
the workspace-root dev dependencies, so any member can be executed.

## Layout

```text
notebooks/
  pyproject.toml          workspace root + shared Jupyter tooling
  uv.lock                 single shared lockfile (committed)
  byte-pair-encoding/
    pyproject.toml        member deps (matplotlib, …)
    explore.ipynb         the notebook; cells are tagged for embedding
```

## Add a notebook

```sh
mkdir notebooks/<topic>
# write notebooks/<topic>/pyproject.toml (copy an existing member, set name + deps)
uv sync --all-packages                    # from notebooks/, installs every member's deps
```

Open `explore.ipynb` with `uv run jupyter lab` (or VS Code, selecting the `.venv` kernel).

## Tag cells for embedding

Cells are referenced from the wiki **by tag**, never by index (so reordering never breaks
an embed). In Jupyter set a cell's tag via the property inspector (the gear icon →
*Common Tools* → *Add Tag*); in VS Code use the cell's `...` menu → *Add Cell Tag*. The
tag is stored in the cell's `metadata.tags`.

A concept page then embeds it with:

````markdown
```notebook byte-pair-encoding/explore.ipynb
cells: corpus, bpe-implementation, bpe-example
```
````

## Execute (store outputs)

Embeds render the **stored** outputs of an executed notebook, so the site builds with no
Python. Re-run after changing a notebook:

```sh
uv run python run.py                      # execute every member notebook in place
# or a single one (--all-packages gives the shared env every member's deps):
uv run --all-packages jupyter nbconvert --to notebook --execute --inplace \
    byte-pair-encoding/explore.ipynb
```

Then `cargo run -- lint` (from the repo root) checks that every `notebook` embed resolves
to an existing notebook and tag.
