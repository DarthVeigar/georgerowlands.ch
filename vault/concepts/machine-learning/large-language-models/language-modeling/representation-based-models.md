---
title: Representation-based models
type: concept
created: 2026-07-16
updated: 2026-07-16
tags: [architecture, generative, theory, embeddings]
status: draft
sources: ["src:1341aa5515", "src:57883b56fe"]
---

# Representation-based models

[[language-modeling]] says what a sequence model has to be: a normalized distribution over the next symbol at every prefix. It does not say how to build one. Between "a distribution for every prefix" and an actual program there is a gap, and there are infinitely many prefixes to supply a distribution for.

Almost every modern language model closes that gap the same way. Represent the next symbol and the context as vectors, score them against each other by how *compatible* they are, and squash the resulting scores onto the probability simplex. Call this the **representation-based** framework. Its shape is worth naming because it is nearly universal: [[n-gram-models|n-gram models]], RNNs, and Transformers are all instances of it, and they differ in exactly one slot.

$$
\underbrace{\mathbf{y}_{<t} \longmapsto \mathrm{enc}(\mathbf{y}_{<t})}_{\text{represent}}
\quad
\underbrace{\longmapsto \mathbf{W}_u \mathrm{enc}(\mathbf{y}_{<t})}_{\text{compare}}
\quad
\underbrace{\longmapsto p_{\mathrm{SM}}(\cdot \mid \mathbf{y}_{<t})}_{\text{project}}
$$

