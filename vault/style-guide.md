---
title: Style Guide
type: reference
created: 2026-06-19
updated: 2026-08-28
tags: [reference, math]
status: mature
sources: []
---

# Style Guide

Binding conventions for everything written in this wiki: prose style first, then math notation. These rules are not optional; the agent and the `wiki lint` checks both assume them.

This page is an **authoring reference for the agent, not reader-facing content**. Apply its conventions silently: never cite it in a note's prose (no "symbols follow the style guide") and never link `[[style-guide]]` from a note body to pad the link count. The catalog in `index.md` is the one place that links it, which is what keeps it reachable in the graph.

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
- **One concept per page.** Link out with `[[wikilinks]]` rather than restating another page's content (papers especially stay thin, see `CLAUDE.md`).
- **Cite sources** in `sources` frontmatter, not with vague prose like "according to the paper". Use `[[wikilinks]]` in the explanation for canonical concept or paper pages. Raw sources are cited by registry id (`"src:<id>"`, see `CLAUDE.md`), never by path. Never mention a raw file in a note body either, by path, filename or slide number. A private source is referred to in prose only by its course ("ETH Zurich's Large Language Models course"), never by lecture, lecturer, deck or slide.
- **Link the first mention, and keep the graph and the text in sync.** Link the first meaningful mention of any page-backed concept or paper, then use the name plainly afterward (do not relink every occurrence). The knowledge graph is built from `[[wikilinks]]` anywhere in the file, *including frontmatter*, so a page-backed `sources` entry creates a graph edge on its own and should also appear as a `[[wikilink]]` in the body. Raw sources are provenance records rather than pages, so their frontmatter paths are sufficient.
- **A link only needs to live on one of the two pages.** The graph is undirected: a single `[[wikilink]]` from A to B already connects them, and a reciprocal link back from B adds no new edge. So put the link on whichever page naturally refers to the other, normally the more specific or dependent one (`transformer` links `tokenization`, not the reverse), and pick the direction that reads well. **Never add a sentence to the second page just to mirror a link.** If a back-reference is not something a reader of that page would actually want, leave it out. An edge is justified by one honest mention, not by two forced ones.
- **Put links in the explanation, not in link-dump footers.** Do not add `Related concepts`, `Related pages`, or `See also` sections that merely list wikilinks. Place a useful link at its first meaningful mention in the exposition. If no natural mention exists, leave the link on the other page or omit the edge.
- **Illustrate visual ideas.** A concept that is fundamentally visual (an architecture, a transformation, a results plot) should include a figure or diagram. See the figure workflow in `CLAUDE.md`.
- **Build intuition and show the work.** The goal of a page is understanding, not just a correct statement of facts. Where it aids understanding, give a concrete worked example, and show how a result follows rather than asserting it: derive it step by step from the underlying math, or from another concept (link that concept with `[[wikilinks]]`). Prefer "here is why, and here is how it follows" over "here is the fact". Lead with the intuition, then make it precise.
- **Make qualitative consequences inspectable in the formula.** When a conclusion depends on which distribution weights an expectation, which argument appears in a denominator, where support is zero, or which term dominates, write out those terms. Include a small numerical distribution or direct substitution when it makes the direction visible. Do not stop at labels such as "asymmetric", "mode seeking", or "maximum entropy" when two or three lines of algebra can show why.
- **No terse negating fragments.** Do not set up a claim and then knock it down with a two- or three-word reversal: "It is not.", "They are not.", "It does not.", "They do not always arrive." It reads as a verbal tic, and the reader has to look back to work out what was being denied. State the true thing instead, in a sentence that stands on its own: "No generality is lost.", "The aggregate leaks anyway.", "Tightening it restores nothing.", "Enough survives it." The same goes for the escalating pair ("stranger and stranger orders", "larger and larger") when a plain statement carries the point. (Six instances were removed on 2026-08-11, across `language-modeling`, `privacy-in-models`, `preference-learning`, `probability-spaces` and `countability`.)
- **Plain words over literary ones.** The reader is here for the technical content, and an unusual word makes them stop and parse the prose instead. Avoid figurative vocabulary where a plain word exists: write "the next step" or "the next case", not "the next **rung**"; prefer "level", "stage", or "step" to "rung", "tier", or "echelon". The same goes for ornamental metaphor generally ("the attack **claws** its way up the network"). A metaphor earns its place only when it is doing real explanatory work, such as the cryptographic key analogy on `model-extraction`, and then it is introduced explicitly rather than dropped in as a synonym.

