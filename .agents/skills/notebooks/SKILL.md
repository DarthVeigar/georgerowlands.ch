---
name: notebooks
description: "Embedding executed notebook cells into concept pages and authoring the notebooks behind them: the notebook directive, tags and cell ranges, running notebooks in the notebooks/ uv workspace, when to embed versus paste code, plotting helpers, interactive ipywidget cells, and marimo notebooks whose cells run live in the browser (islands). Use whenever a page embeds or should embed a notebook cell, or a notebook in notebooks/ is written or run."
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

**Embed results, not scaffolding.** Show code only where the code is the subject: a model's architecture, its objective or loss, the training loop, how a dataset is built, or a worked example whose steps are the point. Every other embedded cell shows a result, and its code is **one call** to a function whose name says what it shows: `show_blob_latent(blob_vae)`, `plot_losses(blob_history)`. A live cell is one call too, with no marimo layout in it: `show_beta_latent(beta_choice)`. The function takes the controls, reads their values and shows them above its figure. Everything else goes into named cells the page does not embed. That includes training runs (with their `cache` blocks) and bookkeeping such as loss histories. It also includes seeds, `torch.no_grad()`, exported arrays and the work a figure needs (which dimensions to draw, which statistics to plot). In `variational-autoencoders/explore.py`, `result_figures` holds these functions for the static cells (PyTorch) and `web_figures` holds them for the live ones (NumPy only); a live cell lists `web_figures` among its `setup:` cells. For training, embed a plot of the loss terms per epoch on the training and the validation data (`plot_losses`), not printed logs. Give a model small methods for what the figure functions do with it (`encode`, `decode`, `reconstruct`, `sample`).

