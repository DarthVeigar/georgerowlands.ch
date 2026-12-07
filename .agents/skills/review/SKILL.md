---
name: review
description: "Linting the vault: the mechanical wiki lint pass and the semantic review for contradictions, stale claims, missing cross-links, gaps and style drift. Use after a batch of edits, before committing, or when asked to review or lint the vault."
---

# Reviewing the vault

**Lint, two passes:**
1. **Mechanical:** `wiki lint --format json` flags broken `[[wikilinks]]`, orphan pages, frontmatter/schema errors, unresolved image refs, broken `notebook` embeds (missing notebook, unknown cell tag, empty `cells:`), tags outside the taxonomy, `sources` that cite a raw path or an id missing from `sources.json`, and (when `raw/` is present) registered files that are missing or no longer match their hash. Fix what it reports.
2. **Semantic (only you can do this):** read related pages and judge contradictions, stale claims, missing cross-links, knowledge gaps, and style drift vs the `writing` skill. Flag contradictions explicitly and confirm with the user before large rewrites.