[[language-modeling#the-output-layer|The output layer]] already gave this chain mechanically: a hidden vector, an unembedding matrix, a softmax. This page says what each step *means*, which turns out to explain why the pieces are the shape they are, and what freedom is left in each.

![The three steps. The context string is turned into a single vector by the encoding function enc, the one slot that architectures fill differently. That vector is compared by inner product against one row per symbol of the unembedding matrix, giving one score per symbol. A projection function then maps the scores onto the probability simplex.|860](../../../../assets/representation-based-models/represent-compare-project.svg)

## Probability from similarity

Start from the intuition. Given the context

> Papa eats caviar with a ___

we want *spoon* to be likelier than *fork*, and *fork* likelier than *pencil*. Eating caviar with a fork is odd but possible. Eating it with a pencil is not.

So the next-symbol distribution should track how well a symbol *fits* its context. If we can place symbols and contexts in the same space and measure how close they are, we get the ordering for free. Notice what this also commits us to: *spoon* and *fork* must end up near each other, and both far from *pencil*. Fitting the same contexts is what makes two symbols similar.

That is the whole idea. The rest is making "same space" and "how close" precise.

:::note The good representation principle
The source states this as a principle, and it is worth stating: how well a machine learning model works depends in large part on the representation chosen for the objects being modelled. For language modelling the two choices are the representation of the symbols in $\Sigma_{\mathrm{EOS}}$ and the representation of the contexts in $\Sigma^*$. Everything downstream is fixed once those are made. See [[representation-learning]].
:::

## Where the representations live

"Same space" means a **Hilbert space**, and it is worth seeing why each requirement is added rather than taking the term on faith. Three rungs:

- A **vector space** lets you add representations and scale them, so a representation can be written in terms of basis vectors. It gives you somewhere to put things, and nothing else. In particular it gives no notion of *similar*.
- An **inner product space** adds a map $\langle \cdot, \cdot \rangle$ that eats two vectors and returns a scalar. This is what buys similarity, and with it a norm $\lVert \mathbf{v} \rVert = \sqrt{\langle \mathbf{v}, \mathbf{v} \rangle}$, hence lengths and angles.
- A **Hilbert space** is an inner product space that is **complete**: every sequence whose elements get arbitrarily close to each other converges to a limit *that is still in the space*. No holes.

In practice the space is always $\mathbb{R}^d$, which is a Hilbert space, so the distinction never bites in code. It bites in theory, and there is a clean example of how.

:::example Why completeness is not pedantry
An [[recurrent-neural-networks|RNN]] builds its context representation by folding one symbol in at a time, $\mathrm{enc}(\mathbf{y}_{<t}) = f\big(\mathrm{enc}(\mathbf{y}_{<t-1}),\, y_t\big)$. Take a one-dimensional version of exactly that shape, writing $h_t$ for the scalar it carries along, with $h_0 = 2$:

$$
h_t = \frac{1}{2}h_{t-1} + \frac{1}{h_{t-1}}
$$

Suppose we had chosen $\mathbb{Q}$ as the representation space. Every $h_t$ is rational, since rationals are closed under the arithmetic involved, so the recursion never leaves $\mathbb{Q}$ and the choice looks safe. But this is Newton's method applied to $x^2 - 2$, so the sequence converges to $\sqrt{2}$, which is not rational. The representations approach a limit that does not exist in the space they live in.

That is what incompleteness means, and it matters here for a specific reason: language models must handle arbitrarily long contexts, so the representation of a growing context is exactly the kind of infinite sequence that can converge. Completeness is what guarantees the thing it converges to is a representation at all.
:::

## Representing symbols

The alphabet is finite, so a representation function for symbols can be a lookup table: one row per symbol. That table is a matrix, and it is the same $\mathbf{W}_u \in \mathbb{R}^{|\Sigma_{\mathrm{EOS}}| \times d}$ that [[language-modeling#the-output-layer|the output layer]] calls the unembedding matrix. Write $\mathbf{w}_a = (\mathbf{W}_u)_{a,:}$ for the row of symbol $a$, its **representation**, or **embedding** (see [[word-embeddings]]).

The obvious alternative shows why the lookup table has to be *learned*. A **one-hot encoding** assigns symbol $a$ the basis vector $\mathbf{d}_a$, a vector of zeros with a single one at $a$'s index. It is a perfectly good representation function, and useless for our purpose:

$$
\frac{\langle \mathbf{d}_a, \mathbf{d}_b \rangle}{\lVert \mathbf{d}_a \rVert \lVert \mathbf{d}_b \rVert}
=
\begin{cases}
1 & a = b \\
0 & a \neq b
\end{cases}
$$

Every distinct pair of symbols is exactly as similar as every other distinct pair, which is to say not at all. *spoon* is as far from *fork* as it is from *pencil*. The encoding is also $|\Sigma_{\mathrm{EOS}}|$-dimensional and almost entirely zeros. So one-hot vectors carry identity and nothing more, which is precisely the structure we needed and did not get. Making the rows free parameters instead, and fitting them, is what lets similarity mean something.

## Representing contexts

Contexts are the other half, and they are harder for a structural reason: there are infinitely many of them. $\Sigma^*$ is countably infinite, so no lookup table is possible. The context representation has to be a *function* that computes:

$$
\mathrm{enc} : \Sigma^*_{\mathrm{EOS}} \to \mathbb{R}^d
$$

This is the slot referred to at the top, and it is where essentially all the interesting differences between language models live. The framework says nothing about what $\mathrm{enc}$ is. An n-gram model throws away all but the last few symbols. An [[recurrent-neural-networks|RNN]] folds the context in one symbol at a time. A [[transformer]] attends over all of it at once. Every one of them is producing a vector in $\mathbb{R}^d$ that stands in for the entire prefix, and then doing the identical thing with it.

The name is chosen to keep that generality visible. [[language-modeling#the-output-layer|The output layer]] calls this vector $\mathbf{h}_t$, the hidden state, which is the right word *there* because that section is about neural models specifically. It would be the wrong word here: an n-gram model has no hidden state, yet it fills this slot perfectly well. $\mathrm{enc}$ names the job rather than one way of doing it.

Treat $\mathrm{enc}$ as a black box for now. That it *can* be treated as a black box is the point of the framework.

## Compatibility is an inner product

With both halves in the same space, similarity is the inner product. The geometric reading comes from *defining* the cosine of the angle between two representations as

$$
\cos\theta \coloneqq \frac{\langle \mathbf{u}, \mathbf{v} \rangle}{\lVert \mathbf{u} \rVert \lVert \mathbf{v} \rVert},
$$

which the Cauchy-Schwarz inequality confines to $[-1, 1]$, exactly as a cosine should be. This is the **cosine similarity** used throughout NLP. What the model actually uses is the *unnormalized* version, the bare inner product $\langle \mathbf{w}_a, \mathrm{enc}(\mathbf{y}_{<t}) \rangle$, which keeps the magnitudes rather than dividing them out.

Doing that for every symbol at once is a matrix-vector product:

$$
\mathbf{W}_u \mathrm{enc}(\mathbf{y}_{<t}) \in \mathbb{R}^{|\Sigma_{\mathrm{EOS}}|}
$$

Entry $a$ of this vector is the compatibility of symbol $a$ with the context. So the unembedding multiply, which looks like a mechanical resizing step from $d$ up to vocabulary size, is really $|\Sigma_{\mathrm{EOS}}|$ similarity measurements performed in parallel. These entries are the **scores**, or [[logits]].

## Projecting onto the simplex

Scores are not probabilities. An inner product can be negative, and there is no reason the entries should sum to one. We need to move the score vector onto the [[language-modeling#the-next-token-simplex|probability simplex]] $\Delta(\Sigma_{\mathrm{EOS}})$, and we would like to do so without destroying the compatibility ordering the scores encode.

A **projection function** is any map that does this:

$$
f : \mathbb{R}^{|\Sigma_{\mathrm{EOS}}|} \to \Delta(\Sigma_{\mathrm{EOS}})
$$

Naming it is the useful move, because it reveals that the softmax is a *choice*, not a law. Two requirements narrow the field: the output must be positive everywhere (all simplex points are), and it should be monotonic (or the ordering is lost). Basing the map on $\exp$ satisfies both, and renormalizing fixes the sum. That is the softmax, and it is worth noticing that we did not derive it so much as fall into it.

### The softmax and its temperature

$$
\mathrm{softmax}_\tau(\mathbf{x})_i
\coloneqq
\frac{\exp\!\left[x_i / \tau\right]}{\sum_{j} \exp\!\left[x_j / \tau\right]}
$$

The **temperature** $\tau > 0$ scales the scores before exponentiating. It is not a modern trick: the softmax is the Boltzmann distribution from 1860s statistical mechanics, where $\tau$ was an actual temperature controlling how random the system is. Usually $\tau = 1$, and it matters mainly when sampling (see [[sampling-adapters]]).

The two limits are the ones you would hope for:

$$
\lim_{\tau \to \infty} \mathrm{softmax}_\tau(\mathbf{x}) = \frac{1}{|\Sigma_{\mathrm{EOS}}|}\mathbf{1},
\qquad
\lim_{\tau \to 0^+} \mathrm{softmax}_\tau(\mathbf{x}) = \mathbf{d}_{\arg\max(\mathbf{x})}
$$

Hot means uniform, cold means all mass on the winner. The second limit is the reason the name is a slight misnomer: what it approaches is $\arg\max$, not $\max$, so *softargmax* would have been the honest name.

![Four scores fed through the softmax across a range of temperatures. As the temperature falls the distribution collapses onto the single highest-scoring symbol; as it rises the four probabilities converge on a uniform one quarter each.|760](../../../../assets/representation-based-models/softmax-temperature.png)

:::proof The cold limit
Take $\mathbf{x} = [x_1, x_2]^\top$ with $x_1 > x_2$, and divide through by the winning term:

$$
\mathrm{softmax}_\tau(\mathbf{x})_1
=
\frac{e^{x_1/\tau}}{e^{x_1/\tau} + e^{x_2/\tau}}
=
\frac{1}{1 + e^{(x_2 - x_1)/\tau}}
$$

Since $x_2 - x_1 < 0$, the exponent $(x_2-x_1)/\tau \to -\infty$ as $\tau \to 0^+$, so the exponential vanishes and the whole thing goes to $1$. The loser gets $0$. If instead $x_1 = x_2$ the exponent is $0$ regardless of $\tau$ and both get $\tfrac12$, which is why ties split rather than break. The same computation runs for any $d$, dividing by the largest term throughout.

For the hot limit, $(x_2 - x_1)/\tau \to 0$ instead, so every ratio tends to $1$ and all coordinates come out equal.
:::

### What the softmax is actually optimizing

The limits above look like two separate facts. They are not: both fall out of a single characterization that is the most illuminating thing on this page.

$$
\mathrm{softmax}_\tau(\mathbf{x})
=
\underset{\mathbf{p} \in \Delta}{\arg\max}
\ \Big(
\underbrace{\mathbf{p}^\top \mathbf{x}}_{\text{agree with the scores}}
+
\underbrace{\tau H(\mathbf{p})}_{\text{stay uncertain}}
\Big)
$$

where $H$ is the [[entropy]]. The softmax is not merely *a* way to normalize. It is the exact solution to an optimization problem: among all distributions on the simplex, pick the one that best agrees with the scores, penalized for being too confident. The temperature is the exchange rate between the two terms.

Read the limits off it directly. At $\tau \to 0^+$ the entropy term is switched off, so the problem becomes "put all mass wherever $\mathbf{x}$ is largest", which is $\arg\max$. At $\tau \to \infty$ the entropy term swamps the scores, so the problem becomes "maximize entropy", whose answer is the uniform distribution. Neither limit needs its own argument.

:::proof The variational characterization
Maximize $\mathbf{p}^\top\mathbf{x} + \tau H(\mathbf{p})$ subject to $\sum_i p_i = 1$. The Lagrangian is

$$
\Lambda = \sum_i p_i x_i - \tau \sum_i p_i \log p_i + \lambda\Big(\sum_i p_i - 1\Big)
$$

Differentiating in $p_i$ and setting to zero,

$$
\frac{\partial \Lambda}{\partial p_i} = x_i - \tau(\log p_i + 1) + \lambda = 0
\quad\Longrightarrow\quad
\log p_i = \frac{x_i + \lambda - \tau}{\tau}
$$

so $p_i \propto \exp[x_i/\tau]$, since every term except $x_i/\tau$ is the same for all $i$ and therefore absorbed by normalization. Imposing $\sum_i p_i = 1$ fixes the constant and gives exactly the softmax. The nonnegativity constraint never has to be imposed: the exponential enforces it for free, which is also why the softmax can never output a hard zero.
:::

That last observation has teeth. Because $\mathrm{softmax}(\mathbf{x})_i = 0$ requires $x_i = -\infty$, a softmax model assigns strictly positive probability to *every* symbol at *every* step, and so to every string in $\Sigma^*$. It cannot rule anything out, however absurd. That is sometimes a feature and sometimes the reason generated text can wander into gibberish.

### Other projections are possible

Since the softmax is a choice, what else is on the menu? The **sparsemax** takes the phrase "project onto the simplex" literally and uses the Euclidean projection:

$$
\mathrm{sparsemax}(\mathbf{x}) \coloneqq \underset{\mathbf{p}\in\Delta}{\arg\min}\ \lVert \mathbf{p} - \mathbf{x}\rVert_2^2
$$

Find the closest point of the simplex to the score vector. Because the simplex has boundaries and corners, the closest point often lies *on* one, so unlike the softmax the sparsemax outputs genuine zeros and can rule symbols out entirely.

Both are instances of one family. Any convex $\Omega$ gives a projection

$$
f_\Omega(\mathbf{x}) = \underset{\mathbf{p}\in\Delta}{\arg\max}\ \big(\mathbf{p}^\top\mathbf{x} - \Omega(\mathbf{p})\big)
$$

and the two above are just two choices of regularizer: $\Omega(\mathbf{p}) = -\tau H(\mathbf{p})$ recovers the softmax, and $\Omega(\mathbf{p}) = \tfrac12\lVert\mathbf{p}\rVert_2^2$ recovers the sparsemax. Read $\mathbf{p}^\top\mathbf{x}$ as "suitability" and $\Omega$ as a brake on overconfidence, and the family is a single idea with a dial.

So why is the softmax everywhere? Not because it is uniquely principled. It has a closed form, which most choices of $\Omega$ do not, and it is differentiable everywhere, which the sparsemax is not. The sparsemax needs its gradient supplied by hand rather than falling out of autodiff. Convenience, not depth, decides this one.

## The model

Assembling the three steps gives the definition:

$$
p_{\mathrm{SM}}(y_t \mid \mathbf{y}_{<t})
\coloneqq
\Big[f\big(\mathbf{W}_u\,\mathrm{enc}(\mathbf{y}_{<t})\big)\Big]_{y_t},
\qquad
f = \mathrm{softmax} \text{ unless stated otherwise}
$$

and the string probability is the locally normalized product from [[language-modeling]],

$$
p_{\mathrm{LN}}(\mathbf{y})
=
p_{\mathrm{SM}}(\mathrm{EOS}\mid\mathbf{y})
\prod_{t=1}^{n} p_{\mathrm{SM}}(y_t \mid \mathbf{y}_{<t}).
$$

A bias term $\mathbf{b}_u$ can be added before projecting, as [[language-modeling#the-output-layer|the output layer]] does. It costs nothing to leave out of the theory: append a constant $1$ to $\mathrm{enc}$ and a column to $\mathbf{W}_u$, and the bias is absorbed into the encoding function. So the two-slot form above is fully general.

All the modelling effort therefore concentrates in $\mathbf{W}_u$ and $\mathrm{enc}$. The rest of an architecture's design is decoration on top of a fixed skeleton.

## When is a softmax model tight?

The framework buys a result that the general theory in [[tightness]] cannot state, because it is about *this* parameterization: a geometric, checkable condition for tightness.

Let $s$ be the largest distance from any symbol's representation to $\mathrm{EOS}$'s, and $z_{\max}(t)$ the largest context-representation norm over contexts of length $t$:

$$
s \coloneqq \sup_{a\in\Sigma}\lVert \mathbf{w}_a - \mathbf{w}_{\mathrm{EOS}} \rVert_2,
\qquad
z_{\max}(t) \coloneqq \max_{\mathbf{y}\in\Sigma^t}\lVert \mathrm{enc}(\mathbf{y}) \rVert_2
$$

If $s\,z_{\max}(t) \le \log t$ for all large enough $t$, the model is tight ([Du et al. 2023](https://arxiv.org/abs/2212.10502)).

Read the condition before the proof. Tightness fails when $\mathrm{EOS}$ becomes hopelessly *outcompeted* by the ordinary symbols, and the two factors are the two ways that can happen. Either the ordinary symbols sit far from $\mathrm{EOS}$ in representation space (large $s$), or the context representations grow long, which amplifies every score gap (large $z_{\max}$). Since $\log t$ grows, the model is allowed to become more confident as it goes, just not too fast.

:::proof Where the condition comes from
Divide the softmax through by the $\mathrm{EOS}$ term, which turns the absolute scores into gaps relative to $\mathrm{EOS}$ and makes the $a = \mathrm{EOS}$ term equal to $1$:

$$
p_{\mathrm{SM}}(\mathrm{EOS}\mid\mathbf{y})
=
\frac{\exp\left[\langle \mathbf{w}_{\mathrm{EOS}}, \mathrm{enc}(\mathbf{y})\rangle\right]}{\sum_{a\in\Sigma_{\mathrm{EOS}}}\exp\left[\langle \mathbf{w}_a, \mathrm{enc}(\mathbf{y})\rangle\right]}
=
\frac{1}{1 + \sum_{a\in\Sigma}\exp\left[\langle \mathbf{w}_a - \mathbf{w}_{\mathrm{EOS}},\, \mathrm{enc}(\mathbf{y})\rangle\right]}
$$

Now bound the gaps. By Cauchy-Schwarz each exponent is at most $\lVert\mathbf{w}_a - \mathbf{w}_{\mathrm{EOS}}\rVert_2\lVert\mathrm{enc}(\mathbf{y})\rVert_2 \le s\,z_{\max}(t)$, and there are $|\Sigma|$ of them, so

$$
p_{\mathrm{SM}}(\mathrm{EOS}\mid\mathbf{y})
\ \ge\
\frac{1}{1 + |\Sigma|\exp\left[s\,z_{\max}(t)\right]}
$$

This is a floor that depends only on the length $t$, which is exactly the shape [[tightness#the-condition-you-can-actually-check|the divergent-lower-bound condition]] asks for. Impose $s\,z_{\max}(t) \le \log t$, so that $\exp[s\,z_{\max}(t)] \le t$:

$$
p_{\mathrm{SM}}(\mathrm{EOS}\mid\mathbf{y}) \ \ge\ \frac{1}{1 + |\Sigma|\,t}
$$

and $\sum_t \frac{1}{1+|\Sigma|t}$ diverges, by comparison with the harmonic series. The exits add up, so the model is tight.
:::

The practical corollary is the reason nobody worries about this day to day. If $\lVert\mathrm{enc}(\mathbf{y})\rVert$ is bounded uniformly, then $z_{\max}$ is a constant, $s z_{\max} \le \log t$ holds for all large $t$ automatically, and the model is tight ([Welleck et al. 2020](https://aclanthology.org/2020.acl-main.428/)). Most architectures bound their encodings through their activation functions, so most models are tight by construction. It also says where to look when one is not: an unbounded, growing context representation.

## What the framework leaves open

Fixing this skeleton reduces language modelling to two questions, and the rest of the subject is answers to them. What should $\mathbf{W}_u$ be, which is [[word-embeddings]] and [[tokenization]]. And what should $\mathrm{enc}$ be, which is [[recurrent-neural-networks]], [[long-short-term-memory]], [[transformer]], and everything built on [[attention]]. When a new architecture appears, the useful first question is which slot it is changing. Usually it is $\mathrm{enc}$, and usually nothing else moves at all.
