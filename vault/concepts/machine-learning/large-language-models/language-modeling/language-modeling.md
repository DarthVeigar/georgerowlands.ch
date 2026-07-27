---
title: Language modeling
type: concept
created: 2026-06-19
updated: 2026-07-23
tags: [generative, training, transformer, theory]
status: draft
sources: ["[[gpt2-2019]]", "src:d124aefb6f", "src:82e4796082", "src:14566a02bb", "src:c60e7e643b", "src:f3b866e25b", "src:2760f6c54a", "src:851bfe2049", "src:3e0ad312ac", "src:1341aa5515", "src:57883b56fe", "src:914e62e397", "[[neural-text-degeneration-2020]]"]
---

# Language modeling

Language modeling is the problem of putting a probability distribution over text: which strings are plausible at all, and which token should come next given everything written so far. The payoff of solving it is leverage. One model of next-token probabilities can be sampled to generate text, scored to rank translations or search results, and pretrained once on raw text to transfer to almost any language task, which is why this single construction sits under autocomplete, machine translation, and every modern chat assistant. What follows builds that construction carefully, because its foundations hide real subtleties: a model can look perfectly normalized at every step and still fail to be a probability distribution at all.

## Sequence models and language models

Let $\Sigma$ be a finite **vocabulary** of ordinary tokens, what [[formal-languages|formal language theory]] calls an alphabet. The set $\Sigma^*$, its Kleene closure, contains every finite token string, including the empty string $\epsilon$. Write one string as

$$
\mathbf{y} = (y_1, \dots, y_n) \in \Sigma^*,
$$

where $n = |\mathbf{y}|$ and $\mathbf{y}_{<t} = (y_1, \dots, y_{t-1})$ is the prefix before position $t$. A [[tokenization|tokenizer]] chooses the vocabulary and maps raw text to these strings. The empty prefix is $\epsilon$ itself. Implementations often realize it by feeding a special BOS token, but that is an implementation device, and no such symbol appears in the theory.

What one symbol of $\Sigma$ *is* deliberately stays open: it may be a single character, a [[byte-pair-encoding|subword]], or a whole word. Everything below depends only on $\Sigma$ being finite, so the same definitions hold at any of those levels. That freedom is why the tokenization page keeps a separate symbol for the character alphabet: it is the one page that has to look at both levels at once, and there $\Sigma$ means characters while the vocabulary defined here is written $\Delta$.

Add a special stopping symbol that is not an ordinary token,

$$
\Sigma_{\mathrm{EOS}} = \Sigma \cup \{\mathrm{EOS}\}.
$$

A **sequence model** is a function from a prefix to a probability distribution over the next symbol:

$$
p_{\mathrm{SM}}: \Sigma^* \to \Delta(\Sigma_{\mathrm{EOS}}).
$$

Equivalently, for every prefix $\mathbf{y}_{<t}$,

$$
p_{\mathrm{SM}}(a \mid \mathbf{y}_{<t}) \ge 0,
\qquad
\sum_{a \in \Sigma_{\mathrm{EOS}}}
p_{\mathrm{SM}}(a \mid \mathbf{y}_{<t}) = 1.
$$

The sequence model answers a local question: given this prefix, what can come next? It does not directly assign a probability to a complete finite string.

A **language model** is a probability distribution over complete finite strings:

$$
p_{\mathrm{LM}}: \Sigma^* \to [0,1],
\qquad
\sum_{\mathbf{y} \in \Sigma^*} p_{\mathrm{LM}}(\mathbf{y}) = 1.
$$

The language model answers a global question: how much probability does each complete string receive? In casual usage, people often call the neural sequence model itself a language model. The distinction matters because normalized next-token predictions do not automatically form a normalized distribution over finite strings.

Nothing in the definition says a language model must be built from next-token predictions at all. Any valid distribution over $\Sigma^*$ qualifies, however it is specified.

:::example A language model defined directly
Let $\Sigma = \{a\}$, so the finite strings are $\epsilon, a, aa, \ldots$, and define

$$
p_{\mathrm{LM}}\left(a^n\right) \coloneqq 2^{-(n+1)},
\qquad
n \ge 0,
$$

where $a^0 = \epsilon$. Every value is nonnegative, and the geometric series sums to one:

$$
\sum_{\mathbf{y}\in\Sigma^*} p_{\mathrm{LM}}(\mathbf{y})
=
\sum_{n=0}^{\infty} 2^{-(n+1)}
=
\frac{1}{2}\cdot\frac{1}{1-\frac{1}{2}}
= 1 .
$$

So $p_{\mathrm{LM}}$ is a language model, written down whole with no next-token machinery involved.
:::

Pairing each string with its probability gives the model's **weighted language**, $L(p_{\mathrm{LM}}) = \{(\mathbf{y},\, p_{\mathrm{LM}}(\mathbf{y})) : \mathbf{y}\in\Sigma^*\}$, the language-model analogue of a formal language: where a formal language says which strings are in and out, a weighted language grades every string by its probability.

### The next-token simplex

The set of possible next-token distributions is the **probability simplex**

$$
\Delta(\Sigma_{\mathrm{EOS}})
=
\left\{
\mathbf{r} \in \mathbb{R}^{|\Sigma_{\mathrm{EOS}}|}
:
 r_a \ge 0,
\ \sum_{a \in \Sigma_{\mathrm{EOS}}} r_a = 1
\right\}.
$$

With three possible next symbols, say $\{a,b,\mathrm{EOS}\}$, this simplex is a triangle. Each corner is a one-hot distribution that puts all probability on one symbol. An edge assigns zero probability to one symbol. An interior point assigns positive probability to all three.

![The probability simplex for three possible next symbols. Its vertices are the one-hot distributions for a, b, and EOS, while an interior point assigns positive probability to all three.|620](../../../../assets/language-modeling/next-token-simplex.svg)

A sequence model emits one point in this simplex for every prefix.

## Global and local normalization

The scores a model computes can be any real numbers, but probabilities must be nonnegative and sum to one. Normalization turns unrestricted scores into a probability distribution.

### Softmax normalization

Let $\mathcal{C}$ be a set of candidates. A **[[logits|logit]]** $z(c)\in\mathbb{R}$ is an unnormalized score for candidate $c\in\mathcal{C}$. Exponentiating it gives a positive weight,

$$
w(c)
=
\exp\!\bigl(z(c)\bigr).
$$

The exponential preserves the ranking of the logits and expresses their differences as weight ratios:

