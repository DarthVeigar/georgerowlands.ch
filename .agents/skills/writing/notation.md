# Math notation

- **Math:** author in `$...$` (inline) and `$$...$$` (block), restricted to the **KaTeX-supported** macro set (https://katex.org/docs/supported) so Obsidian's live render and the site's `rehype-katex` prebuild agree. **Follow the notation below for all symbol conventions** (vectors bold-lowercase, matrices bold-uppercase, and so on); it is binding, not optional.

Adapted from the notation section of the *Deep Learning* book (Goodfellow, Bengio & Courville), restricted to the [KaTeX-supported](https://katex.org/docs/supported) macro set so symbols render identically in Obsidian and the future site. When a page needs a symbol not covered here, prefer the closest convention below over inventing a new one; if you must extend, add it to this file.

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
- A grid of values is written as a matrix with entries $X_{ij}$, and a row of values as a vector with entries $x_i$, not as a function on $\mathbb{Z}^d$. If it changes over time, the step is a parenthesized superscript: $X^{(t)}_{ij}$ (see `cellular-automata`).
- The $i$-th training example: $\mathbf{x}^{(i)}$ (parenthesized superscript), distinct from a power $x^2$.
- Indices and positions are plain letters: $i$, $j$, then $h$, with lengths such as $k$, $m$ and $n$. Don't use $\ell$ as an index, it is only the log-likelihood. Some older pages still do.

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
