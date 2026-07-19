---
title: Beam search
type: concept
created: 2026-07-03
updated: 2026-07-16
tags: [generative, transformer]
status: draft
sources: ["src:68f199f12a", "[[attention-2017]]", "src:14566a02bb", "[[neural-text-degeneration-2020]]", "src:b71d99c04c"]
---

# Beam search

**Beam search** is a deterministic decoding algorithm that searches for a high-probability complete string without exploring every possible string. It uses the next-symbol distributions from a [[language-modeling#sequence-models-and-language-models|sequence model]]

$$
p_{\mathrm{SM}}(a\mid\mathbf{y}_{<t}),
\qquad
a\in\Sigma_{\mathrm{EOS}},
$$

where $\Sigma_{\mathrm{EOS}}=\Sigma\cup\{\mathrm{EOS}\}$. For a complete string $\mathbf{y}=(y_1,\ldots,y_n)$, this locally normalized sequence model assigns

$$
p_{\mathrm{LN}}(\mathbf{y})
=
p_{\mathrm{SM}}(\mathrm{EOS}\mid\mathbf{y})
\prod_{t=1}^{|\mathbf{y}|}
p_{\mathrm{SM}}(y_t\mid\mathbf{y}_{<t}).
$$

When the sequence model is tight, these complete-string probabilities sum to one,

$$
\sum_{\mathbf{y}\in\Sigma^*}p_{\mathrm{LN}}(\mathbf{y})=1,
$$

so $p_{\mathrm{LN}}$ is a genuine language model: a distribution over complete strings rather than over next symbols. Beam search approximately maximizes it. An exact maximum-probability decoder would solve

$$
\begin{aligned}
\mathbf{y}^{\star}
&=
\underset{\mathbf{y}\in\Sigma^*}{\arg\max}
\ p_{\mathrm{LN}}(\mathbf{y}) \\
&=
\underset{\mathbf{y}\in\Sigma^*}{\arg\max}
\left[
p_{\mathrm{SM}}(\mathrm{EOS}\mid\mathbf{y})
\prod_{t=1}^{|\mathbf{y}|}
p_{\mathrm{SM}}(y_t\mid\mathbf{y}_{<t})
\right].
\end{aligned}
$$

The search is combinatorial because choosing one token changes every later conditional distribution. For a fixed prompt, every conditional includes the same additional context. The prompt affects these probabilities, but it is fixed throughout one decoding run. The notation omits this shared conditioning context for readability.

Greedy decoding follows one path through the search tree. Beam search keeps several paths alive, gaining a wider search at additional compute and memory cost.

## Greedy decoding

**Greedy decoding** selects the most probable next symbol at every position:

$$
\hat{y}_t
=
\underset{a\in\Sigma_{\mathrm{EOS}}}{\arg\max}
\ p_{\mathrm{SM}}(a\mid\hat{\mathbf{y}}_{<t}).
$$

If it selects $\mathrm{EOS}$, generation stops. Otherwise it appends the selected token and repeats. The method is fast and deterministic, but it cannot reconsider an earlier choice.

:::example A locally best token can lead to a worse string
Suppose a fixed prompt asks the model to translate "I have a cat" into French. Treat "Je" and "J'" as individual tokens in this toy example. At the first generated position, the model assigns them probabilities $0.5$ and $0.4$, so greedy selects "Je".

Suppose the best grammatical continuation after "Je" is "possède" with probability $0.3$, while "J'" is followed by "ai" with probability $0.9$. To isolate the initial decision, assume the remaining tokens "un chat" and $\mathrm{EOS}$ have probability one along both paths. The complete continuation probabilities are then

$$
\begin{aligned}
\text{"Je possède un chat"}
&:
0.5\times0.3
=
0.15, \\
\text{"J'ai un chat"}
&:
0.4\times0.9
=
0.36.
\end{aligned}
$$

The second-best first token leads to the more probable complete string. A beam of width two keeps both first-token choices long enough to discover this.
:::

### Non-termination

Greedy decoding need not emit $\mathrm{EOS}$, even when the sequence model is tight. Let $\Sigma=\{a\}$ and assign, at every prefix,

$$
p_{\mathrm{SM}}(a\mid\mathbf{y}_{<t})
=
\frac{2}{3},
\qquad
p_{\mathrm{SM}}(\mathrm{EOS}\mid\mathbf{y}_{<t})
=
\frac{1}{3}.
$$

Greedy always chooses $a$ because $2/3>1/3$, so it generates forever.

![A one-state model in which greedy repeatedly selects a with probability 2/3 instead of EOS with probability 1/3.|560](../../../../assets/beam-search/greedy-nontermination.svg)

The model itself is tight. Under ancestral [[sampling-adapters|sampling]], the probability of surviving for at least $m$ ordinary tokens is $(2/3)^m$, which tends to zero. The stopping time follows a [[geometric-distribution|geometric distribution]], so sampling halts with probability one. An external length cap prevents greedy from running forever, but a truncated prefix is not a model-completed string unless the decoder also handles $\mathrm{EOS}$ explicitly.

### No approximation guarantee

Greedy can also return a finite string whose probability is arbitrarily smaller than the optimum. The following tight finite model shows why.

Let $\Sigma=\{a,b\}$ and fix an integer $m\ge2$. At the empty prefix, set

$$
p_{\mathrm{SM}}(a\mid\epsilon)=0.51,
\qquad
p_{\mathrm{SM}}(b\mid\epsilon)=0.49.
$$

For every $j\in\{1,\ldots,m-1\}$, set

$$
p_{\mathrm{SM}}(a\mid a^j)=0.51,
\qquad
p_{\mathrm{SM}}(\mathrm{EOS}\mid a^j)=0.49.
$$

Finally, force both surviving branches to stop:

$$
p_{\mathrm{SM}}(\mathrm{EOS}\mid a^m)=1,
\qquad
p_{\mathrm{SM}}(\mathrm{EOS}\mid b)=1.
$$

All omitted next-symbol probabilities are zero. Greedy repeatedly selects $a$ and returns $\mathbf{y}_{\mathrm{g}}=a^m$, with

$$
p_{\mathrm{LN}}(\mathbf{y}_{\mathrm{g}})
=
0.51^m.
$$

The string $\mathbf{y}^{\star}=b$ has probability $0.49$. Every string $a^j$ that stops earlier has probability $0.51^j\cdot0.49<0.49$, so $b$ is the most probable string. For every constant $c>0$, one can choose $m$ large enough that

$$
p_{\mathrm{LN}}(\mathbf{y}_{\mathrm{g}})
<
c\,p_{\mathrm{LN}}(\mathbf{y}^{\star}).
$$

The model is tight because every path stops by depth $m+1$. Greedy still has no fixed approximation ratio.

![A tight finite tree in which greedy repeatedly follows probability 0.51, while the initially smaller b branch stops with probability 0.49 and becomes the most probable complete string.|620](../../../../assets/beam-search/greedy-suboptimal-tree.svg)

## The beam algorithm

A **hypothesis** is either an unfinished generated prefix or a string that has completed by emitting $\mathrm{EOS}$. Beam search retains at most $k$ hypotheses, where the **beam width** $k\ge1$ controls how much of the search tree remains available. Both kinds are strings over $\Sigma$, so both are written $\mathbf{y}$. Only their ranking differs.

An unfinished prefix $\mathbf{y}=(y_1,\ldots,y_n)$ is ranked by the probability accumulated along its path:

$$
\prod_{j=1}^{|\mathbf{y}|}
p_{\mathrm{SM}}(y_j\mid\mathbf{y}_{<j}).
$$

A completed string $\mathbf{y}$ also includes the probability of emitting $\mathrm{EOS}$ and is therefore ranked by

$$
p_{\mathrm{LN}}(\mathbf{y})
=
p_{\mathrm{SM}}(\mathrm{EOS}\mid\mathbf{y})
\prod_{j=1}^{|\mathbf{y}|}
p_{\mathrm{SM}}(y_j\mid\mathbf{y}_{<j}).
$$

Implementations add log probabilities instead of multiplying probabilities because this is numerically stable. The logarithm is strictly increasing, so it does not change the ranking.

Let $\mathcal{B}_t$ be the beam after $t$ expansion rounds. Initialize it with the empty prefix, $\mathcal{B}_0=\{\epsilon\}$. To obtain $\mathcal{B}_t$ from $\mathcal{B}_{t-1}$:

1. **Expand into a candidate set.** For every unfinished $\mathbf{y}\in\mathcal{B}_{t-1}$, add $\mathbf{y}a$ for each ordinary token $a\in\Sigma$ and add the completion obtained by emitting $\mathrm{EOS}$. Copy every already completed hypothesis into the same candidate set $\mathcal{C}_t$ unchanged.
2. **Calculate the probabilities.** Use the accumulated prefix probability for unfinished candidates and $p_{\mathrm{LN}}(\mathbf{y})$ for completed candidates.
3. **Update the beam.** Keep the $k$ candidates with the largest probabilities:

   $$
   \mathcal{B}_t
   =
   \operatorname{top}_k(\mathcal{C}_t).
   $$

   Anything pruned at this update never returns.

**Normal completion.** Search ends when every hypothesis in $\mathcal{B}_t$ has emitted $\mathrm{EOS}$. The decoder then returns the completed string with the largest $p_{\mathrm{LN}}$.

**Safe early stopping.** Raw probability also provides an earlier stopping condition. Suppose $\mathcal{B}_t$ contains both completed and unfinished hypotheses, and let $\mathbf{y}_{\mathrm{c}}$ be its most probable completed string. Search can stop if its probability is at least the accumulated probability of every unfinished prefix still in the beam:

$$
p_{\mathrm{LN}}(\mathbf{y}_{\mathrm{c}})
\ge
\max_{\substack{\mathbf{y}\in\mathcal{B}_t\\
\mathbf{y}\text{ unfinished}}}
\prod_{j=1}^{|\mathbf{y}|}
p_{\mathrm{SM}}(y_j\mid\mathbf{y}_{<j}).
$$

Every continuation multiplies an unfinished prefix probability by values at most one. No unfinished prefix can therefore overtake $\mathbf{y}_{\mathrm{c}}$. This condition is unavailable until the beam contains at least one completed string.

**Length cap.** A maximum generation length is different. It is an external computation limit, not evidence that the best retained prefix has finished. At the cap, an implementation must choose whether to return the best completion found so far, force $\mathrm{EOS}$ on the unfinished prefixes and compare the resulting strings, or report that no completion was found. Beam search remains approximate because every beam update prunes hypotheses irreversibly.

![Beam search with width two. At each position, every unfinished hypothesis is extended, candidates are ranked by cumulative probability, and only the best two remain in the beam.|620](../../../../assets/beam-search/beam-tree.svg)

With $k=1$ and the same probability ranking and stopping rules, beam search is exactly greedy decoding. Under a fixed maximum length, a sufficiently large beam becomes exhaustive search. Smaller beams explore only a bounded slice of the tree.

This places beam search on a compute-versus-thoroughness spectrum between the two extremes. Writing $T$ for the maximum output length, the cost of each strategy is a direct count of how many prefixes it scores per step:

| decoder | cost | what it searches |
| --- | --- | --- |
| greedy | $O(\lvert\Sigma_{\mathrm{EOS}}\rvert\,T)$ | one path |
| beam (width $k$) | $O(k\,\lvert\Sigma_{\mathrm{EOS}}\rvert\,T)$ | $k$ paths at once |
| exhaustive | $O(\lvert\Sigma_{\mathrm{EOS}}\rvert^{\,T})$ | every string |

Greedy and beam are both linear in the length and vocabulary, differing only by the factor $k$; exhaustive search is exponential in the length and never used. Beam search buys a wider search than greedy for a constant multiple of the cost, and $k$ is the dial. At each position, the neural network evaluates up to $k$ prefixes and produces one vocabulary-sized probability vector for each. A [[kv-cache]] also requires separate cached state for every unfinished hypothesis, so beam width increases both compute and memory. The original [[transformer]] used beam width $4$ for machine translation ([[attention-2017]]).

## Length penalty

Every next-symbol probability is at most one, so extending a prefix can never increase its accumulated probability:

$$
\begin{aligned}
\prod_{j=1}^{t+1}
p_{\mathrm{SM}}(y_j\mid\mathbf{y}_{<j})
&=
\left[
\prod_{j=1}^{t}
p_{\mathrm{SM}}(y_j\mid\mathbf{y}_{<j})
\right]
p_{\mathrm{SM}}(y_{t+1}\mid\mathbf{y}_{\le t}) \\
&\le
\prod_{j=1}^{t}
p_{\mathrm{SM}}(y_j\mid\mathbf{y}_{<j}).
\end{aligned}
$$

The probability is behaving correctly: a longer prefix contains more factors. In practice, this can favor premature $\mathrm{EOS}$ when a task expects a longer output. A **length penalty** changes the decoding objective so strings can be compared by something closer to average confidence per generated symbol.

:::example Equal confidence at different lengths
Suppose two completed hypotheses contain five and ten output symbols whose probabilities are multiplied, and the model assigns probability $0.8$ to every selected symbol. Their probabilities are

$$
0.8^5\approx0.33,
\qquad
0.8^{10}\approx0.11.
$$

The shorter hypothesis has the higher joint probability. Both have the same geometric mean probability, $(0.8^m)^{1/m}=0.8$, or equivalently the same average log-probability, $\log0.8$. Length normalization does not recover the original maximum-probability objective. It deliberately makes per-symbol confidence the comparison instead.
:::

Let $m$ be the number of output symbols whose probabilities are multiplied, including $\mathrm{EOS}$ under the convention used here. The simplest length-normalized comparison is the geometric mean probability

$$
\left[p_{\mathrm{LN}}(\mathbf{y})\right]^{1/m}
=
\exp\left(
\frac{\log p_{\mathrm{LN}}(\mathbf{y})}{m}
\right).
$$

The two common forms sit either side of the geometric mean by exposing an exponent $\alpha$ that tunes *how much* to normalize. The plainer one divides the log probability directly by a power of the length,

$$
\frac{1}{m^{\alpha}}\,\log p_{\mathrm{LN}}(\mathbf{y}),
\qquad \alpha \approx 0.75,
$$

which recovers the raw objective at $\alpha=0$ and the geometric mean at $\alpha=1$. A smoother variant, used by the original Transformer, replaces $m^\alpha$ with

$$
\mathrm{lp}_{\alpha}(m)
=
\left(
\frac{5+m}{6}
\right)^{\alpha},
\qquad
\text{ranking by }\ \frac{\log p_{\mathrm{LN}}(\mathbf{y})}{\mathrm{lp}_{\alpha}(m)},
$$

whose $+5$ offset softens the penalty on very short strings. Setting $\alpha=0$ ranks by $\log p_{\mathrm{LN}}(\mathbf{y})$, the same order as $p_{\mathrm{LN}}(\mathbf{y})$; increasing $\alpha$ reduces the short-string preference by making a longer string's log probability less negative after normalization. The Transformer used $\alpha=0.6$ for translation, and d2l's presentation uses the plain $1/m^{\alpha}$ form with $\alpha=0.75$.

Length conventions differ across implementations. Some count $\mathrm{EOS}$ and some do not. Some apply the penalty while pruning unfinished hypotheses, while others apply it only when ranking completed strings. These choices change the decoded output and must match when reproducing results.

The raw-probability stopping condition above does not automatically remain valid after length normalization. Although a continuation lowers the numerator, increasing the denominator can improve the normalized value.

## Even beam search degenerates

A wider beam searches the chosen objective more thoroughly, but this only helps when that objective aligns with output quality. For open-ended text, the most probable strings can be bland, generic, or repetitive. [[neural-text-degeneration-2020|Holtzman et al. (2020)]] demonstrated this failure with GPT-2 Large, and proposed nucleus sampling, now usually called top-p, as the decoder that avoids it.

> The probability of a repeated phrase increases with each repetition, creating a positive feedback loop.
>
> — Holtzman et al., 2020

:::example The "I don't know" feedback loop
The paper repeatedly feeds the phrase "I don't know." back into the model and measures the conditional probability of each token across 200 copies. The first copy is not uniformly predictable. After the phrase has appeared several times, the tokens that continue another copy become increasingly predictable. Their conditional probabilities rise overall and remain near one in the paper's measurement.

![Repeated "I don't know" copies make another copy more probable, forming a feedback loop.|620](../../../../assets/beam-search/repetition-loop.svg)

Let $\mathbf{y}_{\mathrm{rep}}=(y_1,\ldots,y_m)$ be the token sequence for "I don't know." The conditional probability of one more copy after $q$ existing copies is

$$
\prod_{j=1}^{m}
p_{\mathrm{SM}}
\left(
y_j
\mathrel{\Big|}
\underbrace{
\mathbf{y}_{\mathrm{rep}}\cdots\mathbf{y}_{\mathrm{rep}}
}_{q\text{ copies}}
\mathbf{y}_{<j}
\right).
$$

When these individual factors become larger, their product becomes larger too. The probability accumulated by the entire growing prefix still cannot increase because each new token multiplies it by a value at most one. The rising quantity is specifically the conditional probability of the next copy given the repeated prefix.

![Token probabilities measured while "I don't know." is repeated 200 times. After the early copies, the probabilities of the tokens continuing the phrase rise toward one.|620](../../../../assets/neural-text-degeneration-2020/repetition-feedback.png)
:::

This controlled diagnostic explains why a repetition loop is stable once decoding enters it. It does not imply that the first phrase appears because its probability is already near one. A phrase can appear normally, after which a beam candidate begins the same phrase again because its opening tokens rank highly in that context. Once the duplicate is complete, the repeated prefix becomes stronger evidence for the pattern. Tokens that continue another copy receive more probability, while alternatives that break the pattern collectively receive less. Beam expansion then retains the repeated continuation and may prune the exits. The next copy strengthens the same context, and the loop closes on itself.

The paper reports this effect for the vast majority of tested phrases, including randomly sampled phrases and phrases of different lengths. Counting how often each decoder ends up stuck shows what it costs in practice. A generation counts as looping when a phrase of at least two tokens repeats at least three times at its end, within the first $200$ generated tokens.

![Percentage of generations that end in a repetition loop for each decoding method. Greedy sits near 74%, beam search falls from 53% at width 4 to 29% at width 16, and the sampling methods reach the human rate near zero once they keep enough of the distribution.|620](../../../../assets/neural-text-degeneration-2020/repetition-rate.png)

Greedy decoding loops in roughly $74\%$ of generations. Widening the beam does reduce looping, from about $53\%$ at width $4$ to $29\%$ at width $16$, but no tested width comes near the human rate at the bottom of the plot. The stochastic methods do reach it, and they degenerate only when their parameters truncate hard enough to imitate maximization: sampling and nucleus sampling both climb back toward $70\%$ as $t$ or $p$ approaches $0.1$. This is a failure of the maximization objective, not merely a failure to search it well. Open-ended generation usually uses stochastic sampling methods instead.
