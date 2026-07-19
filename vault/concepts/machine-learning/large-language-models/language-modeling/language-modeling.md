---
title: Language modeling
type: concept
created: 2026-06-19
updated: 2026-07-15
tags: [generative, training, transformer]
status: draft
sources: ["[[gpt2-2019]]", "src:d124aefb6f", "src:82e4796082", "src:14566a02bb", "src:c60e7e643b", "src:2760f6c54a", "[[neural-text-degeneration-2020]]"]
---

# Language modeling

## Sequence models and language models

Let $\Sigma$ be a finite **vocabulary** of ordinary tokens. The set $\Sigma^*$ contains every finite token string, including the empty string $\epsilon$. Write one string as

$$
\mathbf{y} = (y_1, \dots, y_n) \in \Sigma^*,
$$

where $n = |\mathbf{y}|$ and $\mathbf{y}_{<t} = (y_1, \dots, y_{t-1})$ is the prefix before position $t$. A [[tokenization|tokenizer]] chooses the vocabulary and maps raw text to these strings.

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

A neural sequence model emits one point in this simplex for every prefix.

## Global and local normalization

A neural network can emit any real number, but probabilities must be nonnegative and sum to one. Normalization turns the network's unrestricted scores into a probability distribution.

### Softmax normalization

Let $\mathcal{C}$ be a set of candidates. A **logit** $z(c)\in\mathbb{R}$ is an unnormalized score for candidate $c\in\mathcal{C}$. Exponentiating it gives a positive weight,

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

terms. Without a length cap, it also includes strings of every possible length. A neural scorer may therefore evaluate individual strings while the exact globally normalized distribution remains computationally inaccessible.

### Local normalization

**Local normalization** operates on one prefix at a time. For a fixed prefix $\mathbf{y}_{<t}$, the candidates are the finitely many possible next symbols in $\Sigma_{\mathrm{EOS}}$. A neural network emits their logits as a vector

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

Every factor comes from a normalized next-symbol distribution. However, this alone does not guarantee that the probabilities of all finite strings sum to one. Some probability may remain on infinite sequences that never emit $\mathrm{EOS}$, which motivates the tightness condition.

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

The picture is therefore asymmetric in an instructive way. A normalizable globally normalized model is always a language model but has an intractable normalizer. A locally normalized model has a tractable normalizer but might not be a language model. And yet every language model can be written in the local form, so nothing is lost in expressiveness by working locally. What is lost is the guarantee, and the name of the missing guarantee is tightness.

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

A useful sufficient condition is a uniform lower bound on the stopping probability. Suppose some $\varepsilon\in(0,1]$ satisfies

$$
p_{\mathrm{SM}}(\mathrm{EOS}\mid\mathbf{y}_{<t})
\ge \varepsilon
$$

for every possible prefix, so the model always leaves at least an $\varepsilon$-sized exit through $\mathrm{EOS}$. Then the chance of surviving $m$ steps without stopping is at most $(1-\varepsilon)^m$, which vanishes, so the model is tight. Even a small exit accumulates over many steps: at $\varepsilon=0.01$ the probability of surviving $1{,}000$ steps is already at most $0.99^{1000}\approx4.3\times10^{-5}$.

That condition is sufficient but far from necessary, and the reason is worth stating precisely, because the intuition it suggests is wrong. What makes a model tight is not that an exit exists at every prefix. It is that the per-step chances of stopping *add up*, in the sense of a divergent series. A model can offer a strictly positive exit at every single prefix and still leave half its mass on infinite sequences, if those exits shrink quickly enough. [[tightness]] builds the probability space in which the leaked mass is an actual event, derives the exactly matching condition, and works that counterexample.
:::example A locally normalized model that is not tight
Let $\Sigma=\{a\}$. At the empty prefix, set

$$
p_{\mathrm{SM}}(\mathrm{EOS}\mid\epsilon)=\frac{1}{2},
\qquad
p_{\mathrm{SM}}(a\mid\epsilon)=\frac{1}{2}.
$$

After the model emits $a$, make continuation certain for every $k\ge1$:

$$
p_{\mathrm{SM}}(a\mid a^k)=1,
\qquad
p_{\mathrm{SM}}(\mathrm{EOS}\mid a^k)=0.
$$

Every local distribution sums to one. Half the probability stops immediately and produces $\epsilon$. The other half emits $a$ forever, so the total probability of all finite strings is only $1/2$. The sequence model is locally normalized but not tight.
:::

## The output layer

In a neural sequence model, the logits used by local normalization are computed from a learned representation of the prefix. The **output layer** produces one logit for every possible next symbol.

First, the model maps the prefix to a hidden vector,

$$
\mathbf{h}_t
=
h(\mathbf{y}_{<t})
\in\mathbb{R}^d,
$$

where $d$ is the hidden dimension. An RNN uses its recurrent state. A Transformer decoder computes the vector through masked self-attention over the prefix.

