# Wiki contract (SCHEMA + workflow)

This file is the contract for maintaining this wiki. Read it at the start of every session, then read `index.md`, then skim the last ~20 entries of `log.md` before doing anything.

This is a personal ML-research knowledge base built on Karpathy's "LLM-wiki" pattern. **You (the agent) orchestrate everything**; the `wiki` CLI is a deterministic helper you call via Bash.

## Lineage & references

- **Origin:** Andrej Karpathy's LLM-wiki idea, at https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f (immutable raw sources, then synthesized interlinked markdown, governed by a schema/workflow contract maintained by an agent; ingest / query / lint operations; "compounding artifacts").
- **Prior art:** the Nous Research `research-llm-wiki` skill (https://hermes-agent.nousresearch.com/docs/user-guide/skills/bundled/research/research-llm-wiki). A more general implementation using `entities/ + concepts/ + comparisons/ + queries/`, SHA256 source-hashing for drift, and `confidence`/`contested`/provenance frontmatter.
- **How this wiki differs (a deliberate specialization for one person's ML research):**
  - Collapsed to **`concepts/` (canonical) + `papers/` (thin views)** instead of the four-folder taxonomy.
  - Dropped (for now) SHA256 hashing, `confidence`/`contested` frontmatter, and per-paragraph provenance markers; revisit if the wiki grows.
  - **Added** for this domain: KaTeX-disciplined math, a binding **`[[style-guide]]`** (writing rules plus math notation), a standard image convention, and a notebook-embed system that pulls executed cells from a repo-level `notebooks/` uv workspace.

## Layers

1. **`raw/`:** immutable sources. Never edit files here. Subdirs: `papers/`, `books/`, `lectures/`, `assets/`. Corrections to a source go in the synthesized pages, never in `raw/`. (Runnable notebooks are *not* sources; they live in the repo-level `notebooks/` uv workspace, see Notebook embeds below.) `raw/` is **private**: it is its own private git repo (`digital-garden-sources`), cloned into `vault/raw/` and ignored by this one, because it holds lecture slides, exercises and solutions that must not be published. Commit new sources there, not here.
2. **Synthesized pages**, what you create and maintain:
   - **`concepts/` (CANONICAL).** All real substance lives here: explanations, math, figures. One file per topic (e.g. `residual-connections.md`, `linear-algebra.md`). Concepts are grouped first by domain (`concepts/mathematics/`, `concepts/machine-learning/`, `concepts/computer-science/`) and then, once a domain grows, by reader-facing track folders such as `optimization/`, `transformers/`, `embeddings/`, or `theory-of-computation/`. Cross-area concepts such as `transfer-learning.md` and `representation-learning.md` stay at the `machine-learning/` root. A large sub-area may add **one further grouping level**: `machine-learning/` contains a general track (`optimization/`) plus the `large-language-models/` **area**, whose own tracks (`language-modeling/`, `transformers/`, `decoding/`, `tuning-and-prompting/`, …) sit one level deeper; and `mathematics/probability-statistics/` groups its tracks (`probability-foundations/`, `distributions/`, `moments-dependence/`, `information-theory/`, `asymptotics-inference/`). Use only as much nesting as improves navigation, and keep sibling areas ready for what is coming (the LLM tracks are one corner of ML; `bayesian-learning/` and `reinforcement-learning/` are sibling areas, and a future `computer-vision/` area would sit alongside them). Wikilinks resolve by slug (filename only), so folder placement never affects `[[links]]`; keep filenames **globally unique** to avoid slug collisions. Image embeds are relative to the page: a page at `concepts/<domain>/` reaches assets with `![](../../assets/...)`, a page at `concepts/<domain>/<track>/` uses `![](../../../assets/...)`, and one at the deeper `concepts/<domain>/<area>/<track>/` (or `<domain>/<track>/<subtrack>/`) needs `![](../../../../assets/...)`. When you move a page to a different depth, re-count the `../` on every image or the linter flags it.
   - **`papers/` (THIN).** One page per paper: a short abstract-style summary, its key contribution, your personal takeaways, and `[[wikilinks]]` to **every concept it draws on or extends**. A paper page is a *view over concepts*; do **not** duplicate concept content into it. If a paper introduces a new idea worth explaining, that explanation goes in a `concepts/` page and the paper page links to it.
3. **Reference & navigation:** `style-guide.md` (writing + math style, binding), `index.md` (catalog by topic), `navigation.json` (site sidebar structure and reader order), `log.md` (append-only activity log).

## Frontmatter (required on every page except this file and `raw/`)

```yaml
---
title: Human Readable Title
type: concept | paper | source | reference | index
created: YYYY-MM-DD
updated: YYYY-MM-DD
tags: []            # only tags from the taxonomy below
status: stub | draft | mature
sources: []         # registry ids and quoted wikilinks, e.g. ["[[resnet-2015]]", "src:3fa9c2e1b0"]
---
```

Paper pages (`type: paper`) additionally include:

```yaml
authors: [Last F., ...]
year: 2015
venue: CVPR
url: https://arxiv.org/abs/...
raw: "src:<id>"     # the registered immutable source, if captured
```

Immediately below the page's H1 title, include a visible canonical source link. Use `**Paper:** [arXiv](https://arxiv.org/abs/...)` when an arXiv abstract page exists. Otherwise use `**Paper:** [PDF](https://...)` with the canonical external PDF. The `url` frontmatter field alone is not sufficient because readers do not see it in the page body.

## Sources registry

Pages never name a raw file. Every raw source a page draws on is registered once and cited by id:

- **`sources.json`** (public, in this repo) maps each id to what the source is: `kind` (paper, book, article, video, lecture, notes), `title`, and a public `url` where one exists. A **private** source (lecture slides, scripts, exercises, solutions) gets only a general **course-level** label, such as `ETH Zurich, Large Language Models`, and never a url. A **hidden** source (the user's own earlier notes carried over from the old garden) is private and is not shown on the site at all.
- **`raw/manifest.json`** (private, in the raw repo) maps each id to its file under `raw/`.
- The id is the first 10 hex characters of the source's SHA-256 (for a directory, such as a LaTeX tree, a hash over its sorted file list and file hashes). `wiki lint` re-hashes every source when `raw/` is present, so an edited source is caught: raw sources are immutable.
- Register with `wiki source add <path> --kind <kind> --title "<title>" [--url <url> | --private | --hidden]`. It prints the id, which pages cite as `"src:<id>"` in `sources` (and `raw`). Adding the same file again just prints its existing id.
- The site shows each note's sources in a collapsed "sources" dropdown: public ones linked, private ones as their course label and hash, hidden ones left out, and several files of one work merged into one line.

## Conventions

- **Writing:** follow `[[style-guide]]` for prose (no em dashes, sentence-case headings, define symbols on first use, active voice, one concept per page).
- **Filenames:** lowercase, hyphenated, no spaces (`residual-connections.md`).
- **Titles:** keep them short, a single noun phrase. The `title` is shown in navigation, the file tree, and the knowledge graph, so prefer `Attention` over `Attention (scaled dot-product)`; put qualifiers and scope in the body or first sentence, not the title. Aim for roughly three words or fewer.
- **Navigation:** `navigation.json` drives the site sidebar and the notes-page tree. It lists page slugs in reader order, from prerequisites to more advanced topics. New pages should be added there when they are ready for readers; if a page is missing from the config, the site shows it under `unlisted/` as a safety net.
- **Links:** prefer **genuinely related `[[wikilinks]]` over any target count**. An edge should be one a reader would actually traverse: a prerequisite, a component, a specialization, or a direct application. Wikilink by filename without extension: `[[residual-connections]]`. One honest link, or even none yet on a true leaf page, is better than a padded one: never pad with a `[[style-guide]]` link or an unrelated page, add a link only to raise a count, or write meta-prose like "symbols follow the style guide" (the style guide is an authoring reference, not reader content, see `[[style-guide]]`). Mere co-occurrence (two pages both touch softmax, both are ML) is not an edge. The one hard floor is reachability: every page needs at least one *inbound* link or the linter warns it is an orphan; a page will gain links as neighbouring topics are added. Links are undirected in the graph, so they need appear on only one of the two pages (see the sync rule in `[[style-guide]]`).
- **Images:** store in `assets/`, one subfolder per **concept page** (`assets/attention/`, `assets/kv-cache/`), except figures pulled from a fetched paper, which live under the **paper slug** (`assets/attention-2017/`). Asset filenames follow the same lowercase-hyphenated style as pages (`qkv-projections.png`, never `attentionMechanism.png`); rename on import if the source uses another style. Embed with **standard relative markdown** using the correct depth from the page: `![alt text](../../../assets/figure.svg)` from a `concepts/<domain>/<track>/` page, `![alt text](../../../../assets/figure.svg)` from the deeper `concepts/<domain>/<area>/<track>/` (e.g. the `large-language-models/` tracks) or `<domain>/<track>/<subtrack>/`, and `![alt text](../assets/figure.svg)` from `papers/` (all render in Obsidian *and* the SvelteKit site). Do **not** use Obsidian-only `![[...]]` embeds for images. **Figure width is settable** with an Obsidian-style hint on the alt text, `![alt|560](../../../assets/figure.svg)`, which sets the rendered width in pixels (the trailing `|<number>`); omit it to use the default width. Use it for wide diagrams that would otherwise be squeezed; the number is capped by the column, and height follows the image's aspect ratio.
- **Math:** author in `$...$` (inline) and `$$...$$` (block), restricted to the **KaTeX-supported** macro set (https://katex.org/docs/supported) so Obsidian's live render and the site's `rehype-katex` prebuild agree. **Follow `[[style-guide]]` for all symbol conventions** (vectors bold-lowercase, matrices bold-uppercase, and so on); it is binding, not optional.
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
- **Page size:** keep pages focused; split a topic when it grows past a couple screens. **Deliberate exception:** when the parts of one source chapter only make sense together, a single long page beats several that re-derive each other. `language-modeling` is the standing example, having absorbed `representation-based-models`, `tightness`, and `training-objectives` on 2026-07-20 because each was restating the others' definitions (the definition of tight, the cross-entropy objective, the represent-compare-project chain). The test is not length but whether a split forces the pages to duplicate notation or derivations in order to stand alone; if it does, absorb instead of splitting.
- **Where decisions live:** this contract and `[[style-guide]]` are the single source of truth for conventions and design decisions. They are version-controlled and shared, so durable rules (folder layout, writing style, taxonomy, workflow) belong here, not stashed only in the agent's local memory. When a decision is made, record it in the relevant version-controlled doc; use local memory only for things that genuinely cannot live in the repo.

## Tag taxonomy

Use only these tags (extend this list deliberately, not ad hoc):

`architecture`, `cnn`, `transformer`, `optimization`, `training`, `math`, `linear-algebra`, `probability`, `generative`, `diffusion`, `attention`, `embeddings`, `theory`, `paper`, `reference`, `security`.

**Extending the taxonomy is a two-place change.** The allowed set is also enforced mechanically by the `TAXONOMY` constant in `src/lint.rs`, which mirrors this list. To add a tag, edit **both** this list and that constant in the same change, then record the addition with a one-line reason in `log.md`. An out-of-taxonomy tag is a lint *warning*, not an error, so this list is the source of truth; prefer an existing tag before adding a new one, and keep the list tight. (History: `embeddings` was added on 2026-06-24 when the wiki began an embeddings/representations track.)

## Operations

**Ingest** a source:
1. Add the source to the right `raw/` subdir (if captured) and register it with `wiki source add` (see Sources registry); never edit it afterward. Decide public or private by whether the source itself is published: papers, books, blog posts and videos are public, course material is private.
2. Read `index.md` (and grep the vault) to find existing pages before creating new ones, to avoid duplicates.
3. Put substance into `concepts/` (create/update). Create a concept page when an idea appears in 2+ sources or is central to one. Use the symbols defined in `[[style-guide]]`.
4. Write/refresh the **thin** `papers/` page; link it to every concept it touches.
5. Update `index.md`; append an entry to `log.md`.

**Ingesting an arXiv paper:**
- Run `wiki fetch <id-or-url>` first. It saves the PDF and the full LaTeX source tree to `raw/papers/`, and pre-copies embeddable figures to `assets/<slug>/`. Then register what the pages will cite, e.g. `wiki source add raw/papers/<slug>.pdf --kind paper --title "<title>" --url https://arxiv.org/abs/<id>`.
- Read the **whole** source tree, not one file. Papers are usually split across many `.tex` via `\input`/`\include` (for example the attention paper splits into `ms.tex` plus `model_architecture.tex`, `background.tex`, and so on). Read the `.bbl` for references. Use the PDF for final layout and to see figures in context.

**Figures (important):** notes should be richly illustrated. A concept page that explains something visual (an architecture, a transformation, a results plot) **should include a figure or diagram**.
- Embeddable figures (png/jpg/svg) are already in `assets/<slug>/`; embed the relevant ones with `![alt](../assets/<slug>/<path>)`.
- Convertible figures (pdf/eps) must be converted into `assets/<slug>/` before embedding. On macOS: `sips -s format png in.pdf --out out.png`. If installed: `pdftocairo -png in.pdf out` or `pdftocairo -svg in.pdf out.svg`.
- When a custom **diagram** (a schematic, architecture, data-flow, state machine, tree, graph, Venn or geometric sketch) explains the idea better than the paper's raw figure, author a clean SVG yourself.
- **Never hand-author a plot of data or a function as SVG** (line/scatter/bar chart, histogram, a density, a sampled point cloud, a curve such as $f(x)=x^{3/4}$). A hand-drawn plot is imprecise and easily hallucinated, misrepresenting the very data it claims to show. A plot must come from **real computation**, in this priority order: (1) if a source or the user supplies the plot image, use that image as-is and do **not** redraw it; (2) if there is a genuine underlying example/task/exploration worth keeping, put the code in a `notebooks/` cell and embed it (see Notebook embeds); (3) otherwise run a one-time Python/matplotlib script to render a precise PNG into `assets/<slug>/`. SVG is for schematic diagrams only. See `[[style-guide]]`.
- Embed only figures you actually reference and explain; do not dump every figure. Run `wiki lint` afterward to catch any unresolved image paths.

**Query:** consult `index.md` and read the relevant pages, then answer with citations to page names. File a substantial answer as a new concept page if it has lasting value. (Full-text `wiki search` is planned but not built yet.)

**Lint, two passes:**
1. **Mechanical:** `wiki lint --format json` flags broken `[[wikilinks]]`, orphan pages, frontmatter/schema errors, unresolved image refs, broken `notebook` embeds (missing notebook, unknown cell tag, empty `cells:`), tags outside the taxonomy, `sources` that cite a raw path or an id missing from `sources.json`, and (when `raw/` is present) registered files that are missing or no longer match their hash. Fix what it reports.
2. **Semantic (only you can do this):** read related pages and judge contradictions, stale claims, missing cross-links, knowledge gaps, and style drift vs `[[style-guide]]`. Flag contradictions explicitly and confirm with the user before large rewrites.

## Tooling contract (`wiki` CLI, called via Bash)

- `wiki fetch <arxiv-id-or-url> [--slug NAME] [--no-figures]`: download the PDF and LaTeX e-print into `raw/papers/<slug>.pdf` and `raw/papers/<slug>-src/`, and copy embeddable figures into `assets/<slug>/`. Run this first when ingesting an arXiv paper.
- `wiki source add <path> --kind <kind> --title "<title>" [--url <url> | --private | --hidden]`: register a file or directory under `raw/` in `sources.json` and `raw/manifest.json`, and print the `src:<id>` to cite.
- `wiki lint [--format json]`: run after a batch of edits; it exits non-zero on errors. Invoke it from the repo root. Default vault is `./vault` (or `$WIKI_PATH`); pass `--vault <path>` to override.
- Planned (not built yet): `wiki search`, `wiki export`.

## `log.md` entry format

Append, never rewrite. One block per operation:

```
## [YYYY-MM-DD] <ingest|query|lint> | <short subject>
- what changed (pages created/updated), one line each
```

The log is public, so it follows the same rule as the pages: a source is named only by its id. Write "captured `src:<id>`", never a `raw/` path or a raw filename (`wiki lint` flags any `raw/<folder>/<name>` in the log or in a note body). Private course material is described at course level only, for example "Tokenization (ETH Zurich, Large Language Models)": no lecturer names, deck titles, lecture numbers or slide numbers. The authors of a public paper may of course be named.
