---
name: writing
description: "Rules for writing or editing any page in the vault (concepts/, papers/): frontmatter, filenames, titles, navigation, links, page size, the tag taxonomy, prose style, callouts and code blocks. Use whenever creating or changing a note. Math notation is in notation.md next to this file."
---

# Writing vault pages

Use this skill whenever you create or change a page in `concepts/` or `papers/`. It covers the page itself, top to bottom: the frontmatter, where the page lives and what it is called, how it links to other pages, the tags it may carry, how its prose is written, and how callouts and code blocks are formatted. For maths, read `notation.md` in this folder before writing any formula. For figures and notebook cells, use the `figures` and `notebooks` skills.

Binding conventions for everything written in this wiki: prose style first, then math notation. These rules are not optional; the agent and the `wiki lint` checks both assume them.

These conventions are an **authoring reference for the agent, not reader-facing content**. Apply them silently: never cite them in a note's prose (no "symbols follow the style guide") and never link to them from a note body to pad the link count.

## Frontmatter (required on every page except `AGENTS.md`, `log.md` and `raw/`)

```yaml
---
title: Human Readable Title
type: concept | paper | source | reference | index
created: YYYY-MM-DD
updated: YYYY-MM-DD
tags: []            # only tags from the taxonomy below
status: stub | draft | mature
sources: []         # registry ids and quoted wikilinks, e.g. ["[[resnet-2015]]", "src:3fa9c2e1b0"]
hidden: true        # optional: keep the page in the vault but off the site
---
```

A page with `hidden: true` stays in the vault, in `index.md` and in `navigation.json`, but is not published: it has no page on the site, no place in the sidebar, the graph or search, and none of its text reaches the site's bundle. Links to it from published pages render as unresolved, and `wiki lint` warns about them (`hidden-link`). Remove the line to publish the page again.

Paper pages (`type: paper`) additionally include:

```yaml
authors: [Last F., ...]
year: 2015
venue: CVPR
url: https://arxiv.org/abs/...
raw: "src:<id>"     # the registered immutable source, if captured
```

Immediately below the page's H1 title, include a visible canonical source link. Use `**Paper:** [arXiv](https://arxiv.org/abs/...)` when an arXiv abstract page exists. Otherwise use `**Paper:** [PDF](https://...)` with the canonical external PDF. The `url` frontmatter field alone is not sufficient because readers do not see it in the page body.

## Conventions

- **Writing:** follow the writing style below for prose (no em dashes, sentence-case headings, define symbols on first use, active voice, one concept per page).
- **Filenames:** lowercase, hyphenated, no spaces (`residual-connections.md`).
- **Titles:** keep them short, a single noun phrase. The `title` is shown in navigation, the file tree, and the knowledge graph, so prefer `Attention` over `Attention (scaled dot-product)`; put qualifiers and scope in the body or first sentence, not the title. Aim for roughly three words or fewer.
- **Navigation:** `navigation.json` drives the site sidebar and the notes-page tree. It lists page slugs in reader order, from prerequisites to more advanced topics. New pages should be added there when they are ready for readers; if a page is missing from the config, the site shows it under `unlisted/` as a safety net.
- **Links:** prefer **genuinely related `[[wikilinks]]` over any target count**. An edge should be one a reader would actually traverse: a prerequisite, a component, a specialization, or a direct application. Wikilink by filename without extension: `[[residual-connections]]`. One honest link, or even none yet on a true leaf page, is better than a padded one: never pad with an unrelated page, add a link only to raise a count, or write meta-prose like "symbols follow the style guide" (the style guide is an authoring reference, not reader content, see the top of this skill). Mere co-occurrence (two pages both touch softmax, both are ML) is not an edge. The one hard floor is reachability: every page needs at least one *inbound* link or the linter warns it is an orphan; a page will gain links as neighbouring topics are added. Links are undirected in the graph, so they need appear on only one of the two pages (see the sync rule under Writing style below).
- **Page size:** keep pages focused; split a topic when it grows past a couple screens. **Deliberate exception:** when the parts of one source chapter only make sense together, a single long page beats several that re-derive each other. `language-modeling` is the standing example, having absorbed `representation-based-models`, `tightness`, and `training-objectives` on 2026-07-20 because each was restating the others' definitions (the definition of tight, the cross-entropy objective, the represent-compare-project chain). The test is not length but whether a split forces the pages to duplicate notation or derivations in order to stand alone; if it does, absorb instead of splitting.

