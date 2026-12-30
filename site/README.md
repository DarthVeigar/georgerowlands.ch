# llm-wiki site

Static SvelteKit site that renders the Obsidian vault in `../vault`. Fully prerendered
(`adapter-static`), so it deploys as plain files.

## Build & run

```sh
bun install
bun run dev      # dev server
bun run build    # static build -> build/
bun run check    # svelte-check
```

`dev` and `build` first run two sync scripts:

- `scripts/sync-assets.mjs` copies `../vault/assets` into `static/assets`.
- `scripts/sync-thebe.mjs` vendors the `thebe` + `thebe-lite` bundles into `static/thebe`
  (needed for interactive cells; thebe-lite cannot be loaded from a CDN).

Both `static/assets` and `static/thebe` are gitignored and regenerated on every build.

## How it works

- **Pages come from the vault.** `src/lib/vault.ts` globs `../vault/{concepts,papers}/**/*.md`
  with `import.meta.glob`, deriving slugs, titles, the `$ ls -R` file tree, and each page's
  heading list. `routes/[slug]` prerenders one page per note; `routes/` is the home page and
  `routes/{notes,lab,user}` are the index, lab, and about pages.
- **Markdown to HTML** is [mdsvex](https://mdsvex.pngwn.io/), configured in `svelte.config.js`.
  Math is KaTeX, prebuilt (`remark-math` + `rehype-katex-svelte`) so Obsidian's live preview
  and the site agree.

### Markdown pipeline (the custom bits)

Each is a small, self-documented plugin in `src/lib/markdown/` (read its header comment for
detail); they run in the order configured in `svelte.config.js`:

| Plugin | Role |
| --- | --- |
| `wikilinks.js` | `[[slug]]` to links; targets with no page render as dangling |
| `vault-assets.js` | rewrites note-relative image paths to `/assets/<source>/…` |
| `callout-syntax.js` + `callouts.js` | `:::type …` / `> [!type]` callout boxes |
| `callout-labels.js` | the "Definition:", "Theorem:", "Proof:" or "Example:" in front of a callout title |
| `codeplate.js` | wraps fenced code in a terminal-style plate (`$ vi <file>`) with a copy button (`src/lib/code-copy.ts` copies) |
| `figures.js` | wraps standalone images in a captioned figure plate |
| `headings.js` | heading ids (for the TOC) and drops the duplicate H1 |
| `separators.js` | `---` to a decorative separator |
| `tables.js` | wraps each table in a scroll container, so a wide one scrolls like code and display math |
| `notebook-embed.js` | the `notebook` embed directive (below) |

### Notebook embeds

A fenced `notebook` directive pulls executed cells from `../notebooks` into a page (authoring
and the `notebooks/` workspace are documented in the `notebooks` skill in `.agents/skills/`). Cells are listed by tag
(preferred), a 1-based index, an index range `N-M`, or a tag range `first..last`.
`notebook-embed.js` reads the committed, executed `.ipynb` at build time and emits a code plate
plus a styled output block (stdout, matplotlib PNGs, pandas tables), so the static site builds
with no Python. Each cell's header carries, beside the copy button, a GitHub link to the source
notebook, built from the repo URL in `src/lib/config.js`; a marimo notebook's cells also get
icons that open it in molab and its Jupyter version in Colab (the marimo icon is
`static/icons/marimo.svg`, made from marimo's logo).

Adding an `interactive` line makes the cell **live**: `notebook-interactive.ts` (a DOM enhancer
run from the `[slug]` page effect) shows a "make interactive" button that, on click, lazily
loads self-hosted thebe-lite, runs the cell in an in-browser JupyterLite/Pyodide kernel, and
renders a real `ipywidget` in-page (no iframe), themed by `app.css`. It is opt-in (nothing
loads until clicked) and forces a full document reload on cross-page navigation so the heavy
runtime never leaks into other pages.

### Client islands

Plain DOM enhancers (no component state), wired from layout/page effects:

- `constellation.ts` — the animated node-graph canvases in headers and separators.
- `graph.ts` + `components/KnowledgeGraph.svelte` — the wikilink knowledge graph.
- `figure-flip.ts` — per-figure light/dark matte toggle.
- `components/Toc.svelte` — scroll-spy table of contents.

## Styling

One global stylesheet, `src/app.css` (monochrome, monospace, brutalist; purple is the only
accent). It styles the HTML mdsvex emits; per-component chrome is scoped inside each `.svelte`
file.
