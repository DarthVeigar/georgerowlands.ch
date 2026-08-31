---
title: Classical models
type: concept
created: 2026-07-27
updated: 2026-07-27
tags: [theory, probability]
status: draft
sources: ["src:10a7cebef7", "src:e18b6e6e37"]
---

# Classical models

A [[finite-automata#weighted-automata|weighted automaton]] and a [[context-free-languages#weighted-grammars|weighted grammar]] both assign a number to every string. A [[language-modeling|language model]] is a *distribution* over strings. Turning the first into the second is the whole content of this page, and it is a short step with a long shadow: which machine you start from decides which distributions you can reach, and past a certain level it also decides what you can no longer check about the model you have.

The machines themselves, their weights, stringsums, allsums, and termination criteria, belong to the theory of computation and are developed there. What follows uses them.

## A machine becomes a model

A weighted machine $\mathcal{A}$ gives each string $\mathbf{y}$ a stringsum $\mathcal{A}(\mathbf{y})$. There are exactly two ways to read those numbers as probabilities, and they are the two normalizations from [[language-modeling]].

**Globally normalized.** Divide by the allsum,

$$
p_{\mathrm{LM}}(\mathbf{y}) = \frac{\mathcal{A}(\mathbf{y})}{Z(\mathcal{A})} ,
$$

which needs $Z(\mathcal{A}) < \infty$, that is, a normalizable machine. This is a genuine distribution by construction and therefore **always tight**, since the denominator is by definition what the numerator sums to. It is also a genuine [[language-modeling|energy-based model]]: setting the energy to $-\log \mathcal{A}(\mathbf{y})$ and exponentiating recovers exactly this ratio.

**Locally normalized.** Constrain the machine so every choice it makes is already a distribution (a PFSA, a PCFG), and read the stringsum as a probability directly, $p_{\mathrm{LM}}(\mathbf{y}) = \mathcal{A}(\mathbf{y})$, with no division at all. Nothing has to be summed over $\Sigma^*$. The catch is the familiar one: those numbers need not sum to one over $\Sigma^*$, and a model that fails to is **not tight**, leaking mass onto infinite strings.

The two roads meet. Weight pushing turns any normalizable non-negative machine into a locally normalized one defining the same distribution, on both the [[finite-automata#two-roads-to-a-distribution-and-why-they-meet|automaton]] and the [[context-free-languages#local-and-global-weights-agree|grammar]] side. So the choice between them is a choice of parametrization, not of expressive power. This is the concrete, checkable face of the general relationships between local normalization, global normalization, and language models on [[language-modeling]].

Tightness is where the two differ, and the machine gives an exact answer where a neural model gives none.

| Model class | Tight when |
| --- | --- |
| globally normalized weighted machine | always (given normalizability) |
| PFSA | every accessible state is co-accessible |
| PCFG | guaranteed tight if the first-moment matrix has $\lvert\lambda_{\max}\rvert < 1$, leaky if it is $>1$, with the boundary handled separately |
| probabilistic two-stack machine | undecidable |

## Finite-state language models

A **finite-state language model** is one whose weighted language is that of some weighted finite-state automaton. Read as a model, the automaton's parts line up with a sequence model's exactly:

- a state $q$ stands for the history $\mathbf{y}_{<t}$, or rather for the equivalence class of histories the machine cannot tell apart,
- a transition weight $q \xrightarrow{y/w} q'$ is the conditional $p_{\mathrm{SM}}(y \mid \mathbf{y}_{<t})$,
- the final weight $\rho(q)$ is $p_{\mathrm{SM}}(\mathrm{EOS} \mid \mathbf{y}_{<t})$.

That last line is worth stating on its own, because it explains a piece of machinery that looks arbitrary from either side alone.

:::info The final weight is the stop probability
$\rho(q)$ is the probability of *ending* a run in state $q$, so under the history reading it is exactly the probability of ending the string. This is why a PFSA needs no special stopping symbol in its alphabet, and equally why a neural language model needs an explicit $\mathrm{EOS}$: the automaton already had somewhere to put that mass, in $\rho$, and the softmax does not until you give it a row. The local-normalization condition $\rho(q) + \sum w = 1$ is the automaton's version of the softmax summing to one over $\Sigma \cup \{\mathrm{EOS}\}$.
:::

:::example A one-state language model
Take one state $q$ that is also the initial state. From $q$, emit `a` and return to $q$ with probability $0.7$, or stop with final weight $\rho(q)=0.3$. The two choices sum to one. Producing $a^n$ means taking the loop $n$ times and then stopping, so

$$
p_{\mathrm{LM}}(a^n)=0.7^n\cdot 0.3,
\qquad n\geq 0.
$$

The probabilities over all finite strings sum to

$$
\sum_{n=0}^{\infty}0.3(0.7)^n
=
\frac{0.3}{1-0.7}
=1.
$$

This is local normalization viewed globally: the outgoing transition and final weight form a distribution at each step, and repeated stopping opportunities make the probabilities of all finite strings add to one. If the loop had weight $1$ and the final weight were $0$, the per-state choices would still sum to one but the machine would generate forever, assigning total mass $0$ to finite strings. Local normalization alone does not guarantee tightness.
:::

### n-grams are the smallest case

The [[n-gram-models|n-gram model]] is usually taught on its own, but it is a probabilistic automaton with a particularly rigid state set. The **n-gram assumption** is the $(n-1)$-order [[markov-chains|Markov assumption]], that the next symbol depends only on the previous $n-1$,

$$
p_{\mathrm{SM}}(y_t \mid \mathbf{y}_{<t}) = p_{\mathrm{SM}}\big(y_t \mid y_{t-n+1}, \dots, y_{t-1}\big) .
$$

Finitely many histories means finitely many contexts, which is exactly the finite-state property, and the automaton writes itself. Its **states are the length-$(n-1)$ histories**, padded with $\mathrm{BOS}$ at the start. A transition from history $\mathbf{h}$ on symbol $y$ carries weight $p_{\mathrm{SM}}(y \mid \mathbf{h})$ and lands on the updated history. The final weight is $\rho(\mathbf{h}) = p_{\mathrm{SM}}(\mathrm{EOS} \mid \mathbf{h})$.

Every n-gram model is therefore a PFSA, substochastic after trimming, so every finite-state result applies to it unchanged: its normalizer is a matrix inverse, and it is tight exactly when it has no accessible dead ends.

n-grams do not even need the full power of a finite-state machine. Their decisions depend only on which blocks of symbols occur consecutively, so they sit at the very bottom of the **subregular** hierarchy, in the **strictly local** languages, one level above the finite languages.

![Nested rounded rectangles showing containment: the regular languages, equal to those recognizable by a weighted finite-state automaton, contain the subregular languages, which contain the strictly local languages produced by the n-gram assumption, which contain the finite languages.|480](../../../../assets/classical-language-models/subregular-hierarchy.svg)

The neural n-gram of Bengio, which replaces the count table with a small network, is still an n-gram and hence still a WFSA, only with its transition weights produced by a differentiable scorer rather than looked up. Its architecture and the maximum-likelihood counting solution live on [[n-gram-models]].

## Context-free and pushdown language models

Going up a level, a language model is **context-free** when its weighted language is that of some weighted context-free grammar, and it is a **pushdown language model** when its weighted language is that of some weighted pushdown automaton. Since [[context-free-languages#weighted-pushdown-automata|WPDAs and WCFGs describe the same weighted languages]], and likewise their probabilistic versions, those two names pick out the same class of models. The grammar and the automaton are two parametrizations of one thing, and which to reach for is a question of convenience: the grammar carries the derivation structure, and the automaton is what another machine can simulate.

What the extra level buys is context that is not bounded by a fixed window. An n-gram's state is the last $n-1$ symbols and nothing else. A pushdown model's state includes a stack of unbounded depth, so it can hold a dependency open across arbitrarily much intervening material, which is what the center-embedded sentences on [[context-free-languages]] require and what no n-gram can do at any order.

Two things about training and checking a model at this level are worth keeping.

**Fitting cannot break tightness.** A PCFG whose rule weights are relative frequencies counted off a corpus of finite trees always terminates, because the counts inherit the finiteness of the trees they came from. Maximum-likelihood estimation therefore lands on a tight model by construction. This is a sharp contrast with neural models, where nothing in gradient training rules out a leaky one, and where the leak is not detectable by inspecting the parameters (see [[rnn-expressiveness]]).

**Support is not the same as distribution.** "Context-free" is a real restriction on *which distributions* a model can have, not only on which strings it can produce. Over the one-symbol alphabet $\Sigma = \{a\}$, let

$$
p_{\mathrm{LM}}(a^n) = e^{-\lambda}\frac{\lambda^n}{n!},
$$

a [[poisson-distribution|Poisson]] distribution over string lengths. Its support is the whole of $\Sigma^*$, which the trivial one-rule grammar generates. Yet no weighted context-free grammar assigns exactly these probabilities: grammar weights are products along trees, and the factorial tail is not of that shape. A model class can cover every string you care about and still be unable to weight them the way you need.

## Where the classical ladder stops

Add a second stack and the machine becomes [[context-free-languages|Turing complete]], which sounds like the end of the story and is really the end of a different one. Everything gained in expressive power is paid for in analyzability, and the exchange rate is unforgiving: for a probabilistic two-stack machine, tightness is [[undecidability|undecidable]], because a machine that terminates exactly when a simulated Turing machine halts would otherwise decide the halting problem.

So the classical ladder is most useful read as a table of what is still checkable.

| Model class | Normalizer | Tightness |
| --- | --- | --- |
| finite-state (PFSA, n-gram) | matrix inverse $(\mathbf{I}-\mathbf{T})^{-1}$ | structural, decidable |
| context-free (PCFG, WPDA) | nonlinear system, no closed form | spectral, decidable |
| two stacks and beyond | not computable in general | undecidable |

Each row loses something the row above it had. That is the framing every later expressiveness result inherits, because the question asked of a neural architecture is which of these rows it lands in: a [[rnn-expressiveness|recurrent network]] lands in the first row under fixed-point arithmetic and the last one under idealized infinite-precision arithmetic, and the same question is then asked of the [[transformer]].
