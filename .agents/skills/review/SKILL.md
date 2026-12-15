---
name: review
description: "Linting the vault: the mechanical wiki lint pass and the semantic review for contradictions, stale claims, missing cross-links, gaps and style drift. Use after a batch of edits, before committing, or when asked to review or lint the vault."
---

# Reviewing the vault

**Lint, two passes:**
1. **Mechanical:** `wiki lint --format json` flags broken `[[wikilinks]]`, orphan pages, frontmatter/schema errors, unresolved image refs, broken `notebook` embeds (missing notebook, unknown cell tag, empty `cells:`), tags outside the taxonomy, `sources` that cite a raw path or an id missing from `sources.json`, and (when `raw/` is present) registered files that are missing or no longer match their hash. Fix what it reports.
2. **Semantic (only you can do this):** read related pages and judge contradictions, stale claims, missing cross-links, knowledge gaps, and style drift vs the `writing` skill. Flag contradictions explicitly and confirm with the user before large rewrites.

## When to run it

Run the mechanical pass after every batch of edits, and always before committing. Run the semantic pass after an ingest, after a larger revision, or when asked to review a part of the vault. Clone the private `digital-garden-sources` repository into `vault/raw/` first if you can: only then does the mechanical pass also check that every registered source still matches its hash.

## Reading the mechanical results

`wiki lint` exits non-zero when it finds an error. Fix every error. Weigh the warnings: they flag something that is often, but not always, wrong.

| Rule | Severity | What to do |
| --- | --- | --- |
| `frontmatter` | error | Add or repair the YAML frontmatter (see the `writing` skill). |
| `broken-link` | error | Point the wikilink at an existing page, or drop it. |
| `missing-asset` | error | Fix the image path, usually the number of `../` for the page's depth. |
| `notebook`, `notebook-cell`, `notebooks` | error | Fix the notebook path, tag or index, or execute the notebook (see the `notebooks` skill). |
| `broken-source` | error | Register the source, or fix the id or wikilink in `sources`. |
| `source-path` | error | A page cites a raw path. Register the file with `wiki source add` and cite its `src:<id>`. |
| `raw-name` | error | A note body or the log names a raw file. Rewrite it to the id, or to the course for private material. |
| `source-changed`, `missing-source` | error | A file in `raw/` was edited, moved or deleted. Restore it from the raw repository's history. Raw sources are never edited. |
| `private-source`, `registry`, `manifest` | error (one `manifest` case is a warning) | Repair `sources.json` or `raw/manifest.json`. A private source must not have a url. |
| `hidden-link` | warning | A published page links to a hidden one, so the link shows as unresolved on the site. Drop the link, or publish the target. |
| `orphan` | warning | Add one honest inbound link where a reader would want it. Never add a padded one. |
| `unknown-tag` | warning | Use a tag from the taxonomy, or extend the taxonomy deliberately (see the `writing` skill). |
| `unused-source` | warning | A registered source is cited nowhere. Cite it where it was used, or leave it if it was registered for the record. |

## The semantic pass

Read the pages around the change, not just the changed page: its prerequisites, the pages it links to, and the pages that link to it. Look for statements that contradict each other, claims a newer source has superseded, places that should link but do not, gaps a reader would stumble over, and drift from the `writing` skill. Fix small things directly. Report contradictions and larger problems to the user before rewriting, and record what you changed in `log.md`.
