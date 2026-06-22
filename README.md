# llm-wiki

A personal, compounding knowledge base for ML research, built on Karpathy's "LLM-wiki" pattern: immutable raw sources → synthesized, interlinked markdown → a schema/workflow contract an agent (Claude Code) follows to ingest, query, and lint.

## Layout

```
vault/        # the knowledge base (open this folder as an Obsidian vault)
  CLAUDE.md   # the contract: schema, conventions, agent workflow
  index.md    # catalog of pages by topic
  log.md      # append-only activity log
  raw/        # immutable sources (papers, books, lectures, notebooks) — never edited
  assets/     # figures embedded in notes
  concepts/   # CANONICAL content: prose, math, figures
  papers/     # THIN paper pages: summary + metadata + links into concepts/
src/          # the `wiki` Rust CLI (lint + search), library-core + thin binary
tests/        # integration tests over a fixture vault
```

## The model

- **Concepts are canonical.** Substance, math, and figures live in `vault/concepts/`.
- **Paper pages are thin.** A `vault/papers/` page summarizes a paper and **links into the concepts it draws on** — it's a view over concepts, not a content silo.
- **The agent orchestrates.** Claude Code reads `vault/CLAUDE.md` and maintains the vault. The CLI is a deterministic helper it calls.

## The `wiki` CLI

```bash
cargo run -- lint                 # mechanical checks (broken links, orphans, frontmatter, assets)
cargo run -- index                # build the search index
cargo run -- search "residual"    # BM25 full-text search
# add --format json for agent-consumable output; --vault PATH to override (default ./vault, env WIKI_PATH)
```

`wiki lint` does the *mechanical* pass; semantic linting (contradictions, stale claims, gaps) stays with the agent — see `vault/CLAUDE.md`.

## Roadmap

- v1: `lint` + `search` CLI (this).
- Later: `wiki ingest <pdf>` (PDFs/books → raw markdown), `wiki export` (graph + index JSON for the site), vector search, optional MCP server.
- Website (Track C): a SvelteKit site consuming the vault — prebuilt KaTeX math, Three.js/interactive islands, Jupyter-cell snippets.