Keep a hand-written `` ```python `` block for short, illustrative snippets that need not run (pseudocode, an API sketch, a few lines making a point). Reach for an embed when you want code and its result shown together and kept honest as the code changes. The tagging workflow and the `wiki lint` checks are under Mechanics below.

**Hide plotting boilerplate behind a named function.** An embedded cell that produces a figure should read as data plus intent, not matplotlib setup: define the plotting logic in a separate *untagged* cell as a function whose name and parameters say what it draws (`plot_encoding_heatmap(encodings, title, token_labels=None)`), and embed only the cell that builds the data and calls it. The helper still runs in the committed notebook, so the stored figure stays honest, but the concept page shows one meaningful call instead of axis styling.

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

## marimo notebooks and live cells (islands)

A notebook may instead be a [marimo](https://marimo.io) notebook: a plain `.py` file (`notebooks/<topic>/explore.py`) holding a `marimo.App`. Prefer marimo when cells should run **live** on the page, and for new notebooks generally (clean diffs, no hidden state, reactive cells). The Jupyter notebooks keep working unchanged.

- **Reference the `.py`** in the directive (` ```notebook variational-autoencoders/explore.py `). A cell's tag is its **marimo cell name**, the name of the cell's function (`def vae_loss(...)` in the file, shown as the cell name in the editor). Name every cell you embed, keep names stable, and leave helper cells named too.
- **Run it** with `cd notebooks && uv run python run.py <topic>`. That executes the notebook and exports `explore.ipynb` next to it, with outputs, plus its Jupyter version (below). The site and `wiki lint` read the exported `.ipynb`, so commit the `.py`, both `.ipynb` files, and anything the notebook writes to `<topic>/public/`. Edit only the `.py` (`uv run marimo edit <topic>/explore.py`).
- **Expensive cells** (training) go in `with cache("name"):` blocks, where an import cell defines `cache = mo.persistent_cache if mo.app_meta().mode else lambda name: contextlib.nullcontext()` (see `torch_imports` in `variational-autoencoders/explore.py`). In marimo a re-run then reuses the result until the block's code or inputs change; outside marimo (the Jupyter export, in Jupyter or Colab) `mo.persistent_cache` would raise, and the block simply runs. The cache lives in `__marimo__/` and is not committed. Everything the cell references counts as an input, plotting helpers included (a cell that trains and plots retrains when the plotting changes), so seed the training (`torch.manual_seed`): a re-run then reproduces the numbers a page quotes.
- **The Jupyter version.** From the export, `run.py` also writes `explore_jupyter.ipynb` (commit it too), the notebook for Jupyter and Colab: title first, a kernelspec, a first cell that installs marimo, and no controls. A control's definition is left out, each cell that reads `control.value` starts with `control = <its starting value>` instead, and the cells that showed controls show only the rest (`mo.hstack`/`mo.vstack` become one `display` per item), so they show fixed figures. That is deliberate: the Jupyter version is not interactive (the controls move in marimo, molab and on the site). So that a control can be taken out, give it a literal starting value (`value=-0.5`; a slider or number may start at its first argument), use it only as `control.value`, as an item of the stack the cell shows, or as an argument of a call (`show_beta_latent(beta_choice)`), and keep its definition on lines of its own. A function that is passed a control gets its plain starting value in the Jupyter version, so it must accept a value too and then show only its figure, as those in `web_figures` do. Sliders, range sliders, numbers, checkboxes, switches and text boxes qualify. Any other control stays as it was (blank in Jupyter), and `run.py` prints a note for it. Keep the rest runnable there: no marimo-only calls outside guards like `cache`, data paths from `mo.notebook_dir()` (the working directory outside marimo), and plot helpers that `plt.close(fig)` before returning the figure (Jupyter also draws every figure still open when a cell ends, so it would show twice). Every embed of a marimo notebook has icons in its code bar that open the `.py` in molab and the Jupyter version in Colab, from the repository's `main` branch.
- **Figure size:** marimo shows a figure at 100 px per inch of `figsize` and records that width with the PNG; the embed shows it at that width, capped by the column. Make full-width figures about 7.5 inches wide, so text appears at its real size. (A Jupyter figure without a recorded width is capped at 460 px.)
- **Live cells.** With `interactive`, a marimo cell becomes a **marimo island**: the static code plate and the stored output show at once, the page starts Python (Pyodide) in a web worker in the background, and once the cells have run in the reader's browser the code turns into marimo's editor and the output is live, with a re-run button in its "out · live" bar (the copy button in the code bar then copies the edited code). All island cells of one notebook on a page form **one reactive app**: a `mo.ui` slider defined in one cell re-runs every cell that reads it. So:
  - each cell appears at most once per page, either visible (`cells:`) or invisible (`setup:`). A later `setup:` may repeat an earlier cell, and it is only included once,
  - define UI elements in their own (setup) cell and read them in another one (the visible cell, or a function it passes them to), as marimo requires,
  - island cells and their setup cells must run in **Pyodide**: NumPy, matplotlib, pandas, scikit-learn and pure-Python packages work, PyTorch does not. Train in normal cells, have a cell write the arrays the live cells need (decoder weights, encodings) to `<topic>/public/`, and decode them with NumPy in the live cells. The site serves `public/` at `/notebooks/<topic>/` (`site/scripts/sync-notebook-assets.mjs`), and a live cell fetches it with `pyodide.http.pyfetch` when `sys.platform == "emscripten"` (see `web_assets` in `variational-autoencoders/explore.py`),
  - put plotting helpers in a NumPy/matplotlib-only cell so both the static and the live cells can use them.
- **Styling:** `site/src/app.css` maps marimo's CSS variables onto the site's, and marimo follows the theme toggle by itself (it reads `html[data-theme]`). marimo's widgets and editor live in shadow roots, into which marimo copies the site's stylesheets, so `:host …` rules in `app.css` style their insides. Do not style from inside a cell.

## Before you finish

- The notebook was executed after the last change, and the executed `.ipynb` is committed (for a marimo notebook: the `.py`, its exported `.ipynb` and its `public/` files).
- Every embedded cell is addressed by tag (for marimo, by cell name).
- Every embedded cell is code that is the subject of the page (architecture, objective, training loop, dataset, worked example), or one call that shows a result.
- An `interactive` cell is either self-contained or lists its `setup:` cells, and its styling lives in `site/src/app.css`. A live marimo cell and its setup cells use no package Pyodide lacks.
- `wiki lint` passes.