A learned unembedding matrix $\mathbf{W}_u\in\mathbb{R}^{|\Sigma_{\mathrm{EOS}}|\times d}$ and learned bias $\mathbf{b}_u\in\mathbb{R}^{|\Sigma_{\mathrm{EOS}}|}$ then produce one logit per possible next symbol:

$$
\mathbf{z}_t
=
\mathbf{W}_u\mathbf{h}_t+\mathbf{b}_u.
$$

Each row of $\mathbf{W}_u$ scores one vocabulary item against the hidden vector. Applying the local softmax from the previous section turns those logits into the sequence-model distribution,

$$
p_{\mathrm{SM}}(a\mid\mathbf{y}_{<t})
=
\left[\mathrm{softmax}(\mathbf{z}_t)\right]_a.
$$

The full connection is therefore

$$
\mathbf{y}_{<t}
\xrightarrow{\ h\ }
\mathbf{h}_t
\xrightarrow{\ \mathbf{W}_u,\mathbf{b}_u\ }
\mathbf{z}_t
\xrightarrow{\ \mathrm{softmax}\ }
p_{\mathrm{SM}}(\cdot\mid\mathbf{y}_{<t}).
$$

This is one instance of a general pattern rather than a fact about neural networks. Represent the context, compare it against every symbol, project the result onto the simplex: [[representation-based-models]] treats the chain in that generality, where it covers n-gram models too and where the encoder is written $\mathrm{enc}$ rather than $h$, since nothing about it requires a hidden state. Two things only visible from there: the unembedding multiply is not a resizing step but $|\Sigma_{\mathrm{EOS}}|$ similarity measurements run at once, and the softmax is a replaceable choice rather than a law.

The next section trains all parts of this chain together. MLE does not adjust the probabilities independently. It changes the shared trainable parameters in $h$, $\mathbf{W}_u$, and $\mathbf{b}_u$. Those changes alter the hidden vectors and logits, which alter the locally normalized probabilities and therefore the induced whole-string probabilities.

The same construction can sit on an RNN, a Transformer, or another autoregressive architecture. When the input and output vocabularies and dimensions match, **weight tying** reuses the input [[word-embeddings|embedding matrix]] $\mathbf{E}\in\mathbb{R}^{|\Sigma_{\mathrm{EOS}}|\times d}$ as the unembedding, setting $\mathbf{W}_u=\mathbf{E}$. GPT-2 uses this design. The same vector that represents a token on input then measures affinity for it on output, and the model avoids storing two large vocabulary-sized matrices.

![A token-predicting model multiplies its hidden vector by the embedding matrix to score it against every token in the vocabulary.|460](../../../../assets/language-modeling/output-projection.png)

## Maximum likelihood estimation

Now that the neural model produces next-token probabilities and those probabilities define a whole-string language model, the next question is how to learn its logits from text. Maximum likelihood supplies that training objective.

Let $\mathcal{D}$ be a corpus of training strings. Assume the locally normalized sequence model is tight, so $p_{\mathrm{LN}}=p_{\mathrm{LM}}$ is a probability distribution over those strings. For every $\mathbf{y}\in\mathcal{D}$, append the stop target $y_{|\mathbf{y}|+1}=\mathrm{EOS}$.

Let $\theta$ collect every trainable parameter in $h$, $\mathbf{W}_u$, $\mathbf{b}_u$, and the rest of the neural network. During training, write $p_{\mathrm{SM}}(\cdot;\theta)$ and $p_{\mathrm{LN}}(\cdot;\theta)$ to make their dependence on these parameters explicit.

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

The model does not optimize every conditional independently. All positions share $\theta$, and softmax makes the candidate symbols at one position compete for probability. [[backpropagation|Backpropagation]] computes how $L_{\mathrm{NLL}}$ responds to each of those shared parameters, and [[gradient-descent]] moves them, in practice through one of the [[optimizers]]. The result is that the observed targets receive higher logits relative to their alternatives across the corpus.

The symbols line up across that link: the $L_{\mathrm{NLL}}$ minimized here is exactly the loss $L$ that the optimization track minimizes, while $\mathcal{L}$ and $\ell$ stay reserved for the likelihood and log-likelihood, as in [[maximum-likelihood-estimation]].

The factorization does not prescribe an architecture. A [[recurrent-neural-networks|recurrent network]] processes each prefix in order. A [[transformer]] decoder uses a causal mask in its [[attention]] (see [[multi-head-attention]]) and [[training-objectives#teacher-forcing-and-exposure-bias|teacher forcing]] to compute all training positions in parallel.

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

It decomposes as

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

These are pretraining objectives, not downstream tasks. Their purpose is to learn reusable parameters and representations from a large unlabeled corpus. A pretrained model can then be frozen, finetuned, or used through [[prompting]] with instructions and examples.

The objective shapes what transfers naturally. A causal decoder can generate text directly. A masked or bidirectional encoder supplies representations for tasks that read a complete input. An encoder-decoder naturally maps one sequence to another. These objectives all use token prediction, but they define different conditional distributions and do not produce interchangeable capabilities.
