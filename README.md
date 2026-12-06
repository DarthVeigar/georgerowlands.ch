# llm-wiki

My digital garden: hundreds of interlinked notes on machine learning, algorithms and computer science, and the maths that holds it all together, tended by me and an AI gardener. Explore it at **[georgerowlands.ch](https://georgerowlands.ch/notes)**.

Unlike a blog, nothing here is ever finished. Notes are rewritten, split and linked as I learn, and every link becomes an edge in a knowledge graph you can wander. The gardening follows Andrej Karpathy's [LLM wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) pattern: I drop in raw sources (papers, books, lectures, notebooks), and Claude Code reads them, drafts notes, links them into the garden and keeps everything consistent with a written contract. A lot is still written by hand, and everything the AI drafts gets read and corrected. The maths is real LaTeX, the figures come straight from the papers, and the code cells are real notebooks, some of which run live in your browser.

This is the fourth version of the garden, after MkDocs in 2021, Docusaurus in 2022 and Nextra in 2023. The story is on the [notes page](https://georgerowlands.ch/notes).

## Layout

```
vault/        # the knowledge base (open this folder as an Obsidian vault)
  CLAUDE.md   # the contract: schema, conventions, agent workflow
  index.md    # catalog of pages by topic
  log.md      # append-only activity log
  raw/        # immutable sources (papers, books, lectures, notebooks), never edited
  assets/     # figures embedded in notes
  concepts/   # CANONICAL content: prose, math, figures
  papers/     # THIN paper pages: summary + metadata + links into concepts/
src/          # the `wiki` Rust CLI (lint, fetch, optional search), library-core + thin binary
tests/        # integration tests over a fixture vault
notebooks/    # uv workspace of runnable notebooks, their cells embed into concept pages
site/         # SvelteKit site that renders the vault (see site/README.md)
compose.yaml  # Caddy in Docker, serving the built site
Caddyfile
```

## The `wiki` CLI

Install it with `cargo install --path .`, then run it from the repo root:

```bash
wiki lint
wiki fetch <arxiv-id-or-url>
```

- `lint` runs the mechanical checks: broken links, orphans, frontmatter, assets and notebook embeds. Semantic linting (contradictions, stale claims, gaps) stays with the agent, see `vault/CLAUDE.md`.
- `fetch` downloads an arXiv paper (PDF, LaTeX source and figures) into `vault/raw/papers/`.
- `--format json` gives agent-readable output. The vault defaults to `./vault`, override it with `--vault PATH` or `WIKI_PATH`.

### Search (optional)

Hybrid search over the vault: BM25 and vector similarity fused, stored in LanceDB, with a local Qwen3-Embedding model run on [burn](https://burn.dev). The model runs on the GPU when there is one (CUDA or Metal) and falls back to the CPU otherwise. It sits behind the `search` feature because the first build downloads a ~2.4GB ONNX model and converts it to Rust (see `build.rs`). Without the feature none of it is compiled.

```bash
cargo install --path . --features search
wiki serve
wiki index
wiki search "<query>"
wiki stop
```

- `serve` starts the daemon, which loads the model once (~30s) and listens on a socket in `vault/.wiki-index/`.
- `index` (re)indexes changed pages, `--rebuild` re-embeds everything.
- `search` takes `--mode hybrid|lexical|semantic|regex`, `--limit N` and `--filter "kind = 'paper'"`.
- `stop` shuts the daemon down.

The index is rebuildable and gitignored.

## The site

```bash
cd site
bun install
bun run dev
bun run build
```

In production, Caddy serves `site/build/` with automatic HTTPS:

```bash
docker compose up -d
```
