---
title: Style Guide
type: reference
created: 2026-06-19
updated: 2026-06-19
tags: [reference, math]
status: mature
sources: []
---

# Style Guide

Binding conventions for everything written in this wiki: prose style first, then math notation. Pages should link here with `[[style-guide]]`. These rules are not optional; the agent and the `wiki lint` checks both assume them.

## Writing style

- **No em dashes.** Do not use `—` (or ` -- `). Use a comma, a colon, parentheses, or split the sentence instead.
- **Define symbols and acronyms on first use**, even when they follow the notation rules below.
- **Sentence-case headings** (`## Why it helps`, not `## Why It Helps`).
- **Active voice and short sentences.** Prefer "ResNet adds the input back" over "the input is added back by ResNet".
- **Lead with the idea, then the detail.** Each page should make sense read top to bottom by someone new to the topic.
- **One concept per page.** Link out with `[[wikilinks]]` rather than restating another page's content (papers especially stay thin, see `CLAUDE.md`).
- **Cite sources** with `[[wikilinks]]` to the relevant `papers/` page or a `raw/` path, not prose like "according to the paper".
- **Illustrate visual ideas.** A concept that is fundamentally visual (an architecture, a transformation, a results plot) should include a figure or diagram. See the figure workflow in `CLAUDE.md`.
- **Build intuition and show the work.** The goal of a page is understanding, not just a correct statement of facts. Where it aids understanding, give a concrete worked example, and show how a result follows rather than asserting it: derive it step by step from the underlying math, or from another concept (link that concept with `[[wikilinks]]`). Prefer "here is why, and here is how it follows" over "here is the fact". Lead with the intuition, then make it precise.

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

### Calculus and probability

- Derivative and gradient: $\dfrac{dy}{dx}$, $\nabla_{\mathbf{x}} f$ (`\nabla_{\mathbf{x}} f`).
- Partial derivative: $\dfrac{\partial y}{\partial x}$.
- Distribution of a variable: name it explicitly, $x \sim \mathcal{N}(\mu, \sigma^2)$.
- Probability, expectation, variance: $P(\cdot)$, $\mathbb{E}[\cdot]$ (`\mathbb{E}`), $\mathrm{Var}(\cdot)$.
- Gaussian: $\mathcal{N}(\mathbf{x};\ \boldsymbol{\mu},\ \boldsymbol{\Sigma})$, with bold Greek for vector or matrix valued parameters (`\boldsymbol{\mu}`, `\boldsymbol{\Sigma}`).

### Functions

- A function: $f:\ \mathbb{R}^m \to \mathbb{R}^n$.
- Composition: $f \circ g$.
- Common activations upright: $\mathrm{ReLU}$, $\mathrm{softmax}$, $\sigma$ (sigmoid).

### Rules

- Inline math uses single `$...$`; display math uses `$$...$$` on its own lines.
- Keep bold and non-bold consistent: a vector is $\mathbf{x}$ everywhere; its $i$-th scalar entry is $x_i$.
- Prefer $\top$ for transpose over `^T`.
