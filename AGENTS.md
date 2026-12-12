# georgerowlands.ch: agent contract

This is the contract for maintaining this digital garden, for any agent (Claude Code, pi, Hermes, Codex, …). Read it at the start of every session, then read `vault/index.md`, then skim the last ~20 entries of `vault/log.md` before doing anything.

This is a personal ML-research knowledge base built on Karpathy's "LLM-wiki" pattern. **You (the agent) orchestrate everything**; the `wiki` CLI is a deterministic helper you call via Bash.

Inside the vault section below, paths are relative to `vault/` (`raw/`, `concepts/`, `index.md`); paths to the rest of the repository start with its folder (`notebooks/`, `site/`, `src/`).

## Hard rules

These hold in every task, whether or not a skill is loaded:

- **Never edit `raw/`.** Sources are immutable. Corrections go into the pages.
- **Never name a raw file in anything public.** Pages, the log and commit messages cite a source only as `src:<id>`. Private course material is described at course level only (see Sources registry). `wiki lint` enforces the mechanical part of this.
- **Run `wiki lint` after a batch of edits** and fix every error before you finish.
- **Append to `log.md`** for every operation that changes the vault (see `log.md` entry format).
- **Ask before large rewrites** of existing pages, and before deleting anything.

## A typical session

1. Read this file, `vault/index.md` and the end of `vault/log.md`.
2. Pick the skill for the task (table below) and follow it.
3. Lint, then append the log entry.
4. Commit: vault changes in this repository, new sources in `vault/raw/` (the private `digital-garden-sources` repository).

## Repository

- `vault/`: the knowledge base (an Obsidian vault): `concepts/`, `papers/`, `assets/`, `index.md`, `navigation.json`, `log.md`, `sources.json`, and `raw/` (a separate private repository, see Layers).
- `src/`, `tests/`: the `wiki` CLI (Rust), see Tooling contract below.
- `notebooks/`: a uv workspace of notebooks whose executed cells embed into concept pages.
- `manim/`: the manim project that draws the vault's figures and renders them as transparent WebP into `vault/assets/` (its own uv project, see the `manim` skill).
- `site/`: the SvelteKit site that renders the vault (see `site/README.md`).
- `.agents/skills/`: the skills below. `.claude/skills` is a link to the same folder, so Claude Code finds them too.

## Skills

The detailed rules live in skills, one folder per kind of task, so an agent only loads what the task needs. An agent that loads skills automatically will pick them up from their descriptions. One that does not should read the matching `SKILL.md` before starting:

| Skill | Use it when |
| --- | --- |
| `.agents/skills/writing/` | writing or editing any vault page: frontmatter, page conventions, tag taxonomy, prose style, callouts, code blocks, links. Its `notation.md` holds the binding math notation. |
| `.agents/skills/ingest/` | adding a source (a paper, book, lecture, article, video, or one of my earlier garden notes) and turning it into pages. |
| `.agents/skills/figures/` | adding or changing a figure, diagram, plot, or image. |
| `.agents/skills/manim/` | drawing or changing a figure in manim (the default for anything we draw ourselves), or touching `manim/`. Its `manimce/` folder is a Manim Community API reference. |
| `.agents/skills/notebooks/` | embedding notebook cells, or authoring or running a notebook in `notebooks/`. |
| `.agents/skills/review/` | linting: the mechanical `wiki lint` pass and the semantic review pass. |

## Lineage & references

