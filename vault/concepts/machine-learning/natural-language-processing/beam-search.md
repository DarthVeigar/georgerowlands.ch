---
title: Beam search
type: concept
created: 2026-07-03
updated: 2026-07-03
tags: [generative, transformer]
status: draft
sources: ["src:68f199f12a", "[[attention-2017]]"]
---

# Beam search

An autoregressive language model never outputs text directly. At each step, a [[transformer]] doing [[language-modeling]] outputs a probability distribution over the vocabulary for the next token only: $P(t_i \mid t_{<i}, \mathbf{x})$, where $t_i$ is the output token at position $i$, $t_{<i} = (t_1, \ldots, t_{i-1})$ are the output tokens generated so far, and $\mathbf{x}$ is whatever the generation is conditioned on (the source sentence in translation, the prompt in text generation). **Decoding** is the procedure that turns this stream of next-token distributions into one concrete output sequence.

Decoding is a search problem because the quantity we actually care about is the probability of the whole output sequence, which the autoregressive factorization writes as a product of the per-step distributions:

$$
P(t_{1:m} \mid \mathbf{x}) = \prod_{i=1}^{m} P(t_i \mid t_{<i},\ \mathbf{x}).
$$

The ideal decoder would return the sequence maximizing this product, but over a vocabulary of size $V$ there are $V^m$ candidate sequences of length $m$. At $V = 30000$ and $m = 10$ that is already about $10^{44}$, so exhaustive search is out. Greedy decoding and beam search are the two standard ways to search this space with a bounded budget. Maximizing probability is not the only goal, though: for open-ended generation the alternative is to draw tokens from the distribution instead of searching for the most probable sequence, covered in [[sampling]].

## Greedy decoding

**Greedy decoding**, the simplest strategy, commits to the locally best token at every step:

$$
\hat{t}_i = \arg\max_{t}\ P(t \mid \hat{t}_{<i},\ \mathbf{x}).
$$

Greedy decoding is fast and deterministic, but a token that looks best on its own can lead into a globally worse sequence, and greedy can never back out of a commitment.

:::example Why greedy misses the better sentence
Translate "I have a cat" into French. The correct output is "J'ai un chat", where "J'" is the contraction of "Je" required before the vowel of "ai".

Suppose the model's first-step distribution is $P(\text{Je} \mid \mathbf{x}) = 0.5$ and $P(\text{J'} \mid \mathbf{x}) = 0.4$. Greedy commits to "Je". But French forbids "Je ai", so after "Je" the model must reach for a paraphrase, say $P(\text{possède} \mid \text{Je}, \mathbf{x}) = 0.3$. After "J'", by contrast, the continuation is almost forced: $P(\text{ai} \mid \text{J'}, \mathbf{x}) = 0.9$. Comparing the two-token prefixes:

$$
P(\text{Je possède} \mid \mathbf{x}) = 0.5 \times 0.3 = 0.15, \qquad
P(\text{J'ai} \mid \mathbf{x}) = 0.4 \times 0.9 = 0.36.
$$

The path through the *second-best* first token is more than twice as probable, but greedy decided at step 1 and never sees it. A beam of width 2 keeps both prefixes alive and finds "J'ai".
:::

## Keeping the best k hypotheses

Beam search softens greedy's commitment by carrying a set of the $k$ best partial sequences, called hypotheses. The set is the **beam** and $k$ is the **beam width**. Each step:

1. **Expand.** Extend each of the $k$ hypotheses with every vocabulary token, giving $k \times V$ candidates.

2. **Score.** Rank each candidate by its cumulative log probability:

   $$
   \log P(\hat{t}_{1:i}) = \sum_{j=1}^{i} \log P(\hat{t}_j \mid \hat{t}_{<j},\ \mathbf{x}).
   $$

   Working in log space replaces the running product with a running sum. A product of hundreds of factors below 1 would underflow floating point, while the equivalent sum of their logarithms stays comfortably representable.

3. **Prune.** Keep the $k$ best-scoring candidates as the new beam and discard the rest permanently.

4. **Finish.** A hypothesis that emits the end-of-sequence token `<eos>` is complete: it is set aside and no longer extended, and the beam continues with the remaining hypotheses. The search ends when all hypotheses have finished or hit a length limit.

The final output is the single best completed hypothesis: the one with the highest score, after the length normalization described below. Everything pruned along the way is gone for good, which is why beam search is a heuristic and not exact search.

![Beam search with width 2: at each step every kept hypothesis is extended, candidates are ranked by cumulative log probability, and all but the best two are pruned.|560](../../../assets/beam-search/beam-tree.svg)

With $k = 1$ beam search is exactly greedy decoding, and as $k$ grows it approaches exhaustive search at exponential cost. In between, it explores a useful slice of the space for roughly $k$ times the compute of greedy. Machine translation typically uses $k = 4$ to $8$. The original [[transformer]] was evaluated with beam width 4 plus a length penalty ([[attention-2017]]).

## Length penalty

Every score in the beam is negative, and that has a consequence worth deriving. Each factor is a probability, $P(\hat{t}_j \mid \hat{t}_{<j}, \mathbf{x}) \le 1$, so each term of the score satisfies $\log P(\cdot) \le 0$. The cumulative score can therefore only decrease as a hypothesis grows:

$$
\log P(\hat{t}_{1:i+1}) = \log P(\hat{t}_{1:i}) + \underbrace{\log P(\hat{t}_{i+1} \mid \hat{t}_{\le i},\ \mathbf{x})}_{\le\ 0} \ \le\ \log P(\hat{t}_{1:i}).
$$

Comparing raw scores across different lengths is then rigged: a hypothesis is punished for every extra token, even tokens the model was confident about, so the beam drifts toward outputs that end early.

:::example Two equally confident sentences, one unfairly ranked
Suppose the model assigns probability $0.8$ to every single token it picks, so it is exactly as sure of each word in both of these candidates. A 5-token sentence scores

$$
5 \times \log 0.8 \approx -1.12,
$$

while a 10-token sentence scores $10 \times \log 0.8 \approx -2.23$. The short sentence wins by a factor of two in log probability without being any better per word. It is only shorter. Dividing each score by its length repairs the comparison: both come out at $\log 0.8 \approx -0.22$ per token, and the tie is broken by content again.
:::

The repair in the example is the idea of the **length penalty**: compare hypotheses by a length-normalized score

$$
\mathrm{score}(\hat{t}_{1:m}) = \frac{1}{\mathrm{lp}(m)} \sum_{j=1}^{m} \log P(\hat{t}_j \mid \hat{t}_{<j},\ \mathbf{x}),
$$

where $\mathrm{lp}(m)$ grows with the length $m$. The plain choice $\mathrm{lp}(m) = m$ scores hypotheses by average log probability per token. In practice a softened form $\mathrm{lp}(m) = \left(\frac{5+m}{6}\right)^{\alpha}$ is common, with $\alpha \in [0, 1]$ interpolating between no normalization ($\alpha = 0$, the raw sum) and roughly full per-token averaging ($\alpha = 1$). The original [[transformer]] used this form with $\alpha = 0.6$ ([[attention-2017]]), a middle ground that stops the beam from truncating outputs without over-rewarding rambling ones.

Each hypothesis in the beam is its own generation-in-progress, so each carries its own decoder state. With a [[kv-cache]] that means $k$ caches, one reason wide beams get expensive in memory as well as compute.
