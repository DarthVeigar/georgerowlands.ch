---
name: notebooks
description: "Embedding executed notebook cells into concept pages and authoring the notebooks behind them: the notebook directive, tags and cell ranges, running notebooks in the notebooks/ uv workspace, when to embed versus paste code, plotting helpers, and interactive ipywidget cells. Use whenever a page embeds or should embed a notebook cell, or a notebook in notebooks/ is written or run."
---

# Notebook embeds

Use this skill when a page shows code together with its result, or when you write or run a notebook in `notebooks/`. In short:

1. Decide whether an embed is right at all (When to embed).
2. Write or extend the notebook in `notebooks/<topic>/`, keep plotting boilerplate in untagged helper cells, and tag the cells to embed.
3. Execute the notebook so the outputs are stored, and commit the executed `.ipynb`.
4. Add the `notebook` directive to the page, and run `wiki lint`.

## When to embed

When the **output** is the payoff (a printed result that confirms a worked example, a plot that comes out of real computation, a table), embed an executed notebook cell rather than pasting a static block. Author the notebook in the repo-level `notebooks/` uv workspace, tag the cells, and reference them by tag (or by index, an index range `N-M`, or a tag range `first..last`):

````
```notebook byte-pair-encoding/explore.ipynb
cells: corpus, bpe-implementation, bpe-example
```
````

Keep a hand-written `` ```python `` block for short, illustrative snippets that need not run (pseudocode, an API sketch, a few lines making a point). Reach for an embed when you want code and its result shown together and kept honest as the code changes. The tagging workflow and the `wiki lint` checks are under Mechanics below.

**Hide plotting boilerplate behind a named function.** An embedded cell that produces a figure should read as data plus intent, not matplotlib setup: define the plotting logic in a separate *untagged* cell as a function whose name and parameters say what it draws (`plot_encoding_heatmap(encodings, title, token_labels=None)`), and embed only the cell that builds the data and calls it. The helper still runs in the committed notebook, so the stored figure stays honest, but the concept page shows two or three meaningful lines instead of axis styling.

Use an **`interactive`** cell (a real ipywidget the reader can drive live, opt-in) only when *manipulating* a parameter is the insight, like a slider over the number of BPE merges. It is a deliberate, heavier choice (it loads an in-browser Python kernel on demand); a static embed is the default. Mechanics are below.

## Mechanics

- **Notebook embeds:** pull executed cells (code + output) from a notebook into a concept page with a fenced `notebook` directive. Cells are addressed **by tag** (preferred, since tags survive reordering), or by 1-based cell index, an index range `N-M`, or a tag range `first..last`:

  ````
  ```notebook byte-pair-encoding/explore.ipynb
  cells: corpus, bpe-implementation, bpe-example
  ```
  ````

  The path is relative to the repo-level **`notebooks/`** uv workspace (one member dir per topic; see `notebooks/README.md`). Tags are the cells' Jupyter `metadata.tags`; indices count every cell as shown in Jupyter (only code cells within a range are rendered). The site renders each cell as a highlighted code plate plus a styled output block (stdout, matplotlib PNGs, HTML tables); Obsidian shows the directive as an inert code block (fine). Outputs are read from the **committed, executed** `.ipynb`, so the site builds with no Python.

  Workflow: author the notebook in `notebooks/<topic>/`, tag the cells you'll embed, execute it (`cd notebooks && uv run python run.py`) so outputs are stored, add the directive, then `wiki lint` (it errors on a missing notebook, an unknown tag, an out-of-range index, or an empty `cells:`).

  **Interactive cells (optional).** Add an `interactive` line to make a cell *live* on the site: clicking "make interactive" runs it in the browser via a JupyterLite/Pyodide kernel (thebe-lite), so a real **ipywidget** renders in-page.

  ````
  ```notebook byte-pair-encoding/explore.ipynb
  cells: bpe-interactive
  setup: bpe-data-helpers, corpus, bpe-implementation, bpe-widget-helper
  interactive
  ```
  ````

  A live cell must either be **self-contained** or declare prerequisite code-cell tags on a `setup:` line. Setup cells execute invisibly in order, in the same browser kernel, before the visible interactive cell. This lets a normal multi-cell notebook reuse one corpus and implementation without copying them into the widget cell. Keep setup cells limited to data, imports, and definitions that the live cell needs. In the standalone `.ipynb`, place those cells before the widget and run the notebook in order. Use real `ipywidgets`/`anywidget` so the widget works in both environments. Author the widget with **anywidget** (its `_esm` builds clean DOM, e.g. `.bpe-slider`); put **all styling in `site/src/app.css`** (`.note .nb-live …`), not in the cell's `_css`. The thebe runtime is self-hosted: `site/scripts/sync-thebe.mjs` vendors it into `static/thebe/` at build (nothing loads until the reader opts in). It is pure progressive enhancement over the static output.

## Before you finish

- The notebook was executed after the last change, and the executed `.ipynb` is committed.
- Every embedded cell is addressed by tag.
- An `interactive` cell is either self-contained or lists its `setup:` cells, and its styling lives in `site/src/app.css`.
- `wiki lint` passes.