- **Origin:** Andrej Karpathy's LLM-wiki idea, at https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f (immutable raw sources, then synthesized interlinked markdown, governed by a schema/workflow contract maintained by an agent; ingest / query / lint operations; "compounding artifacts").
- **Prior art:** the Nous Research `research-llm-wiki` skill (https://hermes-agent.nousresearch.com/docs/user-guide/skills/bundled/research/research-llm-wiki). A more general implementation using `entities/ + concepts/ + comparisons/ + queries/`, SHA256 source-hashing for drift, and `confidence`/`contested`/provenance frontmatter.
- **How this wiki differs (a deliberate specialization for one person's ML research):**
  - Collapsed to **`concepts/` (canonical) + `papers/` (thin views)** instead of the four-folder taxonomy.
  - Dropped (for now) SHA256 hashing, `confidence`/`contested` frontmatter, and per-paragraph provenance markers; revisit if the wiki grows.
  - **Added** for this domain: KaTeX-disciplined math, a binding **`writing` skill** (writing rules plus math notation), a standard image convention, figures drawn in manim with one shared house style, and a notebook-embed system that pulls executed cells from a repo-level `notebooks/` uv workspace.

## Layers

1. **`raw/`:** immutable sources. Never edit files here. Subdirs: `papers/`, `books/`, `lectures/`, `assets/`. Corrections to a source go in the synthesized pages, never in `raw/`. (Runnable notebooks are *not* sources; they live in the repo-level `notebooks/` uv workspace, see the `notebooks` skill.) `raw/` is **private**: it is its own private git repo (`digital-garden-sources`), cloned into `vault/raw/` and ignored by this one, because it holds lecture slides, exercises and solutions that must not be published. Commit new sources there, not here. On Windows, clone it with `git clone -c core.autocrlf=false`: converting line endings on checkout changes the hash of every text source, and `wiki lint` then reports them all as edited.
2. **Synthesized pages**, what you create and maintain:
   - **`concepts/` (CANONICAL).** All real substance lives here: explanations, math, figures. One file per topic (e.g. `residual-connections.md`, `linear-algebra.md`). Concepts are grouped first by domain (`concepts/mathematics/`, `concepts/machine-learning/`, `concepts/computer-science/`) and then, once a domain grows, by reader-facing track folders such as `optimization/`, `transformers/`, `embeddings/`, or `theory-of-computation/`. Cross-area concepts such as `transfer-learning.md` and `representation-learning.md` stay at the `machine-learning/` root. A large sub-area may add **one further grouping level**: `machine-learning/` contains a general track (`optimization/`) plus the `large-language-models/` **area**, whose own tracks (`language-modeling/`, `transformers/`, `decoding/`, `tuning-and-prompting/`, …) sit one level deeper; and `mathematics/probability-statistics/` groups its tracks (`probability-foundations/`, `distributions/`, `moments-dependence/`, `information-theory/`, `asymptotics-inference/`). Use only as much nesting as improves navigation, and keep sibling areas ready for what is coming (the LLM tracks are one corner of ML; `bayesian-learning/` and `reinforcement-learning/` are sibling areas, and a future `computer-vision/` area would sit alongside them). Wikilinks resolve by slug (filename only), so folder placement never affects `[[links]]`; keep filenames **globally unique** to avoid slug collisions. Image embeds are relative to the page: a page at `concepts/<domain>/` reaches assets with `![](../../assets/...)`, a page at `concepts/<domain>/<track>/` uses `![](../../../assets/...)`, and one at the deeper `concepts/<domain>/<area>/<track>/` (or `<domain>/<track>/<subtrack>/`) needs `![](../../../../assets/...)`. When you move a page to a different depth, re-count the `../` on every image or the linter flags it.
   - **`papers/` (THIN).** One page per paper: a short abstract-style summary, its key contribution, your personal takeaways, and `[[wikilinks]]` to **every concept it draws on or extends**. A paper page is a *view over concepts*; do **not** duplicate concept content into it. If a paper introduces a new idea worth explaining, that explanation goes in a `concepts/` page and the paper page links to it.
3. **Reference & navigation:** the `writing` skill (writing + math style, binding), `index.md` (catalog by topic), `navigation.json` (site sidebar structure and reader order), `log.md` (append-only activity log).

## Sources registry

Pages never name a raw file. Every raw source a page draws on is registered once and cited by id:

- **`sources.json`** (public, in this repo) maps each id to what the source is: `kind` (paper, book, article, video, lecture, notes), `title`, and a public `url` where one exists. A **private** source (lecture slides, scripts, exercises, solutions) gets only a general **course-level** label, such as `ETH Zurich, Large Language Models`, and never a url. A **hidden** source (the user's own earlier notes carried over from the old garden) is private and is not shown on the site at all.
- **`raw/manifest.json`** (private, in the raw repo) maps each id to its file under `raw/`.
- The id is the first 10 hex characters of the source's SHA-256 (for a directory, such as a LaTeX tree, a hash over its sorted file list and file hashes). `wiki lint` re-hashes every source when `raw/` is present, so an edited source is caught: raw sources are immutable.
- Register with `wiki source add <path> --kind <kind> --title "<title>" [--url <url> | --private | --hidden]`. It prints the id, which pages cite as `"src:<id>"` in `sources` (and `raw`). Adding the same file again just prints its existing id.
- The site shows each note's sources in a collapsed "sources" dropdown: public ones linked, private ones as their course label and hash, hidden ones left out, and several files of one work merged into one line.

## Query

**Query:** consult `index.md` and read the relevant pages, then answer with citations to page names. File a substantial answer as a new concept page if it has lasting value. (`wiki search`, a hybrid keyword and meaning search, exists only in builds with the optional `search` feature, see the README. The build on this server has no `search` feature, so use `index.md` and grep here.)

## Tooling contract (`wiki` CLI, called via Bash)

- `wiki fetch <arxiv-id-or-url> [--slug NAME] [--no-figures]`: download the PDF and LaTeX e-print into `raw/papers/<slug>.pdf` and `raw/papers/<slug>-src/`, and copy embeddable figures into `assets/<slug>/`. Run this first when ingesting an arXiv paper.
- `wiki source add <path> --kind <kind> --title "<title>" [--url <url> | --private | --hidden]`: register a file or directory under `raw/` in `sources.json` and `raw/manifest.json`, and print the `src:<id>` to cite.
- `wiki lint [--format json]`: run after a batch of edits; it exits non-zero on errors. Invoke it from the repo root. Default vault is `./vault` (or `$WIKI_PATH`); pass `--vault <path>` to override.
- `wiki serve`, `wiki index`, `wiki search`, `wiki stop`: the optional hybrid search, only in builds with the `search` feature (see the README). This server's build does not have it.
- Planned (not built yet): `wiki export`.

## `log.md` entry format

Append, never rewrite. One block per operation:

```
## [YYYY-MM-DD] <ingest|query|lint> | <short subject>
- what changed (pages created/updated), one line each
```

The log is public, so it follows the same rule as the pages: a source is named only by its id. Write "captured `src:<id>`", never a `raw/` path or a raw filename (`wiki lint` flags any `raw/<folder>/<name>` in the log or in a note body). Private course material is described at course level only, for example "Tokenization (ETH Zurich, Large Language Models)": no lecturer names, deck titles, lecture numbers or slide numbers. The authors of a public paper may of course be named.

## Where decisions live

- **Where decisions live:** this contract and the skills in `.agents/skills/` are the single source of truth for conventions and design decisions. They are version-controlled and shared, so durable rules (folder layout, writing style, taxonomy, workflow) belong here, not stashed only in the agent's local memory. When a decision is made, record it in the relevant version-controlled doc; use local memory only for things that genuinely cannot live in the repo.