$$
\frac{w(c)}{w(c')}
=
\exp\!\bigl(z(c)-z(c')\bigr).
$$

The **partition function** is the total weight of all candidates,

$$
Z_{\mathcal{C}}
=
\sum_{c'\in\mathcal{C}}
\exp\!\bigl(z(c')\bigr).
$$

If this sum is finite, dividing every weight by the same total gives

$$
\begin{aligned}
p(c)
&=
\frac{
\exp\!\bigl(z(c)\bigr)
}{
Z_{\mathcal{C}}
} \\
&=
\left[
\mathrm{softmax}_{\mathcal{C}}(z)
\right](c).
\end{aligned}
$$

The resulting values are nonnegative and sum to one. For fixed logits, $Z_{\mathcal{C}}$ is the same denominator for every candidate, so it is a normalization constant with respect to $c$. Its value changes when the logits or model parameters change.

Global and local normalization both use this construction. They differ in which candidates are normalized together.

### Global normalization

**Global normalization** treats every complete finite string as a candidate, so $\mathcal{C}=\Sigma^*$. A complete-string scorer assigns each $\mathbf{y}\in\Sigma^*$ one logit

$$
z_{\mathrm{global}}(\mathbf{y})\in\mathbb{R}.
$$

The scorer may be a neural network that reads the complete string and returns one scalar. Computing the logit for one requested string only requires one pass through that scorer.

The global partition function is

$$
Z_{\mathrm{global}}
=
\sum_{\mathbf{y}'\in\Sigma^*}
\exp\!\bigl(z_{\mathrm{global}}(\mathbf{y}')\bigr).
$$

When $Z_{\mathrm{global}}<\infty$, the globally normalized distribution is

$$
\begin{aligned}
p_{\mathrm{GN}}(\mathbf{y})
&=
\frac{
\exp\!\bigl(z_{\mathrm{global}}(\mathbf{y})\bigr)
}{
Z_{\mathrm{global}}
} \\
&=
\left[
\mathrm{softmax}_{\Sigma^*}
\!\left(z_{\mathrm{global}}\right)
\right](\mathbf{y}).
\end{aligned}
$$

Because

$$
\sum_{\mathbf{y}\in\Sigma^*}
p_{\mathrm{GN}}(\mathbf{y})
=
1,
$$

$p_{\mathrm{GN}}$ satisfies the definition of a language model, and one may set $p_{\mathrm{LM}}=p_{\mathrm{GN}}$. This holds for *any* scorer whose partition function is finite, a property called **normalizability**, and it is the whole advantage of the global construction: normalizability is the only thing to check, and validity comes free.

Globally normalized models are also called **energy-based** models, after the analogous construction in statistical mechanics. The two differ only in a sign convention: the **energy** of a string is $\hat{p}(\mathbf{y}) = -z_{\mathrm{global}}(\mathbf{y})$, so that $p_{\mathrm{GN}}(\mathbf{y}) \propto \exp[-\hat{p}(\mathbf{y})]$ and low energy means high probability.

The difficulty is computing $Z_{\mathrm{global}}$. Even if strings were capped at length $m$, it would contain

$$
\sum_{n=0}^{m}|\Sigma|^n
$$

terms. Without a length cap, it also includes strings of every possible length. A neural scorer may therefore evaluate individual strings while the exact globally normalized distribution remains computationally inaccessible, and sampling from it is intractable for the same reason, since whole strings must be drawn at once from $\Sigma^*$. Even the prior question, whether a given scorer is normalizable at all, has no general answer: it can be characterized exactly for restricted families such as weighted finite-state automata and weighted context-free grammars, but for arbitrary scorers it is undecidable.

### Local normalization

**Local normalization** operates on one prefix at a time. For a fixed prefix $\mathbf{y}_{<t}$, the candidates are the finitely many possible next symbols in $\Sigma_{\mathrm{EOS}}$. The model computes their logits as a vector

$$
\mathbf{z}(\mathbf{y}_{<t})
\in
\mathbb{R}^{|\Sigma_{\mathrm{EOS}}|},
$$

where $z_a(\mathbf{y}_{<t})$ is the logit for next symbol $a$. The partition function for this prefix is

$$
Z_{\mathrm{local}}(\mathbf{y}_{<t})
=
\sum_{b\in\Sigma_{\mathrm{EOS}}}
\exp\!\bigl(z_b(\mathbf{y}_{<t})\bigr).
$$

Applying softmax gives the next-symbol distribution

$$
\begin{aligned}
p_{\mathrm{SM}}(a\mid\mathbf{y}_{<t})
&=
\frac{
\exp\!\bigl(z_a(\mathbf{y}_{<t})\bigr)
}{
Z_{\mathrm{local}}(\mathbf{y}_{<t})
} \\
&=
\left[
\mathrm{softmax}\!\left(
\mathbf{z}(\mathbf{y}_{<t})
\right)
\right]_a.
\end{aligned}
$$

There is a separate local partition function for every prefix, and each contains only $|\Sigma_{\mathrm{EOS}}|$ terms. It is therefore practical to compute. Repeating this operation at every prefix produces the next-symbol distributions required by the sequence model $p_{\mathrm{SM}}$.

For a complete string $\mathbf{y}=(y_1,\dots,y_n)$, the probability of emitting its tokens in order and then emitting $\mathrm{EOS}$ is

$$
p_{\mathrm{LN}}(\mathbf{y})
=
p_{\mathrm{SM}}(\mathrm{EOS}\mid\mathbf{y})
\prod_{t=1}^{n}
p_{\mathrm{SM}}(y_t\mid\mathbf{y}_{<t}).
$$

The extra $\mathrm{EOS}$ factor is what lets this be a distribution over strings of *unknown* length, and it is worth seeing why by contrast with a fixed-size object. A density over $\mathbb{R}^D$ factors by the chain rule into exactly $D$ conditionals, $p(\mathbf{x}) = \prod_{d=1}^{D} p(x_d\mid\mathbf{x}_{<d})$, with no stop symbol anywhere: the dimension $D$ is known in advance, so the number of factors is never in question. A string has no fixed length. How many factors there are is itself part of what the model decides, so "the string ends here" must be an outcome it can assign probability to, and $\mathrm{EOS}$ is that outcome: $p_{\mathrm{SM}}(\mathrm{EOS}\mid\mathbf{y})$ is the probability of stopping after $\mathbf{y}$. Without it, a string's probability would be an infinite product of continuation probabilities that need not converge to anything positive.

This also corrects a tempting but wrong intuition, that a longer string is automatically less probable. It need not be. Whether $p_{\mathrm{LN}}(\text{my name is Ryan}) > p_{\mathrm{LN}}(\text{my name is})$ is decided entirely by the stopping probabilities: if the model finds *my name is* an implausible place to stop, $p_{\mathrm{SM}}(\mathrm{EOS}\mid\text{my name is})$ is small and the shorter string keeps little mass, while continuing to *Ryan* and stopping there can carry more.

Every factor comes from a normalized next-symbol distribution. However, this alone does not guarantee that the probabilities of all finite strings sum to one. Some probability may remain on infinite sequences that never emit $\mathrm{EOS}$: these live in $\Sigma^\infty$, the set of infinite strings, which unlike $\Sigma^*$ is [[formal-languages|uncountable]]. That is what motivates the tightness condition.

:::example Reading a locally normalized model as a tree
It helps to picture the whole model as a tree rooted at the empty prefix $\epsilon$ (an implementation feeds a $\mathrm{BOS}$ token here). Each node is a context, each outgoing edge is one possible next symbol carrying its conditional probability $p_{\mathrm{SM}}(\cdot\mid\mathbf{y}_{<t})$, and the $\mathrm{EOS}$ edges are the leaves where a string ends.

Two readings fall straight out. First, the edges leaving any single node are one next-symbol distribution over $\Sigma_{\mathrm{EOS}}$, so they sum to one, at *every* node, however deep, whatever the node before it. Second, a complete string's probability is the product of the edge probabilities along its root-to-$\mathrm{EOS}$ path. A model with $p_{\mathrm{SM}}(\text{The}\mid\epsilon)=0.04$, then $p_{\mathrm{SM}}(\text{best}\mid\text{The})=0.13$, then $p_{\mathrm{SM}}(\mathrm{EOS}\mid\text{The best})=0.22$ assigns

$$
p_{\mathrm{LN}}(\text{The best}) = 0.04\cdot 0.13\cdot 0.22 = 0.001144 .
$$

This is also the sharpest way to see the local-versus-global contrast. A locally normalized model places one normalized choice at every node of the tree, cheap to compute but silent about whether the paths ever reach a leaf. A globally normalized model instead scores each *whole* root-to-leaf string at once and normalizes across all of them, which guarantees a distribution but at the cost of the intractable sum over every string.
:::

### Every language model can be locally normalized

Local normalization looks like a restriction, as though factoring a distribution into next-symbol steps could only reach some of the distributions over $\Sigma^*$. It is not. Every language model admits such a factorization, and the construction shows where the factors come from.

Define the **prefix probability** of a string as the total probability of everything that starts with it:

$$
\pi(\mathbf{y})
\coloneqq
\sum_{\mathbf{y}'\in\Sigma^*}
p_{\mathrm{LM}}(\mathbf{y}\mathbf{y}'),
\qquad
\pi(\epsilon)=1 .
$$

Splitting that sum by what comes immediately after $\mathbf{y}$ gives the identity everything else rests on. Either the string ends at $\mathbf{y}$, contributing $p_{\mathrm{LM}}(\mathbf{y})$, or it continues with some $a\in\Sigma$ and whatever follows:

$$
\pi(\mathbf{y})
=
p_{\mathrm{LM}}(\mathbf{y})
+
\sum_{a\in\Sigma}\pi(\mathbf{y}a).
$$

So for any prefix with $\pi(\mathbf{y})>0$, dividing through by $\pi(\mathbf{y})$ turns that identity into a normalized distribution over $\Sigma_{\mathrm{EOS}}$. Take it as the definition of the sequence model:

$$
p_{\mathrm{SM}}(a\mid\mathbf{y})
\coloneqq
\frac{\pi(\mathbf{y}a)}{\pi(\mathbf{y})},
\qquad
p_{\mathrm{SM}}(\mathrm{EOS}\mid\mathbf{y})
\coloneqq
\frac{p_{\mathrm{LM}}(\mathbf{y})}{\pi(\mathbf{y})}.
$$

Each is a ratio of "ways to continue like this" to "ways to get here", and the $\mathrm{EOS}$ case reads as the probability that the string is exactly $\mathbf{y}$ given that it starts with $\mathbf{y}$. Assembling these factors recovers the original distribution, because the prefix probabilities cancel in sequence:

$$
\begin{aligned}
p_{\mathrm{LN}}(\mathbf{y})
&=
\left[\prod_{t=1}^{n}
\frac{\pi(\mathbf{y}_{<t}y_t)}{\pi(\mathbf{y}_{<t})}\right]
\frac{p_{\mathrm{LM}}(\mathbf{y})}{\pi(\mathbf{y})} \\
&=
\frac{\pi(y_1)}{\pi(\epsilon)}
\frac{\pi(y_1y_2)}{\pi(y_1)}
\cdots
\frac{\pi(\mathbf{y})}{\pi(\mathbf{y}_{<n})}
\cdot
\frac{p_{\mathrm{LM}}(\mathbf{y})}{\pi(\mathbf{y})} \\
&=
\frac{\pi(\mathbf{y})}{\pi(\epsilon)}
\cdot
\frac{p_{\mathrm{LM}}(\mathbf{y})}{\pi(\mathbf{y})}
=
p_{\mathrm{LM}}(\mathbf{y}),
\end{aligned}
$$

using $\pi(\epsilon)=1$. Prefixes with $\pi(\mathbf{y})=0$ need no care: they have $p_{\mathrm{LM}}(\mathbf{y})=0$, the product is already zero by the time it reaches them, and the conditionals there may be defined arbitrarily.

### The prefix product, and a sum that is not one

That same telescoping identity, read without its final $\mathrm{EOS}$ factor, names the prefix probability directly. The bare product of continuation probabilities collapses the same way,

$$
\prod_{t=1}^{n} p_{\mathrm{SM}}(y_t\mid\mathbf{y}_{<t})
=
\prod_{t=1}^{n} \frac{\pi(\mathbf{y}_{<t}y_t)}{\pi(\mathbf{y}_{<t})}
=
\frac{\pi(\mathbf{y})}{\pi(\epsilon)}
=
\pi(\mathbf{y}),
$$

so for a tight model the product of a string's next-symbol probabilities, stopping short of $\mathrm{EOS}$, *is* its prefix probability $\pi(\mathbf{y})$: the total mass of every complete string that begins with $\mathbf{y}$.

That reading exposes something easy to get wrong. Each $\pi(\mathbf{y})$ is a genuine probability in $[0,1]$, yet they do **not** sum to one over $\Sigma^*$. Writing $\mathbf{y}\preceq\mathbf{z}$ for "$\mathbf{y}$ is a prefix of $\mathbf{z}$" and swapping the order of summation,

$$
\sum_{\mathbf{y}\in\Sigma^*}\pi(\mathbf{y})
=
\sum_{\mathbf{y}\in\Sigma^*}\ \sum_{\mathbf{z}:\,\mathbf{y}\preceq\mathbf{z}} p_{\mathrm{LM}}(\mathbf{z})
=
\sum_{\mathbf{z}\in\Sigma^*} p_{\mathrm{LM}}(\mathbf{z})\,\bigl(|\mathbf{z}|+1\bigr)
=
\mathbb{E}\big[\,|\mathbf{y}|\,\big] + 1,
$$

because each complete string $\mathbf{z}$ has exactly $|\mathbf{z}|+1$ prefixes, from $\epsilon$ up to $\mathbf{z}$ itself, so it is counted once for each of them. The total is the expected string length plus one, not one. The reason is that prefix events are **nested, not disjoint**: if $\mathbf{y}_1\preceq\mathbf{y}_2$ then "starts with $\mathbf{y}_2$" sits inside "starts with $\mathbf{y}_1$", so adding $\pi(\mathbf{y}_1)$ and $\pi(\mathbf{y}_2)$ counts their shared strings twice. Only a sum over *disjoint* events is forced to one.

:::example One distribution, three descriptions
Let $\Sigma=\{a\}$, so the finite strings are $a^n$ for $n\ge0$. The single distribution $p_{\mathrm{LM}}(a^n)=2^{-(n+1)}$ introduced at the top of the page can be written in each of the three forms this section has assembled.

**Directly.** As already checked, $p_{\mathrm{LM}}(a^n)=2^{-(n+1)}$ is nonnegative and sums to one, with no next-token machinery.

**Locally normalized.** Let the sequence model flip a fair coin at every step, continue or stop:

$$
p_{\mathrm{SM}}(a\mid a^n)=p_{\mathrm{SM}}(\mathrm{EOS}\mid a^n)=\tfrac12 .
$$

Then the whole-string product reproduces it,

$$
p_{\mathrm{LN}}(a^n)
=
p_{\mathrm{SM}}(\mathrm{EOS}\mid a^n)\prod_{t=1}^{n}p_{\mathrm{SM}}(a\mid a^{t-1})
=
\tfrac12\left(\tfrac12\right)^n
=
2^{-(n+1)} .
$$

The stopping probability is a constant $\tfrac12$ at every step, so this model terminates with probability one: it is tight, in the sense defined next.

**Globally normalized.** Give each string the energy $\hat p(a^n)=n\log 2$, so that $\exp[-\hat p(a^n)]=2^{-n}$. The normalizer is a geometric series,

$$
Z_{\mathrm{global}}=\sum_{n=0}^{\infty}2^{-n}=2 ,
$$

and dividing through recovers the same distribution, $p_{\mathrm{GN}}(a^n)=2^{-n}/2=2^{-(n+1)}$. One object, three descriptions: the direct distribution, the fair-coin sequence model, and the energy model with $Z_{\mathrm{global}}=2$ agree on every string.
:::

The picture is therefore asymmetric in an instructive way. A normalizable globally normalized model is always a language model but has an intractable normalizer. A locally normalized model has a tractable normalizer but might not be a language model. And yet every language model can be written in the local form, so nothing is lost in expressiveness by working locally. What is lost is the guarantee, and the name of the missing guarantee is tightness.

:::note The three relationships between LN, GN, and LM

- **Every language model can be locally normalized** (shown above), so the local form loses no expressiveness.
- **Every normalizable globally normalized model is a language model**, tight for free, at the price of an intractable normalizer.
- **A locally normalized model is a language model if and only if it is tight** (the condition below), so the tractable normalizer is bought back with a guarantee that must be earned.

These three become exact and checkable for the [[classical-language-models|classical model classes]], where normalizability is a spectral condition on a transition matrix and tightness is a reachability condition on the automaton or a spectral condition on a matrix of expected rule counts, and they stop being checkable at all once the model class is Turing complete.
:::

## Tightness

A locally normalized sequence model is **tight** when it stops after finitely many tokens with probability one. Equivalently,

$$
\sum_{\mathbf{y} \in \Sigma^*}
p_{\mathrm{LN}}(\mathbf{y}) = 1.
$$

Only then does the induced locally normalized model satisfy the definition of a language model. In that case, define

$$
p_{\mathrm{LM}}(\mathbf{y})
\coloneqq
p_{\mathrm{LN}}(\mathbf{y}).
$$

If the sum is smaller than one, the missing mass belongs to infinite token sequences that never emit $\mathrm{EOS}$. The local distributions remain normalized even though the induced weights over finite strings are not.

:::note "Language model" is reserved for the tight object
This settles a naming ambiguity worth stating once. By definition a language model is a distribution over $\Sigma^*$, so *every* language model is tight; the object that only *might* be one is the locally normalized $p_{\mathrm{LN}}$. Yet the literature routinely calls a non-tight $p_{\mathrm{LN}}$ a "language model" anyway. Here *tight* acts as a non-intersective adjective, the way a *fake* gun is not a gun: a non-tight language model is not, strictly, a language model. Throughout this page "language model" without qualification means the tight object, which is what lets everything below assume $p_{\mathrm{LN}} = p_{\mathrm{LM}}$.
:::

The leak is not a rounding error. It can be most of the distribution.

:::example A bigram model that leaks, and the repair that plugs it
Take $\Sigma = \{a,b\}$ and a model whose next-symbol distribution depends only on the last symbol emitted:

$$
\begin{aligned}
p_{\mathrm{SM}}(a \mid \epsilon) &= 1, \\
p_{\mathrm{SM}}(a \mid \cdots a) &= 0.7,
&
p_{\mathrm{SM}}(b \mid \cdots a) &= 0.2,
&
p_{\mathrm{SM}}(\mathrm{EOS} \mid \cdots a) &= 0.1, \\
p_{\mathrm{SM}}(b \mid \cdots b) &= 1,
&
p_{\mathrm{SM}}(a \mid \cdots b) &= 0,
&
p_{\mathrm{SM}}(\mathrm{EOS} \mid \cdots b) &= 0.
\end{aligned}
$$

![Two bigram models drawn as state machines. On the left the b state loops to itself with probability 1 and has no EOS arc, so only one third of the mass reaches a finite string. On the right the b state loops with probability 0.9 and exits to EOS with probability 0.1, and all of the mass reaches a finite string.|700](../../../../assets/language-modeling/tight-vs-non-tight-bigram.svg)

Every one of these distributions sums to one. But $b$ is a trap: once emitted, only $b$ can follow, forever. So every finite string containing $b$ has probability zero, and the only finite strings left are $a^n$ for $n \ge 1$:

$$
\sum_{\mathbf{y}\in\Sigma^*} p_{\mathrm{LN}}(\mathbf{y})
=
\sum_{n=1}^{\infty} (0.7)^{n-1} (0.1)
=
\frac{0.1}{1-0.7}
=
\frac{1}{3}.
$$

Two thirds of the probability is gone, trapped on infinite sequences that reach $b$ and then loop on it forever. The repair, drawn on the right of the figure, is to give $b$ its own exit, $p_{\mathrm{SM}}(b \mid \cdots b) = 0.9$ and $p_{\mathrm{SM}}(\mathrm{EOS} \mid \cdots b) = 0.1$. Now the finite strings are $a^n b^m$ for $n\ge1$ and $m\ge0$, and the mass that flows into $b$ escapes instead of pooling:

$$
\begin{aligned}
\sum_{\mathbf{y}\in\Sigma^*} p_{\mathrm{LN}}(\mathbf{y})
&=
\sum_{n=1}^{\infty}\Bigg[
\underbrace{(0.7)^{n-1}(0.1)}_{\text{stop after } a^n}
+
\sum_{m=1}^{\infty}
\underbrace{(0.7)^{n-1}(0.2)(0.9)^{m-1}(0.1)}_{\text{exit after } a^n b^m}
\Bigg] \\
&=
\sum_{n=1}^{\infty}(0.7)^{n-1}\big[\,0.1 + 0.2\,\big]
=
\sum_{n=1}^{\infty} 0.3\,(0.7)^{n-1}
= 1,
\end{aligned}
$$

where the inner sum over $b$-loops collapses because $0.2\cdot 0.1\sum_{m\ge1}(0.9)^{m-1} = 0.2$. Each visit to $a$ now leaks nothing: its direct exit ($0.1$) and its detour through $b$ ($0.2$) together account for all $0.3$ of the non-$a$ mass, where before only the $0.1$ escaped and the $0.2$ was trapped.
:::

### A positive exit everywhere is neither necessary nor sufficient

The natural diagnosis of that example is that $\mathrm{EOS}$ had probability zero somewhere, and that insisting on $p_{\mathrm{SM}}(\mathrm{EOS}\mid\mathbf{y}_{<t}) > 0$ at every prefix would fix it. That guess fails in both directions.

It is not **necessary**. Let the model offer $p_{\mathrm{SM}}(\mathrm{EOS}\mid\mathbf{y}_{<t}) = 0.1$ when $t$ is even and $0$ when $t$ is odd. It can only stop at even positions, so half of its prefixes refuse to stop at all, and it is still tight, because the chances it does offer keep coming and they add up.

It is not **sufficient** either, and that is the interesting half. A model can leave a strictly positive exit at every single prefix and still never stop, if the exits shrink fast enough. So tightness is not a property you can read off any one conditional. It is a property of the whole infinite collection of them.

### The exits have to add up

The right question is not "is there an exit?" but "do the exits add up?". Write $\tilde{p}_{\mathrm{EOS}}(t)$ for the **per-step exit probability**, the chance of stopping at step $t$ given that the model has not already stopped. Concretely it is the average of $p_{\mathrm{SM}}(\mathrm{EOS}\mid\mathbf{y})$ over all prefixes $\mathbf{y}$ of length $t-1$, each weighted by how likely the model was to produce it. The characterization is then an equivalence ([Du et al. 2023](https://arxiv.org/abs/2212.10502)):

$$
\text{the model is tight}
\iff
\tilde{p}_{\mathrm{EOS}}(t) = 1 \text{ for some } t
\quad\text{or}\quad
\sum_{t=1}^{\infty} \tilde{p}_{\mathrm{EOS}}(t) = \infty .
$$

The first case is trivial, since the model stops with certainty at some step and cannot run past it. The second is the substance. The probability of never stopping is $\prod_{t}\left(1 - \tilde{p}_{\mathrm{EOS}}(t)\right)$, and such a product vanishes exactly when $\sum_t \tilde{p}_{\mathrm{EOS}}(t)$ diverges. Termination is certain precisely when the per-step chances of stopping form a divergent series. Each one may be tiny. What matters is the total.

That average runs over $\Sigma^{t-1}$ and is generally intractable, so what one checks in practice is a lower bound that ignores *which* prefix the model is at and looks only at how long it is. If some function $f$ of the length alone floors the stopping probability,

$$
p_{\mathrm{SM}}(\mathrm{EOS}\mid\mathbf{y}) \ge f(t)
\quad\text{for every } \mathbf{y}\in\Sigma^{t},
$$

and $\sum_{t=1}^{\infty} f(t) = \infty$, then the model is tight. A uniform floor $p_{\mathrm{SM}}(\mathrm{EOS}\mid\mathbf{y}_{<t}) \ge \varepsilon > 0$ is the special case $f(t) = \varepsilon$, whose series diverges immediately: the chance of surviving $m$ steps is at most $(1-\varepsilon)^m$, and at $\varepsilon = 0.01$ the probability of surviving $1{,}000$ steps is already at most $0.99^{1000}\approx4.3\times10^{-5}$. Seen this way the constant floor is obviously far from necessary, since $f$ may fall to zero as long as it does so slowly.

:::example Two models that differ only in an exponent
Let $\Sigma = \{a\}$, so the only strings are $a^n$ and there is exactly one prefix of each length. The weighted average collapses, giving $\tilde{p}_{\mathrm{EOS}}(t) = p_{\mathrm{SM}}(\mathrm{EOS}\mid a^{t-1})$, and the condition can be checked by hand.

**Tight.** For every $k \ge 0$ set

$$
p_{\mathrm{SM}}(\mathrm{EOS} \mid a^k) = \frac{1}{k+2},
\qquad
p_{\mathrm{SM}}(a \mid a^k) = \frac{k+1}{k+2}.
$$

Then $\tilde{p}_{\mathrm{EOS}}(t) = \tfrac{1}{t+1}$, and $\sum_{t\ge1}\tfrac{1}{t+1}$ is the harmonic series, which diverges. Tight. Confirm it directly: the continuation probabilities telescope,

$$
\prod_{k=0}^{n-1}\frac{k+1}{k+2}
=
\frac{1}{n+1},
\qquad
p_{\mathrm{LN}}(a^n)
=
\frac{1}{(n+1)(n+2)},
$$

and so does the total,

$$
\sum_{n=0}^{\infty}\frac{1}{(n+1)(n+2)}
=
\sum_{n=0}^{\infty}\left(\frac{1}{n+1}-\frac{1}{n+2}\right)
= 1 .
$$

**Non-tight.** Square the exit probability:

$$
p_{\mathrm{SM}}(\mathrm{EOS} \mid a^k) = \frac{1}{(k+2)^2},
\qquad
p_{\mathrm{SM}}(a \mid a^k) = 1 - \frac{1}{(k+2)^2}.
$$

Now $\tilde{p}_{\mathrm{EOS}}(t) = \tfrac{1}{(t+1)^2}$ and $\sum_{t\ge1}\tfrac{1}{(t+1)^2} = \tfrac{\pi^2}{6} - 1 \approx 0.645$, which converges. Non-tight. Directly again, using $1-\tfrac{1}{m^2} = \tfrac{(m-1)(m+1)}{m^2}$ so that the product telescopes twice:

$$
\prod_{m=2}^{n+1}\left(1 - \frac{1}{m^2}\right)
=
\frac{1}{n+1}\cdot\frac{n+2}{2}
=
\frac{n+2}{2(n+1)},
$$

giving $p_{\mathrm{LN}}(a^n) = \tfrac{1}{2(n+1)(n+2)}$ and

$$
\sum_{n=0}^{\infty}\frac{1}{2(n+1)(n+2)}
=
\frac{1}{2}.
$$

Exactly half the probability sits on the single infinite sequence $a^\infty$, even though this model offers a way out at every prefix and never once sets $p_{\mathrm{SM}}(\mathrm{EOS}\mid\cdot)$ to zero. Its exits shrink quadratically, and quadratic exits do not add up. That is the cleanest statement of what tightness measures: not whether the model can stop, but whether its chances to stop accumulate.
:::

### Why tightness matters

None of this is hypothetical. Tightness is not guaranteed by training, since an RNN language model fit by gradient descent can land on parameters that are non-tight ([Chen et al. 2018](https://aclanthology.org/N18-1205/)). Nor is it automatic for the classical models, since whether an n-gram model estimated from data is tight is a question about its transition structure, of the kind the bigram example makes concrete.

The stakes are that a non-tight model quietly breaks what is built on top of it. Perplexity compares against a distribution that does not sum to one. Sampling has positive probability of never returning. Any claim that the model assigns probability $p$ to a string is measured against a total that is not one. Everything below this point assumes $p_{\mathrm{LN}} = p_{\mathrm{LM}}$, and tightness is the hypothesis that earns that equality. A globally normalized model with a finite normalizer, by contrast, is a language model for free: local normalization buys a tractable normalizer at the price of exactly this guarantee.

A concrete, checkable version of the condition for softmax models appears [below](#when-is-a-softmax-model-tight), once the parameterization is on the table.

## Representation-based models

A sequence model must supply a distribution over $\Sigma_{\mathrm{EOS}}$ at every prefix, and local normalization says how to turn scores into one. Neither says where the scores come from, and that gap is wider than it looks. There are infinitely many prefixes, so there is no table to fill in: the model has to *compute* its scores, including for prefixes it has never seen.

Almost every language model ever built closes that gap the same way, in three steps. **Represent** the prefix as a vector, **compare** that vector against every symbol, and **project** the resulting scores onto the simplex:

$$
\mathbf{y}_{<t}
\xrightarrow{\ \mathrm{enc}\ }
\mathrm{enc}(\mathbf{y}_{<t})
\xrightarrow{\ \mathbf{W}_u,\,\mathbf{b}_u\ }
\mathbf{z}_t
\xrightarrow{\ f\ }
p_{\mathrm{SM}}(\cdot\mid\mathbf{y}_{<t})
$$

![The three steps. The context string is turned into a single vector by the encoding function enc, the one slot that architectures fill differently. That vector is compared by inner product against one row per symbol of the unembedding matrix, giving one score per symbol. A projection function then maps the scores onto the probability simplex.|860](../../../../assets/language-modeling/represent-compare-project.svg)

Only three objects appear: the **encoding function** $\mathrm{enc}$, the **unembedding matrix** $\mathbf{W}_u$ with its bias $\mathbf{b}_u$, and the **projection function** $f$. [[n-gram-models|n-gram models]], recurrent networks and Transformers are all instances of this one chain, and they differ in essentially a single slot, $\mathrm{enc}$. What follows reads each step for its *meaning* rather than its mechanics, which is what explains why the pieces have the shape they do and what freedom is left in each.

### Probability from similarity

Start with the intuition. Given the context

> Papa eats caviar with a ___

we want *spoon* to be likelier than *fork*, and *fork* likelier than *pencil*. Eating caviar with a fork is odd but possible. Eating it with a pencil is not.

So the next-symbol distribution should track how well a symbol *fits* its context. If we place symbols and contexts in the same space and measure how close a symbol sits to the context, the ordering comes for free. This also commits us to something: *spoon* and *fork* must end up near each other, both far from *pencil*. Fitting the same contexts is what makes two symbols similar.

That leaves two choices to make precise, how to represent the symbols in $\Sigma_{\mathrm{EOS}}$ and how to represent the contexts in $\Sigma^*$. Everything downstream is fixed once they are made, which is why so much of a model's quality is decided by them (see [[representation-learning]]).

### Representing symbols

The vocabulary is finite, so a symbol's representation can be a lookup table, one row per symbol. That table is a matrix, and it is the unembedding $\mathbf{W}_u \in \mathbb{R}^{|\Sigma_{\mathrm{EOS}}| \times d}$ of the chain above, where $d$ is the representation dimension. Write $\mathbf{w}_a = (\mathbf{W}_u)_{a,:}$ for the row of symbol $a$, its **representation**, or **embedding** (see [[word-embeddings]]).

Why the rows have to be *learned* shows up the moment we try the obvious alternative. A **one-hot encoding** gives symbol $a$ the basis vector $\mathbf{d}_a$, a vector of zeros with a single one at $a$'s index. Measuring how close two of them are with the **cosine similarity**, the inner product normalized by both lengths, shows it carries identity and nothing else:

$$
\frac{\langle \mathbf{d}_a, \mathbf{d}_b \rangle}{\lVert \mathbf{d}_a \rVert \lVert \mathbf{d}_b \rVert}
=
\begin{cases}
1 & a = b \\
0 & a \neq b
\end{cases}
$$

Every distinct pair of symbols is exactly as similar as every other distinct pair, which is to say not at all. *spoon* is as far from *fork* as it is from *pencil*, the opposite of what we need. The encoding is also $|\Sigma_{\mathrm{EOS}}|$-dimensional and almost entirely zeros, so it is as wasteful as it is uninformative. Making the rows free parameters in a chosen dimension $d$ and fitting them to text is what lets closeness mean something.

A model that also *reads* tokens keeps a second table, the input [[word-embeddings|embedding matrix]] $\mathbf{E}\in\mathbb{R}^{|\Sigma_{\mathrm{EOS}}|\times d}$, whose rows are the vectors it feeds in. $\mathbf{E}$ and $\mathbf{W}_u$ are different matrices in general, but when the vocabularies and dimensions match, **weight tying** reuses one as the other, setting $\mathbf{W}_u=\mathbf{E}$. GPT-2 uses this design. The same vector that represents a token on input then measures affinity for it on output, and the model avoids storing two large vocabulary-sized matrices.

![A token-predicting model multiplies its hidden vector by the embedding matrix to score it against every token in the vocabulary.|460](../../../../assets/language-modeling/output-projection.png)

### Representing the context

Contexts are the harder half, because they are where the no-table problem that opened this section actually bites: $\Sigma^*$ is infinite, so unlike the symbols there is no row-per-entry matrix to learn. The context representation has to be a function that *computes*,

$$
\mathrm{enc} : \Sigma^* \to \mathbb{R}^d,
$$

and this is the one slot architectures fill differently. An n-gram model throws away all but the last few symbols. A [[recurrent-neural-networks|recurrent network]] folds the context in one symbol at a time. A [[transformer]] attends over all of it at once. Each produces a vector in $\mathbb{R}^d$ that stands in for the whole prefix, and then does the identical thing with it.

In a neural model this vector is what is normally called the **hidden state**, $\mathbf{h}_t = \mathrm{enc}(\mathbf{y}_{<t})$, supplied by the recurrent state of an RNN or computed by masked self-attention in a Transformer decoder. $\mathrm{enc}$ is the more general name and the one worth using here, since an n-gram model has no hidden state and still fills the slot perfectly well. For now it can stay a black box, and that it *can* be treated as one is the point of the framework.

### Compatibility is an inner product

With symbols and contexts in the same space, the compatibility of symbol $a$ with the context is just their [[inner-product|inner product]] $\langle \mathbf{w}_a, \mathrm{enc}(\mathbf{y}_{<t}) \rangle$. It is the unnormalized cousin of the cosine similarity above, keeping the magnitudes rather than dividing them out.

Computing it for every symbol at once is a single matrix-vector product, which together with the bias produces the score vector

$$
\mathbf{z}_t
=
\mathbf{W}_u\,\mathrm{enc}(\mathbf{y}_{<t}) + \mathbf{b}_u
\in\mathbb{R}^{|\Sigma_{\mathrm{EOS}}|},
$$

whose entry $a$ is the compatibility of symbol $a$ with the context. These entries are the scores, the logits that local normalization was waiting for. Reading the step this way reframes it: what looks like a mechanical resize from $d$ up to vocabulary size is really $|\Sigma_{\mathrm{EOS}}|$ similarity measurements run in parallel, one per row of $\mathbf{W}_u$.

### Projecting onto the simplex

Scores are not probabilities. An inner product can be negative, and nothing makes the entries sum to one. A **projection function** maps the score vector onto the probability simplex $\Delta(\Sigma_{\mathrm{EOS}})$ without destroying the compatibility ordering the scores encode:

$$
f : \mathbb{R}^{|\Sigma_{\mathrm{EOS}}|} \to \Delta(\Sigma_{\mathrm{EOS}}).
$$

Naming this step is what reveals that the softmax, used earlier simply because it normalizes, is a *choice* rather than a law. Two requirements narrow the field: the output must be positive everywhere, since all simplex points are, and it must be monotonic in the scores, or the ordering is lost. Building the map on $\exp$ satisfies both, and renormalizing fixes the sum, which is how one falls into the softmax rather than deriving it.

One knob generalizes it. The **temperature** $\tau > 0$ scales the scores before exponentiating,

$$
\mathrm{softmax}_\tau(\mathbf{x})_i
\coloneqq
\frac{\exp\!\left[x_i / \tau\right]}{\sum_{j} \exp\!\left[x_j / \tau\right]},
$$

recovering the plain softmax at $\tau = 1$. This is not a modern trick: it is the Boltzmann distribution from 1860s statistical mechanics, where $\tau$ was a literal temperature controlling how random the system is. It matters mainly when sampling (see [[sampling-adapters]]), because its two limits pull in opposite directions:

$$
\lim_{\tau \to \infty} \mathrm{softmax}_\tau(\mathbf{x}) = \frac{1}{|\Sigma_{\mathrm{EOS}}|}\mathbf{1},
\qquad
\lim_{\tau \to 0^+} \mathrm{softmax}_\tau(\mathbf{x}) = \mathbf{d}_{\arg\max(\mathbf{x})}.
$$

Hot means uniform, cold puts all mass on the winner. The cold limit lands on $\arg\max$, not $\max$, which is why the name is a slight misnomer: *softargmax* would have been the honest one.

![Four scores fed through the softmax across a range of temperatures. As the temperature falls the distribution collapses onto the single highest-scoring symbol, and as it rises the four probabilities converge on a uniform one quarter each.|760](../../../../assets/language-modeling/softmax-temperature.png)

### What the softmax is actually optimizing

The two limits look like separate facts. They are not. Both fall out of a single characterization, the most illuminating thing about the softmax:

$$
\mathrm{softmax}_\tau(\mathbf{x})
=
\underset{\mathbf{p} \in \Delta}{\arg\max}
\ \Big(
\underbrace{\mathbf{p}^\top \mathbf{x}}_{\text{agree with the scores}}
+
\underbrace{\tau H(\mathbf{p})}_{\text{stay uncertain}}
\Big),
$$

where $H$ is the [[entropy]]. The softmax is not merely *a* way to normalize. It is the exact solution to an optimization problem: among all distributions on the simplex, pick the one that best agrees with the scores, penalized for being too confident. The temperature is the exchange rate between the two terms. Read the limits straight off it. At $\tau \to 0^+$ the entropy term switches off, so the problem becomes "put all mass wherever $\mathbf{x}$ is largest", which is $\arg\max$. At $\tau \to \infty$ the entropy term swamps the scores, so the answer is the uniform distribution.

:::proof The variational characterization
Maximize $\mathbf{p}^\top\mathbf{x} + \tau H(\mathbf{p})$ subject to $\sum_i p_i = 1$. The Lagrangian is

$$
\Lambda = \sum_i p_i x_i - \tau \sum_i p_i \log p_i + \lambda\Big(\sum_i p_i - 1\Big).
$$

Differentiating in $p_i$ and setting to zero,

$$
\frac{\partial \Lambda}{\partial p_i} = x_i - \tau(\log p_i + 1) + \lambda = 0
\quad\Longrightarrow\quad
\log p_i = \frac{x_i + \lambda - \tau}{\tau},
$$

so $p_i \propto \exp[x_i/\tau]$, since every term except $x_i/\tau$ is the same for all $i$ and is absorbed by normalization. Imposing $\sum_i p_i = 1$ fixes the constant and gives exactly the softmax. The nonnegativity constraint never has to be imposed: the exponential enforces it for free, which is also why the softmax can never output a hard zero.
:::

That last observation has teeth. Because $\mathrm{softmax}(\mathbf{x})_i = 0$ would require $x_i = -\infty$, a softmax model assigns strictly positive probability to *every* symbol at every step, and so to every string in $\Sigma^*$. It cannot rule anything out, however absurd. This is the mechanism behind the [mean-seeking behaviour](#cross-entropy-is-mean-seeking) of the cross-entropy objective: even where refusing to write a string off would help, the model cannot assign it an exact zero.

The same characterization also shows what else is on the menu. Swapping the entropy term for any convex regularizer $\Omega$ gives a projection $f_\Omega(\mathbf{x}) = \arg\max_{\mathbf{p}\in\Delta}\big(\mathbf{p}^\top\mathbf{x} - \Omega(\mathbf{p})\big)$, where $\Omega(\mathbf{p}) = -\tau H(\mathbf{p})$ recovers the softmax and $\Omega(\mathbf{p}) = \tfrac12\lVert\mathbf{p}\rVert_2^2$ gives the **sparsemax**, the literal Euclidean projection onto the simplex. Because the simplex has edges and corners the sparsemax often lands on one, so unlike the softmax it can output genuine zeros and rule symbols out entirely. The softmax is everywhere anyway, not because it is uniquely principled but because it is convenient: it has a closed form and is differentiable everywhere, where the sparsemax needs its gradient supplied by hand.

### The model

Assembling the three steps gives the definition,

$$
p_{\mathrm{SM}}(y_t \mid \mathbf{y}_{<t})
\coloneqq
\Big[f\big(\mathbf{W}_u\,\mathrm{enc}(\mathbf{y}_{<t})\big)\Big]_{y_t},
\qquad
f = \mathrm{softmax} \text{ unless stated otherwise},
$$

with the whole-string probability the locally normalized product from before. The bias $\mathbf{b}_u$ costs nothing to drop from the theory: append a constant $1$ to $\mathrm{enc}$ and a column to $\mathbf{W}_u$, and it is absorbed into the encoding, which is why it does not appear above. So all the modelling effort concentrates in two objects. What should $\mathbf{W}_u$ be is the subject of [[word-embeddings]] and [[tokenization]]. What should $\mathrm{enc}$ be is the subject of [[recurrent-neural-networks]], [[long-short-term-memory]], [[transformer]], and everything built on [[attention]]. When a new architecture appears, the useful first question is which slot it changes, and usually it is only $\mathrm{enc}$.

### When is a softmax model tight?

Fixing this skeleton buys a tightness result the general theory could not state, because it is about *this* parameterization: a geometric, checkable condition. Let $s$ be the largest distance from any symbol's representation to $\mathrm{EOS}$'s, and $z_{\max}(t)$ the largest context-representation norm over contexts of length $t$,

$$
s \coloneqq \sup_{a\in\Sigma}\lVert \mathbf{w}_a - \mathbf{w}_{\mathrm{EOS}} \rVert_2,
\qquad
z_{\max}(t) \coloneqq \max_{\mathbf{y}\in\Sigma^t}\lVert \mathrm{enc}(\mathbf{y}) \rVert_2.
$$

If $s\,z_{\max}(t) \le \log t$ for all large enough $t$, the model is tight ([Du et al. 2023](https://arxiv.org/abs/2212.10502)). Tightness fails when $\mathrm{EOS}$ becomes hopelessly outcompeted by the ordinary symbols, and the two factors are the two ways that can happen. Either the ordinary symbols sit far from $\mathrm{EOS}$ in representation space (large $s$), or the context representations grow long, which amplifies every score gap (large $z_{\max}$). Since $\log t$ grows, the model is allowed to become more confident as it goes, just not too fast.

The mechanism is short. Dividing the softmax through by its $\mathrm{EOS}$ term turns the absolute scores into gaps relative to $\mathrm{EOS}$, Cauchy-Schwarz bounds each gap by $s\,z_{\max}(t)$, and imposing $s\,z_{\max}(t) \le \log t$ leaves a stopping probability of at least $\tfrac{1}{1+|\Sigma|t}$. That is a floor depending on the length alone, and its series diverges, which is exactly the shape [the divergent-series condition](#the-exits-have-to-add-up) asks for.

The practical corollary is the reason nobody worries about this day to day. If $\lVert\mathrm{enc}(\mathbf{y})\rVert$ is bounded uniformly, then $z_{\max}$ is a constant, $s\,z_{\max} \le \log t$ holds for all large $t$ automatically, and the model is tight ([Welleck et al. 2020](https://aclanthology.org/2020.acl-main.428/)). Most architectures bound their encodings through their activation functions, so most models are tight by construction. It also says where to look when one is not: an unbounded, growing context representation.

## Maximum likelihood estimation

The representation-based model produces next-token probabilities, and those probabilities define a whole-string language model. The next question is how to learn its parameters from text, and maximum likelihood supplies that training objective.

Let $\mathcal{D}$ be a corpus of training strings. Assume the locally normalized sequence model is tight, so $p_{\mathrm{LN}}=p_{\mathrm{LM}}$ is a probability distribution over those strings. For every $\mathbf{y}\in\mathcal{D}$, append the stop target $y_{|\mathbf{y}|+1}=\mathrm{EOS}$.

Let $\theta$ collect every trainable parameter: those inside $\mathrm{enc}$, the unembedding $\mathbf{W}_u$, and the bias $\mathbf{b}_u$. During training, write $p_{\mathrm{SM}}(\cdot;\theta)$ and $p_{\mathrm{LN}}(\cdot;\theta)$ to make their dependence on these parameters explicit. Training does not adjust the probabilities directly. It moves $\theta$, which moves the context representations and the symbol embeddings, which moves the scores, which moves every locally normalized probability at once.

### From likelihood maximization to NLL minimization

Under the usual assumption that training strings are independent examples, the **corpus likelihood** is the product

$$
\mathcal{L}(\theta;\mathcal{D})
=
\prod_{\mathbf{y}\in\mathcal{D}}
p_{\mathrm{LN}}(\mathbf{y};\theta).
$$

Maximum likelihood estimation chooses the parameters that maximize this product:

$$
\hat{\theta}
=
\underset{\theta}{\arg\max}
\ \mathcal{L}(\theta;\mathcal{D}).
$$

The logarithm is strictly increasing, so applying it does not change the maximizing parameters. Define the **log-likelihood** as $\ell(\theta;\mathcal{D})=\log\mathcal{L}(\theta;\mathcal{D})$. The product rules for logarithms and the local factorization give

$$
\begin{aligned}
\ell(\theta;\mathcal{D})
&=
\log \mathcal{L}(\theta;\mathcal{D}) \\
&=
\log
\prod_{\mathbf{y}\in\mathcal{D}}
p_{\mathrm{LN}}(\mathbf{y};\theta) \\
&=
\sum_{\mathbf{y}\in\mathcal{D}}
\log p_{\mathrm{LN}}(\mathbf{y};\theta) \\
&=
\sum_{\mathbf{y}\in\mathcal{D}}
\log\!\left[
p_{\mathrm{SM}}(\mathrm{EOS}\mid\mathbf{y};\theta)
\prod_{t=1}^{|\mathbf{y}|}
p_{\mathrm{SM}}
(y_t\mid\mathbf{y}_{<t};\theta)
\right] \\
&=
\sum_{\mathbf{y}\in\mathcal{D}}
\sum_{t=1}^{|\mathbf{y}|+1}
\log p_{\mathrm{SM}}
(y_t\mid\mathbf{y}_{<t};\theta).
\end{aligned}
$$

The third line uses the identity that the logarithm of a product is the sum of the logarithms. The fourth line substitutes the locally normalized factorization of each complete string. The final line expands the product inside the logarithm and includes the stopping probability by using $y_{|\mathbf{y}|+1}=\mathrm{EOS}$.

To express the same objective as a minimization problem, negate the log-likelihood and define the **negative log-likelihood (NLL) loss**

$$
\begin{aligned}
L_{\mathrm{NLL}}(\mathcal{D};\theta)
&\coloneqq
-\ell(\theta;\mathcal{D}) \\
&=
-\sum_{\mathbf{y}\in\mathcal{D}}
\sum_{t=1}^{|\mathbf{y}|+1}
\log p_{\mathrm{SM}}
(y_t\mid\mathbf{y}_{<t};\theta).
\end{aligned}
$$

Because the logarithm is strictly increasing and negation reverses maximization into minimization, all three optimization problems have the same solution:

$$
\hat{\theta}
=
\underset{\theta}{\arg\max}
\ \mathcal{L}(\theta;\mathcal{D})
=
\underset{\theta}{\arg\max}
\ \ell(\theta;\mathcal{D})
=
\underset{\theta}{\arg\min}
\ L_{\mathrm{NLL}}(\mathcal{D};\theta).
$$

### Each NLL term is a cross-entropy

Now consider the loss for one observed next symbol $y_t$. Let $\mathbf{e}_{y_t}$ be its one-hot distribution, with $e_{y_t,a}=1$ when $a=y_t$ and zero otherwise. The corresponding NLL summand is exactly a cross-entropy:

$$
\begin{aligned}
-\log p_{\mathrm{SM}}
(y_t\mid\mathbf{y}_{<t};\theta)
&=
-\sum_{a\in\Sigma_{\mathrm{EOS}}}
e_{y_t,a}
\log p_{\mathrm{SM}}
(a\mid\mathbf{y}_{<t};\theta) \\
&=
H\!\left(
\mathbf{e}_{y_t},
p_{\mathrm{SM}}(\cdot\mid\mathbf{y}_{<t};\theta)
\right).
\end{aligned}
$$

The first equality inserts the one-hot distribution. Every term except $a=y_t$ is multiplied by zero, so nothing has changed numerically. The final line names that one-hot sum as cross-entropy. Consequently,

$$
L_{\mathrm{NLL}}(\mathcal{D};\theta)
=
\sum_{\mathbf{y}\in\mathcal{D}}
\sum_{t=1}^{|\mathbf{y}|+1}
H\!\left(
\mathbf{e}_{y_t},
p_{\mathrm{SM}}(\cdot\mid\mathbf{y}_{<t};\theta)
\right).
$$

All positions share $\theta$, so no conditional is optimized on its own, and softmax makes the candidate symbols at one position compete for probability. [[backpropagation|Backpropagation]] computes how $L_{\mathrm{NLL}}$ responds to each of those shared parameters, and [[gradient-descent]] moves them, in practice through one of the [[optimizers]]. The result is that the observed targets receive higher logits relative to their alternatives across the corpus.

The symbols line up across that link: the $L_{\mathrm{NLL}}$ minimized here is exactly the loss $L$ that the optimization track minimizes, while $\mathcal{L}$ and $\ell$ stay reserved for the likelihood and log-likelihood, as in [[maximum-likelihood-estimation]].

The factorization does not prescribe an architecture. A [[recurrent-neural-networks|recurrent network]] processes each prefix in order. A [[transformer]] decoder uses a causal mask in its [[attention]] (see [[multi-head-attention]]) and [teacher forcing](#teacher-forcing-and-exposure-bias) to compute all training positions in parallel.

### The objective as a choice of divergence

The derivation above runs from "maximize the likelihood" to a sum of cross-entropies. Reading it the other way round shows the objective is a *choice*, and shows what that choice costs.

Two assumptions carry the whole construction, and both are false in practice. The **i.i.d. assumption** says the strings in $\mathcal{D}$ are drawn independently from one unknown $p_{\mathrm{LM}}$. Real corpora violate it immediately: documents are too long for a model's context, so they get chopped into chunks and each chunk is treated as its own data point, plainly not independent of the one before it. The cost is judged small next to the extra usable data, but nothing that lives above the chunk can be learned, discourse structure being the obvious casualty. The **parametrized-family assumption** says $p_{\mathrm{LM}}$ is a member of the family $\{p_{\mathrm{LN}}(\cdot;\theta) \mid \theta\in\Theta\}$ the model can express, so the truth is in there and we need only find it. For an n-gram model $\theta$ is a pile of simplices, one per context, and for a neural model it is the weights.

We want the model close to $p_{\mathrm{LM}}$, which is exactly what we do not have. What we have is a finite sample, so we use the sample *as* a distribution. Writing $\mathbf{y}^{(n)}$ for the strings of $\mathcal{D}$, the **empirical distribution** puts an equal spike of mass on each observed string and nothing anywhere else:

$$
\tilde{p}(\mathbf{y})
\coloneqq
\frac{1}{|\mathcal{D}|}\sum_{n=1}^{|\mathcal{D}|}\delta_{\mathbf{y}^{(n)}}(\mathbf{y}),
\qquad
\delta_{\mathbf{y}'}(\mathbf{y}) =
\begin{cases}
1 & \mathbf{y} = \mathbf{y}' \\
0 & \text{otherwise}
\end{cases}
$$

This is a small move with a large consequence. "Fit the training data" is a vague instruction about a *set*, and $\tilde{p}$ turns it into "match this distribution", which is precise and comes with a toolkit. Per symbol, $\tilde{p}$ is exactly the one-hot target $\mathbf{e}_{y_t}$ used above.

Now the search has a shape. Pick a measure $M$ of how far apart two distributions are, and minimize it:

$$
\hat{\theta}
=
\underset{\theta}{\arg\min}
\ M\big(\tilde{p},\ p_{\mathrm{LN}}(\cdot;\theta)\big).
$$

Everything hinges on $M$, and choosing cross-entropy recovers the objective already derived, now stated over whole strings rather than symbols:

$$
\begin{aligned}
H\big(\tilde{p}, p_{\mathrm{LN}}(\cdot;\theta)\big)
&=
-\sum_{\mathbf{y}\in\Sigma^*}
\tilde{p}(\mathbf{y})\log p_{\mathrm{LN}}(\mathbf{y};\theta) \\
&=
-\frac{1}{|\mathcal{D}|}
\sum_{n=1}^{|\mathcal{D}|}
\log p_{\mathrm{LN}}\big(\mathbf{y}^{(n)};\theta\big)
=
-\frac{1}{|\mathcal{D}|}\,\ell(\theta;\mathcal{D}),
\end{aligned}
$$

because the spikes collapse the sum over $\Sigma^*$ onto the observed strings. Since cross-entropy splits as $H(\tilde{p},p_{\mathrm{LN}}) = H(\tilde{p}) + D_{\mathrm{KL}}(\tilde{p} \mathbin{\|} p_{\mathrm{LN}})$ and $H(\tilde{p})$ does not depend on $\theta$, minimizing the KL divergence to the data gives the same answer once more. So three things often described as different objectives, minimizing cross-entropy, minimizing KL to the data, and maximizing likelihood, are one objective wearing three hats.

### Cross-entropy is mean-seeking

The choice of $M$ is not neutral, and cross-entropy has a specific, consequential bias. If the model assigns probability zero to any string the data contains, that term is $-\log 0 = \infty$, so **the model must put mass on everything in the data**. But nothing punishes it for putting mass on things *not* in the data, because those strings have $\tilde{p} = 0$ and drop out of the sum entirely.

The pressure is therefore one-directional: cover everything, at no cost for over-covering. The model responds by smearing mass across all of $\Sigma^*$, called **mean-seeking** behaviour, which in practice means strings a person would call gibberish get non-zero probability. The softmax compounds it: as shown [above](#what-the-softmax-is-actually-optimizing), it cannot output an exact zero, so the model *cannot* rule a string out even if it wanted to. Whether that is a defect depends on the use. For scoring strings by relative rank, refusing to write anything off is arguably right. For generation it is exactly the reservoir of bad text that [[sampling-adapters|truncation samplers]] exist to cut away at decoding time, and that the regularizers below counter at training time.

The opposite bias has a name too. Minimizing the **reverse** direction $D_{\mathrm{KL}}(p_{\mathrm{LN}} \mathbin{\|} p_{\mathrm{LM}})$ is **mode-seeking**: it penalizes the model for putting mass where the truth has none, so the model retreats onto a few high-probability modes and abandons parts of the true support. For generation that sounds like what we want.

:::note So why is nobody using reverse KL?
Not because it is worse, but because of what each direction needs to *compute*.

The forward direction takes its expectation over $\tilde{p}$, and we have samples from the data, so a Monte Carlo estimate is exactly the average over the corpus. That is the whole trick.

The reverse direction needs $p_{\mathrm{LM}}(\mathbf{y})$, a *probability*, for strings the model dreams up. Nobody can query the true distribution of English for the probability of an arbitrary string. We have samples from $p_{\mathrm{LM}}$, not access to it.

So the choice is forced by what a dataset is, not by which divergence describes language better. That asymmetry is also why methods reaching for mode-seeking behaviour end up borrowing from reinforcement learning, where a reward model stands in for the query we cannot make.
:::

The family assumption fails too, and it is worth knowing what training does when it does. If the truth were inside the family, maximum likelihood would be **consistent**, converging in probability to the true parameters as the corpus grows (see [[estimators]]). It is not inside. Real models are misspecified, and the optimum then becomes an **information projection**: the point on the manifold of reachable models closest to $p_{\mathrm{LM}}$, where "closest" is measured by the divergence chosen. Training does not fail when the truth is unreachable, it lands on the nearest reachable thing. That gives $M$ its final significance. It is not only an objective but the definition of *which* wrong model you get when no right one exists, and since misspecification is the normal case, that projection is what a trained model always is.

### Label smoothing and the confidence penalty

The one-hot target makes a strong claim: that the observed symbol was the only admissible one. Minimizing against it keeps pushing that symbol's probability toward one, so an overfit model tends to spend all its mass on a single symbol. Two standard regularizers push back, both by rewarding higher-entropy predictions.

**Label smoothing** replaces the one-hot target with a mixture of it and the uniform distribution $u$ over $\Sigma_{\mathrm{EOS}}$, holding back a fraction $\alpha\in[0,1)$:

$$
\mathbf{e}^{\alpha}_{y_t}
=
(1-\alpha)\,\mathbf{e}_{y_t} + \alpha\,u,
\qquad
e^{\alpha}_{y_t,a}
=
(1-\alpha)\,e_{y_t,a} + \frac{\alpha}{|\Sigma_{\mathrm{EOS}}|}.
$$

Cross-entropy is linear in its first argument, so substituting the smoothed target splits the per-symbol loss in two:

$$
\begin{aligned}
H\!\left(\mathbf{e}^{\alpha}_{y_t}, p_{\mathrm{SM}}\right)
&=
(1-\alpha)\,H\!\left(\mathbf{e}_{y_t}, p_{\mathrm{SM}}\right)
+
\alpha\,H\!\left(u, p_{\mathrm{SM}}\right) \\
&=
(1-\alpha)\,H\!\left(\mathbf{e}_{y_t}, p_{\mathrm{SM}}\right)
+
\alpha\,D_{\mathrm{KL}}\!\left(u \mathbin{\|} p_{\mathrm{SM}}\right)
+
\alpha\,H(u),
\end{aligned}
$$

where $H(u)$ is constant in $\theta$ and drops out of the optimization. So label smoothing is the original loss plus a penalty for drifting away from uniform, which caps how confident the model can profitably become.

**The confidence penalty** attacks the same overconfidence from the other side, charging for peaked output distributions directly:

$$
L
=
L_{\mathrm{NLL}}(\mathcal{D};\theta)
-
\beta
\sum_{\mathbf{y}\in\mathcal{D}}
\sum_{t=1}^{|\mathbf{y}|+1}
H\!\left(p_{\mathrm{SM}}(\cdot\mid\mathbf{y}_{<t};\theta)\right),
\qquad
\beta>0.
$$

The minus sign carries the meaning. The loss is being minimized, so subtracting entropy rewards spread-out predictions and penalizes confident ones. Adding it would reward exactly the overconfidence the penalty exists to prevent.

Neither should be confused with the Laplace smoothing used for n-gram models, which adds a constant to *counts* before normalizing so that unseen n-grams get non-zero probability. That repairs zeros in an estimate, where these two temper overconfidence in a trained distribution.

### Teacher forcing and exposure bias

One more choice is buried in the objective. Every factor is $p_{\mathrm{SM}}(y_t \mid \mathbf{y}_{<t};\theta)$, and at training time we decide what $\mathbf{y}_{<t}$ actually contains: the ground-truth prefix from the corpus, or what the model itself predicted at the earlier positions.

Using the ground truth is **teacher forcing**. Even when the model gets a step wrong, it is handed the correct history for the next one. Cross-entropy essentially mandates this, since the conditionals in the objective are defined against the ground-truth context.

The trouble arrives at generation time, when there is no teacher. The model must condition on its *own* output, a situation it never saw in training, so an early mistake shifts the context off the training distribution, which makes the next mistake likelier, and the errors compound. This is **exposure bias**, and it is a mismatch between the training and inference regimes rather than a bug in either.

The obvious fix is to feed the model its own predictions during training, which is what **scheduled sampling** does after an initial teacher-forced period. It is unstable early on, when the model's own outputs are noise, and it costs something real: the resulting estimator is no longer consistent.

## Perplexity

After training, fix the learned parameters at $\hat{\theta}$. Let $\mathcal{D}_{\mathrm{val}}$ be a held-out validation corpus, and let

$$
N_{\mathrm{val}}
=
\sum_{\mathbf{y}\in\mathcal{D}_{\mathrm{val}}}
(|\mathbf{y}|+1)
$$

be its number of predicted symbols, including one $\mathrm{EOS}$ target per string. The **average validation loss** is the validation NLL divided by this number of predictions:

$$
\begin{aligned}
L_{\mathrm{val}}(\hat{\theta})
&\coloneqq
\frac{1}{N_{\mathrm{val}}}
L_{\mathrm{NLL}}(\mathcal{D}_{\mathrm{val}};\hat{\theta}) \\
&=
-\frac{1}{N_{\mathrm{val}}}
\sum_{\mathbf{y}\in\mathcal{D}_{\mathrm{val}}}
\sum_{t=1}^{|\mathbf{y}|+1}
\log p_{\mathrm{SM}}
(y_t\mid\mathbf{y}_{<t};\hat{\theta}).
\end{aligned}
$$

With natural logarithms, **validation perplexity** is this average validation loss exponentiated:

$$
\mathrm{PPL}_{\mathrm{val}}
=
\exp\!\left(L_{\mathrm{val}}(\hat{\theta})\right).
$$

Test perplexity is calculated in exactly the same way from the average loss on a held-out test corpus. Validation perplexity is used for model selection, while test perplexity is normally reported only for the final selected model. Training perplexity can also be calculated, but it is not a held-out measure.

### From average loss to the geometric mean

To see what exponentiating the loss does, list the model probabilities assigned to all observed validation targets as

$$
r_1,r_2,\ldots,r_{N_{\mathrm{val}}}.
$$

Each $r_i$ is one term of the form $p_{\mathrm{SM}}(y_t\mid\mathbf{y}_{<t};\hat{\theta})$. The single index $i$ only replaces the double indexing over validation strings and positions. The average validation loss can therefore be written as

$$
L_{\mathrm{val}}(\hat{\theta})
=
-\frac{1}{N_{\mathrm{val}}}
\sum_{i=1}^{N_{\mathrm{val}}}
\log r_i.
$$

Substituting this expression into the definition of perplexity gives

$$
\begin{aligned}
\mathrm{PPL}_{\mathrm{val}}
&=
\exp\!\left(
-\frac{1}{N_{\mathrm{val}}}
\sum_{i=1}^{N_{\mathrm{val}}}
\log r_i
\right) \\
&=
\exp\!\left(
-\frac{1}{N_{\mathrm{val}}}
\log
\prod_{i=1}^{N_{\mathrm{val}}}r_i
\right) \\
&=
\left(
\prod_{i=1}^{N_{\mathrm{val}}}r_i
\right)^{-1/N_{\mathrm{val}}} \\
&=
\frac{1}{
\left(
\prod_{i=1}^{N_{\mathrm{val}}}r_i
\right)^{1/N_{\mathrm{val}}}
}.
\end{aligned}
$$

The denominator in the last line is the **geometric mean** of the observed-target probabilities. The product combines the probabilities in the same way as the sequence likelihood. Taking the $N_{\mathrm{val}}$-th root converts that full product into an equivalent probability per prediction. If every target had been assigned the same probability $r$, the product would be $r^{N_{\mathrm{val}}}$ and its $N_{\mathrm{val}}$-th root would recover $r$.

Perplexity is the reciprocal of this equivalent per-prediction probability. A geometric mean probability of $1/4$ therefore gives perplexity $4$. This is why perplexity is often interpreted as the effective number of equally likely choices faced at each prediction.

The arithmetic mean, $\frac{1}{N_{\mathrm{val}}}\sum_i r_i$, is a valid descriptive average of the individual probabilities, but it is not connected to the probability of the complete validation data. That probability is a product, so average log loss leads specifically to the geometric mean.

:::example Perplexity from three validation predictions
Suppose the model assigns three observed validation targets probabilities $1/2$, $1/4$, and $1/8$. Their product is

$$
\frac{1}{2}
\times
\frac{1}{4}
\times
\frac{1}{8}
=
\frac{1}{64}.
$$

There are three predictions, so the equivalent probability per prediction is the cube root

$$
\left(\frac{1}{64}\right)^{1/3}
=
\frac{1}{4}.
$$

Perplexity takes the reciprocal, giving $4$. The same result follows directly from the average validation loss:

$$
\begin{aligned}
L_{\mathrm{val}}
&=
-\frac{1}{3}
\left[
\log\frac{1}{2}
+
\log\frac{1}{4}
+
\log\frac{1}{8}
\right] \\
&=
\log4, \\
\mathrm{PPL}_{\mathrm{val}}
&=
\exp(\log4)
=
4.
\end{aligned}
$$
:::

These equations include $\mathrm{EOS}$ in both the loss and the predicted-symbol count. A benchmark may omit $\mathrm{EOS}$, but it must then omit it from both. Perplexities are comparable only when models use the same tokenizer, data, and $\mathrm{EOS}$ convention.

The reciprocal-geometric-mean view describes the average loss on a finite validation corpus. Statistically, this empirical average estimates the cross-entropy between the true next-token distribution and the model's distribution.

### Relation to entropy and uncertainty

Let $q_{\mathrm{SM}}(a\mid\mathbf{y}_{<t})$ denote the true data distribution for the next symbol at a fixed prefix. The model predicts $p_{\mathrm{SM}}(a\mid\mathbf{y}_{<t})$. Their conditional cross-entropy is

$$
\begin{aligned}
&H\!\left(
q_{\mathrm{SM}},p_{\mathrm{SM}}
\mid\mathbf{y}_{<t}
\right) \\
&\quad=
-\sum_{a\in\Sigma_{\mathrm{EOS}}}
q_{\mathrm{SM}}(a\mid\mathbf{y}_{<t})
\log p_{\mathrm{SM}}(a\mid\mathbf{y}_{<t}).
\end{aligned}
$$

It decomposes by the same entropy-plus-KL split used in the divergence view of training:

$$
H(q_{\mathrm{SM}},p_{\mathrm{SM}}\mid\mathbf{y}_{<t})
=
H(q_{\mathrm{SM}}\mid\mathbf{y}_{<t})
+
D_{\mathrm{KL}}\!\left(
q_{\mathrm{SM}}(\cdot\mid\mathbf{y}_{<t})
\mathbin{\|}
p_{\mathrm{SM}}(\cdot\mid\mathbf{y}_{<t})
\right).
$$

The first term is the uncertainty inherent in what people may write next. The Kullback-Leibler divergence is the extra loss caused by the learned sequence model differing from the data distribution. It cannot be negative, so the expected next-token loss is minimized when $p_{\mathrm{SM}}=q_{\mathrm{SM}}$ at every prefix. Corpus perplexity estimates the exponential of this average cross-entropy.

The model's own conditional entropy is a different quantity:

$$
H(p_{\mathrm{SM}}\mid\mathbf{y}_{<t})
=
-\sum_{a\in\Sigma_{\mathrm{EOS}}}
p_{\mathrm{SM}}(a\mid\mathbf{y}_{<t})
\log p_{\mathrm{SM}}(a\mid\mathbf{y}_{<t}).
$$

It measures how spread out the model's prediction is before the next token is known. A model can have low entropy because it is extremely confident, yet have terrible perplexity if it is confidently wrong.

## Decoding

Perplexity evaluates probabilities assigned to strings that already exist. **Decoding**, or **text generation**, uses the same next-token distributions to create new strings.

:::note Decoding objective
A decoder uses the local conditionals $p_{\mathrm{SM}}(\cdot\mid\mathbf{y}_{<t})$ to construct one or more finite strings. It may seek strings with high probability under $p_{\mathrm{LN}}$, or strings with high value under an external objective such as a reward model, grammar, or style classifier. See [[controlled-generation]].
:::

### Why the most probable string is out of reach

The most obvious target is the single most probable string:

$$
\underset{\mathbf{y}\in\Sigma^*}{\arg\max}
\ \log p_{\mathrm{LN}}(\mathbf{y})
=
\underset{\mathbf{y}\in\Sigma^*}{\arg\max}
\left(
\log p_{\mathrm{SM}}(\mathrm{EOS}\mid\mathbf{y})
+
\sum_{t=1}^{|\mathbf{y}|}
\log p_{\mathrm{SM}}(y_t\mid\mathbf{y}_{<t})
\right).
$$

This objective has two problems: exact maximization is computationally hard, and the most probable string is often undesirable for open-ended text.

**Scale and structure.** Even with a length cap $n$, there are $|\Sigma|^n$ candidates. The argmax does not decompose because choosing $y_t$ changes every later conditional. The best first token therefore need not begin the best string, and finding the exact most probable string is NP-hard for general neural language models.

The figure illustrates why the locally best first step need not lead to the globally best string. The token *was* has probability $0.6$, but its probability is spread across seven possible suffixes: six have conditional probability $0.15$ and one has probability $0.10$. Only three of those suffixes are drawn. The token *got* has lower probability $0.4$, but the suffix *stuck* retains $0.9$ of that branch, producing the larger complete-string probability.

![Continuing "...climb a tree but", "was" is more probable (0.6), but its seven possible continuation suffixes spread probability across six branches of 0.15 and one of 0.10. Only three are drawn. The best string through "was" scores 0.09, while "got" is less probable (0.4) but leads to "stuck" (0.9), giving the true argmax score 0.36.|540](../../../../assets/language-modeling/local-vs-global.svg)

**Why the mode can be undesirable.** In a high-[[entropy]] distribution, almost all probability sits on strings that individually look nothing like the mode. The reason is that probability is shared out among alternatives. An interesting article can be written in astronomically many ways, and each of those ways takes a share, so no single one of them ends up with much probability. A short formulaic page like "404 Error: Page not found" has almost no variants, so it keeps its mass concentrated in one string. The argmax therefore selects for strings with few alternatives, which is close to the opposite of selecting for good text: the most probable web document is an error page, not an article. [[neural-text-degeneration-2020]] gives the empirical version: high-likelihood generations from beam search are much more repetitive than human text. The entropy of the target distribution, not only its peak, therefore governs which decoder to use.

Practical decoders therefore use tractable search or sampling procedures to produce useful strings without solving the exact maximization problem.

### Decoding as an algorithm plus a scoring function

Every decoder combines two independent choices:

1. **A scoring function** $s(\mathbf{y}_{<t},a)$ ranks a candidate next symbol $a$. The plainest choice is $p_{\mathrm{SM}}(a\mid\mathbf{y}_{<t})$. A scoring function can instead reshape that distribution with temperature or truncation, or add an external signal such as a classifier or grammar.
2. **An algorithm** turns the scores into a choice. It can take the maximum, sample from the scores, or retain and prune several partial strings.

Separating the choices makes the design space compositional. The algorithm supplies search or sampling, while the scoring function carries most of the modern machinery in [[sampling-adapters]] and [[controlled-generation]].

### Search and sampling

Holding the scoring function fixed at the sequence model gives two basic algorithm families:

- **Deterministic decoding** applies a fixed rule at every step, most often taking the maximum-probability token. Greedy decoding and [[beam-search]] are the standard cases.
- **Sampling** draws the next symbol from $p_{\mathrm{SM}}(\cdot\mid\mathbf{y}_{<t})$. Plain [[sampling-adapters|ancestral sampling]] uses the sequence model directly, while sampling adapters reshape the distribution first.

Maximization can suit low-entropy tasks with one intended answer, such as translation. High-entropy open-ended text has many valid continuations, so maximization tends to find a dull, repetitive mode and sampling is usually more appropriate.

### Sequence-level methods

A third family makes its final decision over complete strings. It samples several candidates, then applies a search-like selection step after generation. This wraps a base decoder rather than replacing it.

- **Self-consistency (majority voting).** Sample $n$ strings, extract each final answer, and return the most frequent answer ([Wang et al. 2023](https://arxiv.org/abs/2203.11171)). This marginalizes over different reasoning paths that reach the same conclusion.
- **Best-of-N (BoN).** Sample $n$ strings, score each with a separately trained **reward model**, and return the highest-scoring one ([Gao et al. 2023](https://arxiv.org/abs/2210.10760)). The winner is the best-rewarded string rather than the most frequent one.

Both methods spend inference compute to approximate the best string with the best of $n$ sampled strings.

## Self-supervised pretraining

Language modeling can be the final task, but it can also serve as a proxy task for [[transfer-learning|pretraining]]. It is **self-supervised** because the training targets come from the text itself, so no human has to label each example.

![Self-supervision from raw text: sliding a window across running text turns each position into a training example, its context as input and the following word as the label, so the labels are read straight from the corpus with no human annotation.|560](../../../../assets/language-modeling/sliding-window-dataset.png)

Autoregressive prediction is one such objective, not an alternative to self-supervision. Other objectives change what the model predicts and which context it may use:

- **Causal (left-to-right) LM.** Predict $y_t$ with $p_{\mathrm{SM}}(y_t\mid\mathbf{y}_{<t})$. This is the causal sequence model used throughout this article. It supports generation and underlies [[gpt|GPT]].
- **Masked LM (MLM).** Corrupt positions in a set $\mathcal{M}$ and maximize $\sum_{t\in\mathcal{M}}\log p_{\mathrm{MLM}}(y_t\mid\mathbf{y}_{\setminus\mathcal{M}})$. This is a different predictor because it can use left and right context. It is the objective of [[bert|BERT]].
- **Bidirectional LM.** Train separate forward and backward sequence models and combine their states, the approach used by [[contextualized-word-embeddings|ELMo]]. Each direction remains autoregressive.
- **Span corruption (text infilling).** Mask contiguous spans and train an encoder-decoder to generate the missing tokens, the objective of [[transfer-learning#text-to-text-t5|T5]].

The masked objective deserves one blunt clarification, because its name misleads. **A masked language model is not a language model.** Maximizing a product of two-sided conditionals is a **pseudolikelihood**, an approximation to a true log-likelihood by a product of conditionals, borrowed from thermodynamics where the full conditionals of an Ising model are far easier to compute than the marginal they multiply to. Such a product defines no distribution over $\Sigma^*$ at all, so none of the tightness theory above even applies to it. It is a useful pretrained encoder, and calling it a language model is a category error. The same goes for the **auxiliary tasks** bolted on alongside it, as BERT did with next-sentence prediction: no formal relationship to language modelling, and they likely break the tightness criteria too.

These are pretraining objectives, not downstream tasks. Their purpose is to learn reusable parameters and representations from a large unlabeled corpus. A pretrained model can then be frozen, finetuned, or used through [[prompting]] with instructions and examples.

The objective shapes what transfers naturally. A causal decoder can generate text directly. A masked or bidirectional encoder supplies representations for tasks that read a complete input. An encoder-decoder naturally maps one sequence to another. These objectives all use token prediction, but they define different conditional distributions and do not produce interchangeable capabilities.