## Ingesting personal garden notes

Treat the user's garden notes as authored material, not as rough input to summarize. Preserve the intended lesson, including its argument, teaching sequence, intuition, examples, derivations, and level of detail. A split across canonical pages must account for every substantive source section. Do not remove a local explanation merely because another page derives the same result when that explanation is part of the source's reasoning at that point.

Editorial changes are welcome when they improve the writing without changing its message. Fix grammar, divide long sentences and paragraphs, remove accidental repetition, and standardize notation or terminology. Distinctive formulations and worked explanations should remain recognizable. Technical corrections are also welcome, but preserve the intended lesson. If a correction materially changes that lesson, record it in `log.md` and explain the corrected boundary in the exposition instead of silently substituting a different argument.

When the author explicitly marks a set of notes as less certain and grants broader editorial freedom, use that freedom to reorganize the teaching sequence, add missing assumptions or explanations, fill genuine gaps, and replace incorrect claims. Preserve the questions, intuitions, examples, and pedagogical purpose that make the source valuable. Treat this permission as specific to that source set, not as a blanket license to rewrite other garden notes more aggressively.

Cross-linking is part of ingestion. Link the first meaningful mention of every existing prerequisite, statistical concept, mathematical operation, or related canonical page that helps the reader follow the explanation. Check across track boundaries, such as a machine-learning derivation using expectation and variance or a probability page using eigendecomposition. Put those links in the explanation itself, following the general link rules above.

After ingesting or revising a garden note, compare the canonical pages against the complete source. Confirm that every omission is an empty placeholder, a superseded mistake, accidental repetition, or an explicitly documented scope decision. Store the unmodified source under `raw/` so the editorial choices remain auditable.

## Callouts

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

## Notebook embeds

When the **output** is the payoff (a printed result that confirms a worked example, a plot that comes out of real computation, a table), embed an executed notebook cell rather than pasting a static block. Author the notebook in the repo-level `notebooks/` uv workspace, tag the cells, and reference them by tag (or by index, an index range `N-M`, or a tag range `first..last`):

````
```notebook byte-pair-encoding/explore.ipynb
cells: corpus, bpe-implementation, bpe-example
```
````

