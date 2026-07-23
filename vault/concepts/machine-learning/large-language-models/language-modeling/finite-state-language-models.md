---
title: Finite-state models
type: concept
created: 2026-07-23
updated: 2026-07-23
tags: [theory, generative, probability]
status: draft
sources: ["src:10a7cebef7", "[[language-modeling]]", "[[finite-automata]]"]
---

# Finite-state models

A language model is **finite-state** when it distinguishes only finitely many contexts. However long the history grows, the next-symbol distribution $p_{\mathrm{LM}}(y \mid \mathbf{y})$ depends on it through one of a finite set of cases. This is the simplest interesting class of [[language-modeling|language models]], and the [[n-gram-models|n-gram model]] is its most familiar member: it keeps only the last few symbols, so the number of distinct conditionals is bounded in advance.

Two things make the class worth a careful page rather than a footnote. It is a **baseline** that later architectures are measured against, and it is a **theoretical lens**: [[recurrent-neural-networks|recurrent networks]] and [[transformer|transformers]] are analysed by asking which finite-state (and larger) machines they can simulate. Because everything here is exact, quantities that are hopeless for a neural model can be computed in closed form, the expected value and variance of the generated string length, the entropy of the model, or the divergence between two such models, which is exactly why the formalism repays the effort.

The vehicle is the **weighted finite-state automaton**. This page builds it from the unweighted machine, uses it to define finite-state language models, shows how to normalize and when they are [[language-modeling#tightness|tight]], and closes by placing n-grams inside it. The unweighted theory (states, runs, determinism, regular languages) lives in [[finite-automata]] and [[formal-languages]]; only a one-paragraph recap appears here.

## From unweighted to weighted automata

An unweighted [[finite-automata|finite-state automaton]] reads a string left to right and answers one yes/no question: does a path labelled by that string run from an initial state to a final state? The machine is a tuple $(\Sigma, Q, I, F, \delta)$ with alphabet $\Sigma$, finite state set $Q$, initial states $I \subseteq Q$, final states $F \subseteq Q$, and transitions $\delta$. Deterministic and non-deterministic versions recognize exactly the same class, the **regular languages**, and $\epsilon$-transitions move between states without consuming a symbol.

A **weighted** automaton (WFSA) attaches a real number to every transition and asks a quantitative question instead: with what total weight does the machine accept a string? Its transitions live in $Q \times (\Sigma \cup \{\epsilon\}) \times \mathbb{R} \times Q$, written $q \xrightarrow{a/w} q'$. The surprising part of the definition, and the one worth slowing down on, is what happens to the initial and final states.

:::note Why $\lambda$ and $\rho$ are functions, not state sets
A WFSA is a tuple $(\Sigma, Q, \delta, \lambda, \rho)$ with **no** $I$ and $F$. In their place sit two weighting functions

$$
\lambda : Q \to \mathbb{R}, \qquad \rho : Q \to \mathbb{R}.
$$

The state sets are not gone, they are *recovered*: a state is initial exactly when it carries non-zero initial weight, and final exactly when it carries non-zero final weight,

$$
I = \{q \in Q \mid \lambda(q) \neq 0\}, \qquad F = \{q \in Q \mid \rho(q) \neq 0\}.
$$

Why replace a set by a function? Because the unweighted machine only had to answer *whether* a state starts or ends a run, a one-bit fact a set can store. The weighted machine has to answer *with how much weight* a run starting or ending there counts, and that is a number per state, which is what a function stores. Membership in $I$ is just the special case "$\lambda(q) = 1$", and the two-valued world of the unweighted automaton is the special case where every weight is $0$ or $1$.

The names carry the mnemonic. In the weight of a path (next section) $\lambda$ multiplies on the **l**eft, at the origin, and $\rho$ multiplies on the **r**ight, at the destination.
:::

Graphically the conventions follow the two functions. A transition weight is written after its symbol, `a / w`, on the edge. The **initial weight** $\lambda(q)$ rides on the incoming start arrow, and the **final weight** $\rho(q)$ is written inside the node after a slash. In the automaton below, state $1$ is the only initial state (its start arrow carries $\lambda = 1$) and states $2$ and $3$ are final (drawn as double circles, carrying $\rho = 0.3$ and $\rho = 0.6$).

![A three-state PFSA. State 1 is initial with an incoming arrow labelled lambda equals 1. States 2 and 3 are double-circled final states carrying final weights rho equal to 0.3 and 0.6. Transitions carry symbol-and-weight labels, and at each state the outgoing weights plus the final weight sum to one.|560](../../../../assets/finite-state-language-models/pfsa-lambda-rho.svg)

The graph view also invites a matrix view. For each symbol $a$, the **symbol-specific transition matrix** $\mathbf{T}^{(a)}$ has the total weight of $a$-labelled transitions from state $i$ to state $j$ in entry $(i,j)$, and the full **transition matrix** is $\mathbf{T} = \sum_{a \in \Sigma} \mathbf{T}^{(a)}$. This is the object that later turns the infinite sum defining the normalizer into a single matrix inverse (see [[vector-spaces]] for the linear-algebra background).

## Paths, stringsum, and allsum

A **path** $\boldsymbol{\pi}$ is a sequence of consecutive transitions; its **yield** is the concatenation of the symbols along it, and $p(\boldsymbol{\pi})$, $n(\boldsymbol{\pi})$ denote its origin and destination. Weighting a path is a two-step story that the notation makes easy to conflate, so it is worth separating. The **inner weight** multiplies the transition weights,

$$
w_{\mathrm{I}}(\boldsymbol{\pi}) = \prod_{i=1}^{|\boldsymbol{\pi}|} w_i ,
$$

and the **full path weight** wraps it in the endpoint weights,

$$
w(\boldsymbol{\pi}) = \lambda\big(p(\boldsymbol{\pi})\big)\, w_{\mathrm{I}}(\boldsymbol{\pi})\, \rho\big(n(\boldsymbol{\pi})\big).
$$

This is where $\lambda$ on the left and $\rho$ on the right earn their names, and where the "product over transitions" lives.

A string, by contrast, is scored by a **sum**, and keeping the two operations straight is the whole game. A single string can be the yield of several paths (whenever the machine is non-deterministic), so the weight it receives, its **stringsum**, adds up the weights of *all* paths that yield it,

$$
\mathcal{A}(\mathbf{y}) = \sum_{\boldsymbol{\pi} \in \Pi(\mathcal{A}, \mathbf{y})} w(\boldsymbol{\pi}) ,
$$

where $\Pi(\mathcal{A}, \mathbf{y})$ is the set of paths with yield $\mathbf{y}$. The product runs *inside* one path over its transitions; the sum runs *across* the paths. When the automaton is deterministic there is at most one such path, so the sum collapses to a single term, which is why determinism makes these quantities cheap. The $(\mathbf{y}, \mathcal{A}(\mathbf{y}))$ pairs form the **weighted language** of $\mathcal{A}$, and a weighted language is **weighted regular** when some WFSA realizes it.

Summing over all strings at once gives the **allsum**, the total weight the machine puts on everything,

$$
Z(\mathcal{A}) = \sum_{\mathbf{y} \in \Sigma^*} \mathcal{A}(\mathbf{y}) = \sum_{\boldsymbol{\pi} \in \Pi(\mathcal{A})} w(\boldsymbol{\pi}) .
$$

The second equality is the key observation: ranging over all strings and then over the paths that yield each one enumerates every path in the machine exactly once. A cyclic automaton has infinitely many paths, so this is an infinite sum and **need not be finite**. When it is finite we call the automaton **normalizable**, $Z(\mathcal{A}) < \infty$, and normalizability is precisely the condition that lets us turn a machine into a distribution.

## Computing the allsum

The allsum looks intractable, an infinite sum over paths, but the matrix view makes it a closed form. Collecting $\lambda$ and $\rho$ into vectors $\boldsymbol{\lambda}, \boldsymbol{\rho}$ and using the transition matrix $\mathbf{T}$, the total over all paths factors as

$$
Z(\mathcal{A}) = \boldsymbol{\lambda}^{\top} \mathbf{T}^{*} \boldsymbol{\rho}, \qquad
\mathbf{T}^{*} = \sum_{d=0}^{\infty} \mathbf{T}^{d},
$$

because $\mathbf{T}^d$ collects the inner weights of all length-$d$ paths. That series is the matrix version of a geometric series, and the same manipulation as in the scalar case gives, whenever the inverse exists,

$$
\mathbf{T}^{*} = (\mathbf{I} - \mathbf{T})^{-1}.
$$

So the normalizer of a finite-state model is one matrix inversion, cubic in the number of states, $O(|Q|^3)$.

:::note When the allsum is finite (the key statement)
The geometric series converges exactly when the spectral norm satisfies $\lVert \mathbf{T} \rVert_2 < 1$, equivalently when every eigenvalue of $\mathbf{T}$ has magnitude below $1$. In that case $\mathbf{I} - \mathbf{T}$ has strictly positive eigenvalues and is invertible, so the allsum is finite and the automaton is normalizable. This single spectral condition is what decides whether a cyclic weighted automaton defines a distribution at all.
:::

Faster algorithms exist for structured machines: linear time for acyclic automata, and a decomposition into strongly connected components for the rest. All of them are **differentiable** in the transition weights, so a WFSA whose weights are produced by a parametrized scorer can be trained end to end by [[gradient-descent|gradient-based learning]], the normalizer and its gradient computed together.

## Probabilistic automata and local normalization

Not every WFSA is a language model. Arbitrary real weights can be negative, so the first restriction is that all weights be **non-negative**. The sharper special case is the **probabilistic** finite-state automaton (PFSA), which is a WFSA whose weights are already normalized locally:

$$
\sum_{q \in Q} \lambda(q) = 1, \qquad
\text{and for every } q:\quad \rho(q) + \sum_{q \xrightarrow{a/w} q'} w = 1 .
$$

The first equation makes the initial weights a distribution over where to start. The second makes each state's own choices a distribution: standing in $q$, the machine either follows one of its outgoing transitions or stops, and those options, the outgoing weights **together with** the final weight $\rho(q)$, sum to one. A PFSA is therefore a [[language-modeling|locally normalized]] model wearing automaton clothing, a normalized next-step distribution at every state.

That reading fixes the meaning of the final weight.

:::info The final weight is EOS
$\rho(q)$ is the probability of *ending* a run in state $q$, which is the probability of ending the string. It plays exactly the role of $p_{\mathrm{SM}}(\mathrm{EOS} \mid \mathbf{y})$ in a [[language-modeling|sequence model]], where $q$ stands for the history $\mathbf{y}$. This is why a PFSA needs no special stopping symbol in its alphabet: the machinery for stopping is already there, in $\rho$. Ending here versus continuing is the local choice that $\rho(q) + \sum w = 1$ balances.
:::

Two structural notions round out the definition and matter for tightness below. A state is **accessible** if some non-zero-weighted path reaches it from an initial state, and **co-accessible** if some non-zero-weighted path leaves it for a final state; a **useful** state is both. **Trimming** deletes the useless states, which changes no string's weight but can drop the per-state sums below one, giving a **substochastic** automaton (the inequality $\rho(q) + \sum w \le 1$ in place of equality).

## Two roads to a distribution

Given a WFSA there are two ways to read string weights as probabilities, and they differ in exactly the way local and global normalization differ on the [[language-modeling|language-modeling]] page.

In a **PFSA** the stringsum is already a probability, $p_{\mathcal{A}}(\mathbf{y}) = \mathcal{A}(\mathbf{y})$, with no division. This is attractive, no infinite normalizer to compute, but it inherits the local-normalization catch: the string probabilities need not sum to one over $\Sigma^*$. A PFSA might not be tight.

In a **general normalizable WFSA** the stringsum is turned into a probability by dividing out the allsum,

$$
p_{\mathcal{A}}(\mathbf{y}) = \frac{\mathcal{A}(\mathbf{y})}{Z(\mathcal{A})} ,
$$

the global-normalization move. This is always a genuine distribution, and the language model it induces, $p_{\mathrm{LM}_{\mathcal{A}}} = p_{\mathcal{A}}$, is **always tight**, precisely because the normalizer sums to one by construction.

These two roads meet. Any normalizable non-negative WFSA can be reweighted into a tight PFSA defining the same distribution, by an operation called **weight pushing** that redistributes each state's contribution to the allsum along its outgoing transitions. So normalizable WFSAs with non-negative weights and tight PFSAs are **equally expressive**: the globally normalized machine and its locally normalized twin describe the same weighted language. This is the finite-state face of the general fact that every language model can be locally normalized.

Finally, the globally normalized WFSA is a genuine [[language-modeling|energy-based model]]: setting the energy to $\hat p_{\mathrm{GN}}(\mathbf{y}) = -\log \mathcal{A}(\mathbf{y})$ and exponentiating recovers exactly $\mathcal{A}(\mathbf{y}) / Z(\mathcal{A})$, tying the automaton back to the globally normalized formulation.

## Tightness of finite-state models

A normalizable globally normalized WFSA is tight for free, as just noted. The interesting question is when a locally normalized finite-state model, a PFSA, is tight, and here the answer is clean and structural.

:::note Tightness condition
A PFSA is tight if and only if **every accessible state is co-accessible**.
:::

The intuition is a [[markov-chains|Markov chain]] argument. Restrict attention to the accessible states, since the rest carry no probability. Ending the string, EOS, is an absorbing state that every co-accessible state can reach. If every accessible state is also co-accessible, then EOS is the *unique* absorbing state reachable from everywhere, and a standard result on absorbing chains says the process reaches it with probability one: the model terminates almost surely, so it is tight. Conversely, an accessible state that could not reach EOS would trap a positive share of the mass forever, breaking tightness. The condition is exactly "no accessible dead ends".

For the trimmed, substochastic view there is a matrix statement to match the allsum formula. With $\mathbf{T}'$ the transition matrix of a trimmed substochastic automaton, its spectral radius is below one, so $\mathbf{I} - \mathbf{T}'$ is invertible and the total mass on finite strings is

$$
p(\mathbf{y} \in \Sigma^*) = \boldsymbol{\lambda}'^{\top} (\mathbf{I} - \mathbf{T}')^{-1} \boldsymbol{\rho}' \le 1 ,
$$

the same $(\mathbf{I} - \mathbf{T})^{-1}$ that computed the allsum, now measuring how much probability actually terminates.

## n-grams are finite-state, and subregular

The [[n-gram-models|n-gram model]] is usually taught on its own, but it is just a finite-state model with a particularly rigid state set. The **n-gram assumption** is the $(n-1)$-order [[markov-chains|Markov assumption]]: the next symbol depends only on the previous $n-1$,

$$
p_{\mathrm{SM}}(y_t \mid \mathbf{y}_{<t}) = p_{\mathrm{SM}}\big(y_t \mid y_{t-n+1}, \dots, y_{t-1}\big) .
$$

Finitely many histories means finitely many contexts, which is exactly the finite-state property. The automaton writes itself: its **states are the length-$(n-1)$ histories** (padded with $\mathrm{BOS}$ at the start), a transition from history $\mathbf{h}$ on symbol $y$ carries weight $p_{\mathrm{SM}}(y \mid \mathbf{h})$ and lands on the updated history, and the **final weight** of a state is $\rho(\mathbf{h}) = p_{\mathrm{SM}}(\mathrm{EOS} \mid \mathbf{h})$, the EOS-as-$\rho$ correspondence again. Every n-gram model is thus a PFSA (a substochastic one after trimming), so all the finite-state results above apply to it unchanged.

n-grams do not even need the full power of a finite-state machine. Their membership decisions depend only on which blocks of symbols occur consecutively, so they sit at the very bottom of the **subregular** hierarchy, in the **strictly local** languages, one rung above the finite languages.

![Nested rounded rectangles showing containment: the regular languages, equal to those recognizable by a weighted finite-state automaton, contain the subregular languages, which contain the strictly local languages produced by the n-gram assumption, which contain the finite languages.|480](../../../../assets/finite-state-language-models/subregular-hierarchy.svg)

The neural n-gram of Bengio (the encoding function that replaces the count table with a small network, §4.1.6 of the source) is still an n-gram, hence still a WFSA, only with its transition weights produced by a differentiable scorer rather than looked up. Its architecture and the maximum-likelihood counting solution live on [[n-gram-models]].

## Relationships at a glance

The properties above, and the general ones they specialize, are worth having in one place.

:::note Key relationships
**General ([[language-modeling]]).**

- **R1.** Every language model can be locally normalized.
- **R2.** Every *normalizable* globally normalized model is a language model, and is tight for free.
- **R3.** A locally normalized model is a language model if and only if it is tight.

**Finite-state (this page).**

- **F1.** Normalizable WFSAs with non-negative weights and tight PFSAs are equally expressive (weight pushing).
- **F2.** The language model induced by a WFSA through global normalization is always tight.
- **F3.** A PFSA is tight if and only if every accessible state is co-accessible.
- **F4.** Every n-gram model is a PFSA, so n-gram = finite-state.
- **F5.** strictly local $\subset$ subregular $\subset$ regular, where the regular languages are exactly those a WFSA can recognize.
:::