## Tag taxonomy

Use only these tags (extend this list deliberately, not ad hoc):

`architecture`, `cnn`, `transformer`, `optimization`, `training`, `math`, `linear-algebra`, `probability`, `generative`, `diffusion`, `attention`, `embeddings`, `theory`, `paper`, `reference`, `security`.

**Extending the taxonomy is a two-place change.** The allowed set is also enforced mechanically by the `TAXONOMY` constant in `src/lint.rs`, which mirrors this list. To add a tag, edit **both** this list and that constant in the same change, then record the addition with a one-line reason in `log.md`. An out-of-taxonomy tag is a lint *warning*, not an error, so this list is the source of truth; prefer an existing tag before adding a new one, and keep the list tight. (History: `embeddings` was added on 2026-06-24 when the wiki began an embeddings/representations track.)

## Writing style

- **No em dashes.** Do not use `—` (or ` -- `). Use a comma, a colon, parentheses, or split the sentence instead.
- **No semicolons in prose.** Split the sentence in two, or use a colon or parentheses. (Semicolons inside code snippets are fine.)
- **Bold a key term where it is defined.** When a page introduces a concept or names something for the first time (**self-attention**, **teacher forcing**, the **beam width**), set that first defining mention in bold so the page can be skimmed by its landmarks. Bold only the defining mention, not later occurrences, and never bold for mere emphasis.
- **Define symbols and acronyms on first use**, even when they follow the notation rules below.
- **Sentence-case headings** (`## Why it helps`, not `## Why It Helps`).
- **Active voice and short sentences.** Prefer "ResNet adds the input back" over "the input is added back by ResNet".
- **Lead with the idea, then the detail.** Each page should make sense read top to bottom by someone new to the topic.
- **No roadmap intros.** Open on the subject itself, not on the page's own structure. Avoid "This page builds X, then does Y, and closes with Z"; a reader wants the idea, not a table of contents in prose.
- **Break up dense prose.** Big blocks of text are hard to read, so give the eye landmarks: prefer short paragraphs, and turn any enumeration (tuple components, a list of properties, a sequence of steps) into bullets or an `aligned` block rather than a run-on sentence. List items take a trailing comma, not a semicolon (see the tuple lists on `finite-automata` and `context-free-languages`).
- **One concept per page.** Link out with `[[wikilinks]]` rather than restating another page's content (papers especially stay thin, see Layers in `AGENTS.md`).
- **Cite sources** in `sources` frontmatter, not with vague prose like "according to the paper". Use `[[wikilinks]]` in the explanation for canonical concept or paper pages. Raw sources are cited by registry id (`"src:<id>"`, see Sources registry in `AGENTS.md`), never by path. Never mention a raw file in a note body either, by path, filename or slide number. A private source is referred to in prose only by its course ("ETH Zurich's Large Language Models course"), never by lecture, lecturer, deck or slide.
- **Link the first mention, and keep the graph and the text in sync.** Link the first meaningful mention of any page-backed concept or paper, then use the name plainly afterward (do not relink every occurrence). The knowledge graph is built from `[[wikilinks]]` anywhere in the file, *including frontmatter*, so a page-backed `sources` entry creates a graph edge on its own and should also appear as a `[[wikilink]]` in the body. Raw sources are provenance records rather than pages, so their frontmatter ids are sufficient.
- **A link only needs to live on one of the two pages.** The graph is undirected: a single `[[wikilink]]` from A to B already connects them, and a reciprocal link back from B adds no new edge. So put the link on whichever page naturally refers to the other, normally the more specific or dependent one (`transformer` links `tokenization`, not the reverse), and pick the direction that reads well. **Never add a sentence to the second page just to mirror a link.** If a back-reference is not something a reader of that page would actually want, leave it out. An edge is justified by one honest mention, not by two forced ones.
- **Put links in the explanation, not in link-dump footers.** Do not add `Related concepts`, `Related pages`, or `See also` sections that merely list wikilinks. Place a useful link at its first meaningful mention in the exposition. If no natural mention exists, leave the link on the other page or omit the edge.
- **Illustrate visual ideas.** A concept that is fundamentally visual (an architecture, a transformation, a results plot) should include a figure or diagram. See the `figures` skill.
- **Build intuition and show the work.** The goal of a page is understanding, not just a correct statement of facts. Where it aids understanding, give a concrete worked example, and show how a result follows rather than asserting it: derive it step by step from the underlying math, or from another concept (link that concept with `[[wikilinks]]`). Prefer "here is why, and here is how it follows" over "here is the fact". Lead with the intuition, then make it precise.
- **Make qualitative consequences inspectable in the formula.** When a conclusion depends on which distribution weights an expectation, which argument appears in a denominator, where support is zero, or which term dominates, write out those terms. Include a small numerical distribution or direct substitution when it makes the direction visible. Do not stop at labels such as "asymmetric", "mode seeking", or "maximum entropy" when two or three lines of algebra can show why.
- **No terse negating fragments.** Do not set up a claim and then knock it down with a two- or three-word reversal: "It is not.", "They are not.", "It does not.", "They do not always arrive." It reads as a verbal tic, and the reader has to look back to work out what was being denied. State the true thing instead, in a sentence that stands on its own: "No generality is lost.", "The aggregate leaks anyway.", "Tightening it restores nothing.", "Enough survives it." The same goes for the escalating pair ("stranger and stranger orders", "larger and larger") when a plain statement carries the point. (Six instances were removed on 2026-08-11, across `language-modeling`, `privacy-in-models`, `preference-learning`, `probability-spaces` and `countability`.)
- **Plain words over literary ones.** The reader is here for the technical content, and an unusual word makes them stop and parse the prose instead. Avoid figurative vocabulary where a plain word exists: write "the next step" or "the next case", not "the next **rung**"; prefer "level", "stage", or "step" to "rung", "tier", or "echelon". The same goes for ornamental metaphor generally ("the attack **claws** its way up the network"). A metaphor earns its place only when it is doing real explanatory work, such as the cryptographic key analogy on `model-extraction`, and then it is introduced explicitly rather than dropped in as a synonym.

