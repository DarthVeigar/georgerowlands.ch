---
title: Controlled generation
type: concept
created: 2026-07-13
updated: 2026-07-15
tags: [generative, transformer]
status: draft
sources: ["src:14566a02bb", "src:c60e7e643b"]
---

# Controlled generation

Plain [[language-modeling#decoding|decoding]] asks for strings that are probable under the model. Often we want strings that are also **good** by some external standard: on a topic, in a sentiment, non-toxic, or, increasingly, machine-parseable such as valid JSON, a well-formed function call, or code that compiles. **Controlled generation** biases a pretrained [[language-modeling|language model]] toward that standard at inference time, without retraining it.

## The Bayesian target

Suppose we have a classifier $p(\text{good} \mid \mathbf{y})$ scoring whether a complete string $\mathbf{y} \in \Sigma^*$ meets the standard (the literature calls this a **control target** $c$: non-toxic, a target length, a sentiment. This page just writes it "good"), and a language model $p(\mathbf{y})$ (the [[language-modeling#global-and-local-normalization|locally normalized]] $p_{\mathrm{LN}}$). What we want to sample from is the posterior over strings given that they are good, which Bayes' theorem writes as

$$
p(\mathbf{y} \mid \text{good}) = \frac{p(\text{good} \mid \mathbf{y})\, p(\mathbf{y})}{p(\text{good})}, \qquad p(\text{good}) = \sum_{\mathbf{y} \in \Sigma^*} p(\text{good} \mid \mathbf{y})\, p(\mathbf{y}).
$$

The numerator is easy: reweight the model by how good each string is. The trouble is the normalizer $p(\text{good})$, a sum over the countably infinite set $\Sigma^*$. It is an infinite sum we cannot evaluate, the same intractability that blocks the argmax in [[language-modeling#why-the-most-probable-string-is-out-of-reach|the decoding problem]]. So the posterior is well-defined but we cannot sample from it directly, and controlled generation is the art of approximating it one token at a time.

## Two families of methods

Because $p(\text{good})$ is intractable, every method is an approximation, and they split in two. **Heuristic scoring functions** reshape the per-step distribution with a cheap surrogate for $p(\text{good} \mid \mathbf{y})$ and sample left-to-right, as in [[sampling-adapters]]. They are fast but locally greedy. **Heuristic algorithms** keep the exact posterior and use a sampler (Monte Carlo or gradient-based) that never needs the normalizer $p(\text{good})$. They are heavier but less biased.

## Heuristic scoring functions

The classic instance, **FUDGE** ([Yang & Klein 2021](https://arxiv.org/abs/2104.05218)), moves the control inside the autoregressive loop. Instead of scoring finished strings, train a **prefix scorer** that predicts, from a partial sequence $\mathbf{y}_{\le t}$, whether the *eventual* completed string will be good. The next-token distribution then becomes the model's own conditional reweighted by that scorer:

$$
p(y_t \mid \mathbf{y}_{<t}, \text{good}) \propto p(\text{good} \mid \mathbf{y}_{\le t}) \cdot p_{\mathrm{SM}}(y_t \mid \mathbf{y}_{<t}).
$$

This is tractable because the reweighting is over the finite vocabulary $\Sigma$ at each step, so it renormalizes locally and never touches the infinite $p(\text{good})$. It slots straight into ancestral [[sampling-adapters]]: at every step, tilt the model's distribution toward tokens the scorer expects to lead somewhere good, then sample. The catch is that it is greedy over prefixes, a token that looks promising now may not survive, so per-step reweighting only approximates the true posterior (more on this below).

Two variants change *where* the control signal comes from.

- **DExperts** ([Liu et al. 2021](https://arxiv.org/abs/2105.03023)) skips the classifier and uses two small language models: an **expert** $p_{c^+}$ finetuned on the desired attribute and an **anti-expert** $p_{c^-}$ finetuned on its opposite. The base model is reweighted by their ratio, $\tilde{p}(y_t \mid \mathbf{y}_{<t}, \text{good}) \propto p_{\mathrm{SM}}(y_t \mid \mathbf{y}_{<t})\left(p_{c^+}(y_t \mid \mathbf{y}_{<t}) / p_{c^-}(y_t \mid \mathbf{y}_{<t})\right)^{\alpha}$, boosting tokens the expert prefers and the anti-expert avoids. It is the same log-ratio trick as contrastive decoding in [[sampling-adapters]], used for an attribute rather than for quality.
- **Self-debiasing** ([Schick et al. 2021](https://arxiv.org/abs/2103.00453)) needs no extra models: it [[prompting|prompts]] the same LM to *produce* the unwanted attribute ("The following text contains toxic language: ..."), then suppresses tokens whose probability rises under that prompt relative to the unprompted model. The control signal is the model's own reaction to a description of the attribute.

## Heuristic algorithms: sampling from the energy

The scoring functions above are locally greedy: they reshape one step at a time and can paint themselves into a corner. The other family keeps the *exact* posterior and works harder to sample it. Written as an **energy-based model**, $p(\mathbf{y} \mid \text{good}) \propto \exp(-E(\mathbf{y} \mid \text{good}))$ with energy

$$
E(\mathbf{y} \mid \text{good}) = -\log p(\text{good} \mid \mathbf{y}) - \sum_{t} \log p_{\mathrm{SM}}(y_t \mid \mathbf{y}_{<t}),
$$

the intractable normalizer disappears from any sampler that needs only energy *gradients* or *differences*, not absolute probabilities.

- **Langevin dynamics** samples by noisy gradient descent on the energy, $\mathbf{x}^n \leftarrow \mathbf{x}^{n-1} - \varepsilon \nabla_{\mathbf{x}} E(\mathbf{x}^{n-1}) + \sqrt{2\varepsilon}\,\mathbf{z}^{n-1}$, walking toward low energy (high probability) without ever computing the normalizer. It needs a continuous, differentiable space, but text is discrete.
- **MuCoLa** ([Kumar et al. 2022](https://arxiv.org/abs/2205.12558)) runs Langevin over token *embeddings* in $\mathbb{R}^d$ and projects each step to the nearest real token. The projection restores discreteness but loses the convergence guarantee.
- **Structured Voronoi sampling** (Amini, Du & Cotterell, NeurIPS 2023) defines the energy everywhere over the Voronoi cells of the token embeddings, so no projection is needed and sampling is better behaved.

These are heavier than a per-step scoring function but come closer to the true controlled distribution, correcting the local-greediness bias.

## Hard constraints: constrained decoding

A common special case is a classifier that is not soft but $0$ or $1$: a token is either **allowed** or **forbidden** by a hard rule. Then the reweighting collapses to a mask, zero out every next token that violates the constraint and renormalize over the survivors, which is exactly the truncation adapter from [[sampling-adapters]] with the kept set chosen by a rule rather than by probability.

The rule is usually a **grammar**. A context-free grammar is a tuple $G = (V, \Sigma, R, S)$ of a finite set $V$ of **nonterminals** (the syntactic categories), the terminal alphabet $\Sigma$ (here the model's vocabulary), a finite set $R$ of **production rules** $A \to \alpha$ that rewrite a nonterminal $A \in V$ as a string $\alpha$ of terminals and nonterminals, and a **start symbol** $S \in V$. Applying rules from $S$ until only terminals remain **derives** a string, and the grammar's language $L(G) \subseteq \Sigma^*$ is the set of strings derivable this way ([[formal-languages]]). "Good" now means exactly $\mathbf{y} \in L(G)$.

This gives the kept set a precise definition. After a prefix $\mathbf{y}_{<t}$, an incremental parser computes the symbols that keep some valid string reachable,

$$
\mathcal{C}(\mathbf{y}_{<t}) = \{a \in \Sigma : \mathbf{y}_{<t}\,a \text{ is a prefix of some } \mathbf{y} \in L(G)\},
$$

and decoding masks everything outside $\mathcal{C}(\mathbf{y}_{<t})$. A token is allowed not because it is *itself* legal, but because at least one legal completion still runs through it.

The point is sharpest when the model's favourite tokens are the invalid ones. Take a fragment of a grammar for matplotlib calls:

$$
\begin{aligned}
\textit{Call} &\to \textit{Module}\;\texttt{.}\;\textit{Attr}\;\texttt{(}\;\textit{Args}\;\texttt{)} \\
\textit{Module} &\to \texttt{plt} \\
\textit{Attr} &\to \texttt{show} \mid \texttt{plot} \mid \texttt{figure} \mid \texttt{title} \mid \texttt{savefig}
\end{aligned}
$$

After the prefix `plt.`, any derivation of a *Call* has consumed *Module* and the dot, so $\mathcal{C}$ is exactly the right-hand sides of *Attr*. Continuing python code there, GPT-2 instead puts most of its next-token mass on `"com"`, `"org"`, `"jpg"`, having seen `plt` in URLs and filenames far more often than as the matplotlib alias. None of those appear in any *Attr* rule, so the mask deletes them and the mass renormalizes onto the attributes that can still parse:

![After the prefix "plt.", the language model ranks invalid tokens like "com" and "jpg" highest, and a validity check keeps only tokens that can still parse (show, plot, figure) and renormalizes the mass onto them.|560](../../../../assets/controlled-generation/constrained-decoding.svg)

One wrinkle in practice: a grammar's terminals are written as words like `savefig`, while the model emits [[byte-pair-encoding|subword]] tokens that may split one terminal across several steps or span two at once. An implementation has to track the parser state against the token boundaries the model actually uses, which is most of the work in systems like PICARD, an incremental SQL parser run alongside the LM ([Scholak et al. 2021](https://arxiv.org/abs/2109.05093)).

Masking guarantees the output parses, but it does not give the true constrained posterior. Renormalizing over the survivors at each step is locally greedy in the same way FUDGE is: a token can be locally valid yet lead into a corner where every legal continuation is one the model finds unlikely, and the mass spent getting there cannot be taken back. Sequential Monte Carlo methods reweight and resample whole partial sequences to correct that bias ([Loula et al. 2025](https://arxiv.org/abs/2504.13139)), the same move the heuristic algorithms above make. This is what turns an unreliable "please output valid JSON" prompt into a guarantee: a schema, a function signature, and a target language are all grammars, so the sampler can only produce strings that satisfy them by construction.
