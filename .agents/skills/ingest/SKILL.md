---
name: ingest
description: "Workflow for adding a source to the vault and turning it into pages: registering it in the source registry (public or private), fetching arXiv papers, writing concept and thin paper pages, ingesting my earlier garden notes, and updating index.md and log.md. Use whenever a paper, book, lecture, article, video or old garden note is to be ingested."
---

# Ingesting a source

Follow the `writing` skill for every page you write, the `figures` skill for its figures, and the log rules in `AGENTS.md`.

## Steps at a glance

1. **Capture and register the source.** For an arXiv paper, `wiki fetch` does the capture (see Ingesting an arXiv paper). Anything else goes into the matching `raw/` subfolder by hand. Then `wiki source add` gives it an id. A published source (paper, book, article, video) gets its title and a link. Course material gets `--private` and a course-level title, such as `ETH Zurich, Large Language Models`. My own earlier notes get `--hidden`.
2. **Read before writing.** Read the whole source, then `index.md` and the existing pages it touches.
3. **Write the pages,** following Ingest a source below and the `writing` skill. My earlier garden notes follow their own rules, under Ingesting personal garden notes.
4. **Add figures and notebook cells** where they help, with the `figures` and `notebooks` skills.
5. **Finish:** update `navigation.json` and `index.md`, append the log entry, run the `review` skill's mechanical pass, and commit the source in `raw/` and the pages here.

## Ingest a source

1. Add the source to the right `raw/` subdir (if captured) and register it with `wiki source add` (see Sources registry in `AGENTS.md`); never edit it afterward. Decide public or private by whether the source itself is published: papers, books, blog posts and videos are public, course material is private.
2. Read `index.md` (and grep the vault) to find existing pages before creating new ones, to avoid duplicates.
3. Put substance into `concepts/` (create/update). Create a concept page when an idea appears in 2+ sources or is central to one. Use the symbols defined in the `writing` skill (`notation.md`).
4. Write/refresh the **thin** `papers/` page; link it to every concept it touches.
5. Update `index.md`; append an entry to `log.md`.

## Ingesting an arXiv paper

- Run `wiki fetch <id-or-url>` first. It saves the PDF and the full LaTeX source tree to `raw/papers/`, and pre-copies embeddable figures to `assets/<slug>/`. Then register what the pages will cite, e.g. `wiki source add raw/papers/<slug>.pdf --kind paper --title "<title>" --url https://arxiv.org/abs/<id>`.
- Read the **whole** source tree, not one file. Papers are usually split across many `.tex` via `\input`/`\include` (for example the attention paper splits into `ms.tex` plus `model_architecture.tex`, `background.tex`, and so on). Read the `.bbl` for references. Use the PDF for final layout and to see figures in context.

## Ingesting personal garden notes

Treat the user's garden notes as authored material, not as rough input to summarize. Preserve the intended lesson, including its argument, teaching sequence, intuition, examples, derivations, and level of detail. A split across canonical pages must account for every substantive source section. Do not remove a local explanation merely because another page derives the same result when that explanation is part of the source's reasoning at that point.

Editorial changes are welcome when they improve the writing without changing its message. Fix grammar, divide long sentences and paragraphs, remove accidental repetition, and standardize notation or terminology. Distinctive formulations and worked explanations should remain recognizable. Technical corrections are also welcome, but preserve the intended lesson. If a correction materially changes that lesson, record it in `log.md` and explain the corrected boundary in the exposition instead of silently substituting a different argument.

When the author explicitly marks a set of notes as less certain and grants broader editorial freedom, use that freedom to reorganize the teaching sequence, add missing assumptions or explanations, fill genuine gaps, and replace incorrect claims. Preserve the questions, intuitions, examples, and pedagogical purpose that make the source valuable. Treat this permission as specific to that source set, not as a blanket license to rewrite other garden notes more aggressively.

Cross-linking is part of ingestion. Link the first meaningful mention of every existing prerequisite, statistical concept, mathematical operation, or related canonical page that helps the reader follow the explanation. Check across track boundaries, such as a machine-learning derivation using expectation and variance or a probability page using eigendecomposition. Put those links in the explanation itself, following the general link rules in the `writing` skill.

After ingesting or revising a garden note, compare the canonical pages against the complete source. Confirm that every omission is an empty placeholder, a superseded mistake, accidental repetition, or an explicitly documented scope decision. Store the unmodified source under `raw/` so the editorial choices remain auditable.

## Before you finish

- Every source the new pages draw on is registered, and the pages cite it as `src:<id>`.
- No page, log line or commit message names a raw file, a lecturer, a deck or a slide of a private course.
- Each idea lives in one concept page, and paper pages stay thin.
- `navigation.json`, `index.md` and `log.md` are updated.
- `wiki lint` passes.
- The new source is committed in `vault/raw/`, and the pages in this repository.
