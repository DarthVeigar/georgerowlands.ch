---
title: Data Streams
type: concept
created: 2026-09-11
updated: 2026-09-11
tags: [theory, probability, math]
status: draft
sources: ["src:80c3c9be36"]
---

# Data Streams

Every algorithm so far has assumed the input sits in memory and can be read as often as needed. A **data stream** breaks both assumptions: elements arrive continuously, the total is unbounded, and the distribution shifts over time. Google's query log, a click feed and a sensor network are all streams.

![A stream processor receiving tuples from several input ports at high rate, with limited working memory beside it.](../../../assets/data-streams/stream-model.png)

Two constraints follow, and together they define the field:

- **one pass**: an element not stored when it arrives is gone;
- **sublinear memory**: the stream does not fit, in main memory or on disk.

So exact answers are usually out of reach, and the response is to **sample** the stream or to **approximate** the answer with a sketch, trading accuracy for space. Both are on this page and the pages it links to.

## Sampling

Keeping a representative subset sounds easy and is the first place intuition fails. Retaining the most recent $100$ elements is not a sample of the stream, it is a sample of *now*, and any question about the stream as a whole will be answered wrongly.

Two sampling goals are worth separating:

- a **fixed proportion**, say $10\%$ of everything;
- a **fixed size**, say exactly $100$ elements, however long the stream runs.

![Two kinds of sample drawn from a stream: a constant fraction of all elements, and a constant number of them.](../../../assets/data-streams/sample-kinds.png)

The fixed proportion has an obvious flaw in each direction. On a short stream $10\%$ may not be enough to compute anything; on an unbounded one, $10\%$ of infinity is still infinity and eventually will not fit either.

### Sampling elements is the wrong unit

Take a stream of `(user, query, time)` tuples and the question: **what fraction of queries does a user issue more than once?**

The naive sample keeps each arriving tuple with probability $\tfrac{1}{10}$, as though rolling a ten-sided die. It is a perfectly uniform sample of *tuples*, and it answers this question wrongly.

Suppose each user issues $s$ queries once and $d$ queries twice, so $s + 2d$ queries in total and the true answer is

$$
\frac{d}{s + 2d}
$$

Now look at what survives sampling. Single queries appear about $\tfrac{s}{10}$ times, and the copies of duplicated queries about $\tfrac{2d}{10}$ times. But a duplicate is only *visible* as a duplicate when **both** copies are sampled, which happens with probability $\tfrac{1}{10} \cdot \tfrac{1}{10}$, so only about $\tfrac{d}{100}$ pairs survive. The estimate is therefore

$$
\frac{d/100}{(s + 2d)/10} = \frac{d}{10s + 20d}
$$

which is the true answer divided by ten. Sampling one in ten tuples samples one in a hundred **pairs**, and the question was about pairs.

### Sampling the key instead

The fix is to sample the unit the question is about. Hash the **user** into ten buckets and keep every tuple whose user lands in bucket one. That still yields $10\%$ of the tuples, and now every query of a sampled user is present, so duplicates are visible and the estimate is unbiased.

Adjusting the rate is then a matter of how many buckets to accept: $h(\text{user}) \leq 2$ gives a $20\%$ sample.

The general rule is worth stating on its own, because it recurs well beyond streams: **sample the entity the query groups by**, not the records. The same trap catches anyone who samples rows of a log and then asks a question about sessions.

:::note An open question from the source
The source marks the bucket approach with a note wanting the probabilities worked out as in its exercises. That is left open here.
:::

## Reservoir sampling

For a **fixed size** sample the requirement is sharper: after $t$ elements have gone past, each of them should be in the sample with probability exactly $\tfrac{s}{t}$, where $s$ is the sample size. Since $t$ grows without bound and the sample does not, the probability has to fall as the stream runs, which means the algorithm must keep evicting.

**Reservoir sampling** does it in one pass and $O(s)$ memory:

1. keep the first $s$ elements;
2. when the $t$-th element arrives, keep it with probability $\tfrac{s}{t}$, and if kept, evict one of the $s$ current members chosen uniformly at random. Otherwise discard it.

![A fixed-size reservoir into which new elements flow, displacing existing ones at random to make room.](../../../assets/data-streams/reservoir.png)

The name is the picture: a reservoir of fixed capacity, into which fresh water flows and out of which some old water must spill.

:::proof Every element survives with probability $s/t$
By induction on $t$.

**Hypothesis.** After $t$ elements, each one seen so far is in the sample with probability $\tfrac{s}{t}$.

**Step.** The $(t+1)$-th element arrives. An element already in the sample stays there in two disjoint cases: the newcomer is rejected, or it is accepted but evicts somebody else.

$$
\underbrace{\left(1 - \frac{s}{t+1}\right)}_{\text{newcomer rejected}} + \underbrace{\frac{s}{t+1} \cdot \frac{s-1}{s}}_{\text{accepted, evicts another}} = 1 - \frac{s}{t+1} + \frac{s-1}{t+1} = \frac{t}{t+1}
$$

Combining with the hypothesis, the probability that a given earlier element is still in the sample after $t+1$ arrivals is

$$
\frac{s}{t} \cdot \frac{t}{t+1} = \frac{s}{t+1}
$$

which is the hypothesis at $t+1$. The newcomer itself is kept with probability $\tfrac{s}{t+1}$ by construction, so every element satisfies the same bound.
:::

The telescoping is the whole trick: each element's survival probability is multiplied by $\tfrac{t}{t+1}$ at every subsequent step, and that product collapses to exactly the decay the uniformity requirement asks for.

## Where this goes next

Sampling keeps a subset of the data and answers questions from it. The alternative is to keep no elements at all and maintain a **sketch**, a small summary from which the answer can be estimated. Three of those follow:

- [[sliding-window-counting]] estimates counts over the most recent $N$ elements in $O(\log^2 N)$ space;
- [[bloom-filters]] tests membership against a set too large to store;
- [[counting-distinct-elements]] estimates how many distinct values a stream contained.

:::note Not written up
The source's final section asks how to find **frequent items** in a sliding window, defined by a threshold, and stops after stating the question. It is left open here.
:::