Keep a hand-written `` ```python `` block for short, illustrative snippets that need not run (pseudocode, an API sketch, a few lines making a point). Reach for an embed when you want code and its result shown together and kept honest as the code changes. The tagging workflow and the `wiki lint` checks live in `CLAUDE.md`.

**Hide plotting boilerplate behind a named function.** An embedded cell that produces a figure should read as data plus intent, not matplotlib setup: define the plotting logic in a separate *untagged* cell as a function whose name and parameters say what it draws (`plot_encoding_heatmap(encodings, title, token_labels=None)`), and embed only the cell that builds the data and calls it. The helper still runs in the committed notebook, so the stored figure stays honest, but the concept page shows two or three meaningful lines instead of axis styling.

Use an **`interactive`** cell (a real ipywidget the reader can drive live, opt-in) only when *manipulating* a parameter is the insight, like a slider over the number of BPE merges. It is a deliberate, heavier choice (it loads an in-browser Python kernel on demand); a static embed is the default. Mechanics are in `CLAUDE.md`.

## Figures and plots

Diagrams and plots are held to different standards.

- A **diagram**, a schematic, architecture, data-flow, state machine, tree, graph, Venn or geometric sketch, may be hand-authored as a clean **SVG**. This is what custom SVGs are for.
- A **plot of data or a function**, a line chart, scatter, bar chart, histogram, a probability density, a sampled point cloud, or a curve such as $f(x) = x^{3/4}$, must **never** be hand-drawn as SVG. Hand-placed points and curves are imprecise and easily hallucinated, misrepresenting the very data they claim to show. A plot must be produced from **real computation**, preferring, in order:
  1. an **existing image** from a source or the user, used as-is (never redraw a provided plot as SVG);
  2. a **notebook** cell whose code generates the plot from a genuine example, task, or exploration, embedded via the notebook directive (see above), when the computation is worth keeping;
  3. a **one-time Python/matplotlib** run rendering a precise PNG into `assets/<slug>/`, when a standalone figure is not worth a notebook.

If you find yourself drawing axes, a curve, or a scatter of points in SVG, stop and generate it from data instead.

**No caption text inside a figure.** The markdown alt text *is* the caption, and the site renders it below the image. An SVG that ends with its own summary line ("Each query halves the bracket, so...") produces two captions stacked on top of each other, and the one inside the image cannot be restyled, translated, or read by a screen reader as caption text. Keep inside the SVG only what labels its parts: axis names, box and arrow labels, short annotations that point at a specific element. Anything that reads as a sentence about the figure as a whole belongs in the alt text.

**A table of source data is an image, not retyped markdown.** Results tables from a paper follow the same rule as plots: reproduce the source image rather than hand-copying the numbers into a markdown table, which invites transcription errors and drops the original's structure (grouped rows, footnote markers, column headings). Retype a table only when you are building it yourself from several sources, or when it is a short conceptual comparison rather than reported measurements.

## Math notation

Adapted from the notation section of the *Deep Learning* book (Goodfellow, Bengio & Courville), restricted to the [KaTeX-supported](https://katex.org/docs/supported) macro set so symbols render identically in Obsidian and the future site. When a page needs a symbol not covered here, prefer the closest convention below over inventing a new one; if you must extend, add it to this page.

### Numbers, arrays, and types

| Object | Style | Example | Source |
| --- | --- | --- | --- |
| Scalar | italic lowercase | $a,\ n,\ \lambda$ | `a, n, \lambda` |
| Vector | **bold** lowercase | $\mathbf{x}$ | `\mathbf{x}` |
| Matrix | **bold** uppercase | $\mathbf{A},\ \mathbf{W}$ | `\mathbf{A}` |
| Tensor (rank 3+) | sans-serif uppercase | $\mathsf{A}$ | `\mathsf{A}` |
| Set | calligraphic uppercase | $\mathcal{S},\ \mathcal{D}$ | `\mathcal{S}` |
| Number sets | blackboard bold | $\mathbb{R},\ \mathbb{N},\ \mathbb{Z}$ | `\mathbb{R}` |
| Identity matrix ($n\times n$) | (special) | $\mathbf{I}_n$ | `\mathbf{I}_n` |

Notes:
- KaTeX has no bold `\mathsf`, so plain `\mathsf{A}` denotes tensors and relies on context. Keep tensors rare.
- **LaTeX macros that KaTeX does not define fail silently in Obsidian and break the site build.** The ones that have actually bitten, both imported from paper and lecture sources: `\emph{...}` (use `\textit{...}`) and `\textsc{...}` for named formal languages (use `\mathrm{...}`, giving $\mathrm{Parity}$). When copying math from a source, check anything outside this page against the [supported list](https://katex.org/docs/supported) rather than assuming, since `wiki lint` does not parse math.
- Real coordinate space: $\mathbb{R}^n$ for vectors, $\mathbb{R}^{m\times n}$ for matrices.

### Indexing

- Element of a vector: $x_i$ (italic scalar; the symbol drops bold once indexed to a scalar).
- Element of a matrix: $A_{ij}$ (row $i$, column $j$).
- Row $i$ of a matrix: $\mathbf{A}_{i,:}$; column $j$: $\mathbf{A}_{:,j}$.
- The $i$-th training example: $\mathbf{x}^{(i)}$ (parenthesized superscript), distinct from a power $x^2$.

### Linear algebra operations

| Operation | Notation | Source |
| --- | --- | --- |
| Transpose | $\mathbf{A}^\top$ | `\mathbf{A}^\top` |
| Inverse | $\mathbf{A}^{-1}$ | `\mathbf{A}^{-1}` |
| Matrix product | $\mathbf{A}\mathbf{B}$ | `\mathbf{A}\mathbf{B}` |
| Elementwise (Hadamard) | $\mathbf{A}\odot\mathbf{B}$ | `\odot` |
| Dot product | $\mathbf{x}^\top\mathbf{y}$ | `\mathbf{x}^\top\mathbf{y}` |
| Norm | $\lVert\mathbf{x}\rVert_2$ | `\lVert\mathbf{x}\rVert_2` |

### Losses, likelihoods, and log-likelihoods

These three collide constantly in the literature, because statistics and optimization each claim $\mathcal{L}$ for their own quantity. The vault settles it once:

| Object | Notation | Notes |
| --- | --- | --- |
| Loss (the thing minimized) | $L$ | Plain capital. $L(\boldsymbol{\theta})$ over a dataset, $L_i$ for one example. Qualify with a subscript when a page has several, as in $L_{\mathrm{NLL}}$. |
| Likelihood (the thing maximized) | $\mathcal{L}$ | `\mathcal{L}`. $\mathcal{L}(\theta) = \prod_i p(x_i;\theta)$, as in `maximum-likelihood-estimation`. |
| Log-likelihood | $\ell$ | `\ell`, the "small mathcal". $\ell = \log\mathcal{L}$. |

So a page that both maximizes a likelihood and minimizes a loss can say so without ambiguity: $L_{\mathrm{NLL}} = -\ell = -\log\mathcal{L}$. Never use $\mathcal{L}$ for a loss, however standard that is in deep-learning papers, and never use $\ell$ for a per-example loss (write $L_i$).

One deliberate exception, added on 2026-08-28: `convex-optimization` and `lagrangian-duality` write the **Lagrangian** as $\mathcal{L}(\lambda, \alpha, \mathbf{w})$. It is neither a loss nor a likelihood, $\mathcal{L}$ is universal for it, and neither page mentions a likelihood, so there is nothing to collide with. Both pages state the convention in the text where the Lagrangian is defined. A page that needed the Lagrangian *and* a likelihood at once would have to rename one of them and say so.

One consequence worth knowing, since it bites immediately: **the smoothness constant cannot also be $L$.** Convex-optimization texts write "$L$-smooth" precisely because they call the loss $f$. With the loss taking $L$, the vault uses $\beta$-smooth and $\mu$-strongly-convex, so the condition number is $\kappa = \beta/\mu$. That pairing is itself standard (Bubeck), and it keeps $\nabla^2 L \preceq \beta\mathbf{I}$ readable, where $\nabla^2 L \preceq L\mathbf{I}$ would not be.

### Calculus and probability

- Derivative and gradient: $\dfrac{dy}{dx}$, $\nabla_{\mathbf{x}} f$ (`\nabla_{\mathbf{x}} f`).
- Partial derivative: $\dfrac{\partial y}{\partial x}$.
- Distribution of a variable: name it explicitly, $x \sim \mathcal{N}(\mu, \sigma^2)$.
- Probability, expectation, variance: $\mathbb{P}(\cdot)$ (`\mathbb{P}`), $\mathbb{E}[\cdot]$ (`\mathbb{E}`), $\mathrm{Var}(\cdot)$. Never $\mathbb{V}$ for the variance, and never a plain $P$ for the measure (leave $p$ and $p_X$ for densities and PMFs).
- Approximation versus asymptotic equivalence: $\approx$ says two quantities are numerically close at a finite $n$, while $\simeq$ (`\simeq`) says their ratio tends to one as $n \to \infty$. Keep them distinct on a page that does both, as `central-limit-theorem` does, where the derivation is a chain of $\simeq$ and the usable finite-$n$ statement is an $\approx$.
- Gaussian: $\mathcal{N}(\mathbf{x};\ \boldsymbol{\mu},\ \boldsymbol{\Sigma})$, with bold Greek for vector or matrix valued parameters (`\boldsymbol{\mu}`, `\boldsymbol{\Sigma}`).

### Functions

- A function: $f:\ \mathbb{R}^m \to \mathbb{R}^n$.
- Composition: $f \circ g$.
- Common activations upright: $\mathrm{ReLU}$, $\mathrm{softmax}$, $\sigma$ (sigmoid).

### Sequences and language models

The `natural-language-processing` track shares one vocabulary of symbols. Reuse these rather than inventing a synonym, because the pages are read in sequence and a second name for the same object reads as a second object.

| Object | Notation | Notes |
| --- | --- | --- |
| Vocabulary | $\Sigma$ | Finite. A symbol may be a character, subword, or word. |
| Vocabulary plus stop symbol | $\Sigma_{\mathrm{EOS}} = \Sigma \cup \{\mathrm{EOS}\}$ | $\mathrm{EOS}$ is not an ordinary token. |
| Complete string | $\mathbf{y} = (y_1,\dots,y_n) \in \Sigma^*$ | Bold for the string, italic $y_t$ for one token. |
| Prefix before position $t$ | $\mathbf{y}_{<t}$ | |
| Empty string / empty prefix | $\epsilon$ | Never `BOS`, which is a *token* some implementations feed to realize $\epsilon$. |
| Next-symbol distribution | $p_{\mathrm{SM}}(a \mid \mathbf{y}_{<t})$ | The sequence model. Not $p_\theta$, unless the parameters are the point. |
| Probability of a complete string | $p_{\mathrm{LN}}(\mathbf{y})$ | The locally normalized construction. What decoders work with. |
| A distribution over $\Sigma^*$, abstractly | $p_{\mathrm{LM}}$ | The *definition* of a language model. Equals $p_{\mathrm{LN}}$ only when tight. |
| Probability simplex | $\Delta(\Sigma_{\mathrm{EOS}})$ | Always $\Delta(\cdot)$, never $\Delta^{n-1}$. |
| Small positive tolerance | $\varepsilon$ | `\varepsilon`, kept distinct from the empty string $\epsilon$. |
| Context encoding function | $\mathrm{enc}(\mathbf{y}_{<t})$ | The slot each architecture fills. Upright, like $\mathrm{softmax}$. Prefer it to $h$ generally, since $h$ connotes a neural hidden state and the framework covers n-gram models too. A page specifically about a neural architecture may write $\mathbf{h}_t = \mathrm{enc}(\mathbf{y}_{<t})$ and then use $\mathbf{h}_t$, which is idiomatic there. |
| Input embedding matrix | $\mathbf{E}$ | Rows are the representations a model reads **in**. |
| Unembedding matrix | $\mathbf{W}_u$ | Rows are the representations a model scores **out** against. |

$\mathbf{E}$ and $\mathbf{W}_u$ are **different matrices** and must not be conflated: they coincide only under **weight tying** ($\mathbf{W}_u = \mathbf{E}$, as in GPT-2), which is a modelling choice and not a general fact. Sources vary here, and several (including `formal-aspects-2023`) write $\mathbf{E}$ for the output matrix. Translate such a source to $\mathbf{W}_u$ on import rather than adopting its letter, or the page will silently assert weight tying.

One deliberate exception: `tokenization` is the only page that must see characters and tokens at once, so there $\Sigma$ is the character alphabet and $\Delta$ is the token vocabulary. Any page doing that has to say so explicitly, and say which symbol the rest of the track would use.

A second deliberate exception, to the bold-uppercase-means-matrix rule above: `long-short-term-memory` writes the **LSTM cell state** as $\mathbf{C}_t$ (bold capital) to match the canonical LSTM diagrams, even though it is a *vector*, the same shape as $\mathbf{h}_t$, not a matrix. It is the one place a bold capital is not a matrix; the page states this outright. Do not "correct" it to $\mathbf{c}_t$.

### Rules

- Inline math uses single `$...$`; display math uses `$$...$$` on its own lines.
- **Display math inside list items must be indented** to the item's content column (three spaces for a `1.` marker, two for a `-` marker), along with any prose that continues the item after it. An unindented `$$` block between items ends the list: the numbering splits and the equation falls outside the item (this is CommonMark, not a renderer bug; verified against the site pipeline, which renders indented math inside `<li>` correctly).
- Keep bold and non-bold consistent: a vector is $\mathbf{x}$ everywhere; its $i$-th scalar entry is $x_i$.
- Prefer $\top$ for transpose over `^T`.