## Callouts

**A proof gives the intuition first and then the formal argument.** The intuition alone is not enough. After it, "More formally, ..." goes through the same argument again with tuples, sets and indices, in the same simple sentences, and also covers the special cases that the intuition skips. If a figure helps, then it uses the same names as the formal part (see `walks-paths-cycles`).

Use callouts for examples, proofs, warnings, and other asides. Open with `:::type` and an optional title, write plain markdown, and close with `:::` (no `>` prefixes):

**Examples always go in an `:::example` callout, never their own section.** Anything more than a brief in-line mention (a worked example, a traced input, a small case study) belongs in a callout, even when it is long and contains figures, tables, or display math (all of which render inside a `:::` callout). Headings (`##`/`###`) are for the main exposition; examples are asides, so they should read as visually separate boxes and stay out of the table of contents. Callouts cannot nest, so fold a sub-example into its parent rather than opening a second `:::` inside one.

```md
:::example Optional title
Body markdown: **bold**, `code`, inline $math$, [[wikilinks]], and lists:

- first
- second
:::
```

The site renders these as titled, colour-coded boxes (see `byte-pair-encoding` and `mutual-information`). Styled types are `note`, `info`/`tip`/`hint`, `success`/`check`, `warning`/`caution`, `danger`/`error`/`bug`, `question`, `quote`/`abstract`, and the custom `example` and `proof`. Any other type still works, falling back to the accent colour with the type name as its title. Callout bodies are ordinary markdown: bold, inline `$math$` and display `$$…$$` blocks, lists, and fenced code all render. (The Obsidian `> [!type]` blockquote form is also accepted, but it does not support display math, so prefer `:::`.)

## Code blocks

A fenced code block renders as a plate with a terminal-style header and One Dark / One Light syntax highlighting. After the language you may add a filename, which appears in the `$ vi …` header (for example `` ```python train.py ``); with no filename the header falls back to `example.<ext>`.

Comment style in snippets:

- Never pad comments with tabs or spaces to align them. Put a comment on its own line above the code it describes, or inline with a single space after the code.
- Do not number or enumerate comments (`# 1. …`, `# 2. …`) unless the enumeration genuinely belongs there, such as a docstring describing ordered steps.

## Before you finish a page

- The frontmatter is complete and valid, its tags come from the taxonomy, and `sources` cites registry ids and wikilinks only.
- The filename is lowercase and hyphenated, and the title is a short noun phrase.
- A new page is in `navigation.json` and `index.md`, and at least one other page links to it.
- Links sit at their first meaningful mention, with no link-dump footers.
- No em dashes and no semicolons in prose, headings are in sentence case, and each key term is bold where it is defined.
- Every symbol follows `notation.md` and is defined on first use.
- `wiki lint` passes.
