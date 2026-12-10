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
  variational-autoencoders/
    pyproject.toml        member deps (torch CPU wheels, marimo, …)
    explore.py            a marimo notebook (the source); cells are named for embedding
    explore.ipynb         exported from explore.py by run.py, with outputs (the site reads it)
    public/               files the notebook writes for its live cells (served by the site)
```

A member is either a Jupyter notebook (`.ipynb`) or a [marimo](https://marimo.io) notebook
(`.py`). marimo notebooks can have cells that run live on the site (marimo islands); see
the `notebooks` skill.

## Add a notebook

```sh
mkdir notebooks/<topic>
# write notebooks/<topic>/pyproject.toml (copy an existing member, set name + deps)
uv sync --all-packages                    # from notebooks/, installs every member's deps
```

Open `explore.ipynb` with `uv run jupyter lab` (or VS Code, selecting the `.venv` kernel),
and a marimo notebook with `uv run marimo edit <topic>/explore.py`. In VS Code's marimo
extension, pick `notebooks/.venv/bin/python` as the kernel, not **marimo sandbox**: the
sandbox installs only the packages listed in the file, so the imports fail, and saving
writes a `# /// script` header into it. Run all cells once (training comes from the
`__marimo__/` cache) before the sliders do anything.

A marimo notebook's exported `.ipynb` is also its Jupyter version, for readers who don't
use marimo: `run.py` puts the title first, adds a kernelspec, and adds a first cell that
installs marimo (the cells still use `mo` for text and layout). Training runs normally
there, because the notebook caches through `mo.persistent_cache` only inside marimo. If the
notebook has sliders or layouts, `run.py` also adds the cell in `marimo_in_jupyter.py`
(collapsed on Colab): there, each `mo.ui.slider` stays at its starting value, shown as text,
and `mo.hstack`/`mo.vstack` show their items one below the other, so those cells show fixed
figures. The export is deliberately not interactive; the sliders move in marimo and molab.
It covers `mo.ui.slider`, `mo.hstack` and `mo.vstack`; `run.py` prints a note for any other
`mo.ui` element, which shows nothing in Jupyter. Each embedded marimo cell on the site links to the notebook in molab (marimo's hosted
notebooks, everything works) and its export in Colab; both open the file from GitHub's
`main` branch, so they work once it is merged and pushed.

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
uv run python run.py variational-autoencoders   # only the members named
# (a marimo notebook is executed and exported to the .ipynb the site reads; use run.py
# for it, which also makes the export run in plain Jupyter and Colab)
# or a single Jupyter notebook (--all-packages gives the shared env every member's deps):
uv run --all-packages jupyter nbconvert --to notebook --execute --inplace \
    byte-pair-encoding/explore.ipynb
```

Then `cargo run -- lint` (from the repo root) checks that every `notebook` embed resolves
to an existing notebook and tag.
