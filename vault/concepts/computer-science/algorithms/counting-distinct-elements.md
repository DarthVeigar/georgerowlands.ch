---
title: Counting Distinct Elements
type: concept
created: 2026-09-11
updated: 2026-09-11
tags: [theory, probability, math]
status: draft
sources: ["src:80c3c9be36"]
---

# Counting Distinct Elements

> How many **distinct** values has a [[data-streams|stream]] contained?

Distinct products sold, distinct visitors, distinct source addresses. Exactly answering it means remembering every value seen, which is the one thing a stream algorithm cannot afford.

## Flajolet-Martin

The estimate comes from a neat observation: rare events are informative about how many trials have occurred.

Hash each arriving element to a bit position, with an **exponentially** decaying distribution, so a half of all elements map to position $1$, a quarter to position $2$, an eighth to position $3$, and $2^{-k}$ to position $k$. Set that bit and keep only the resulting bitstring.

Position $k$ being set means an event of probability $2^{-k}$ has occurred, and that becomes likely once roughly $2^k$ **distinct** elements have been hashed. Repeats are free: the same value hashes to the same position and sets an already-set bit, which is what makes the estimate count distinct values rather than arrivals.

So if $R$ is the position of the lowest $0$ bit, the run of $1$s below it suggests

$$
\text{distinct elements} \approx \frac{2^R}{C}
$$

for a correction constant $C$.

:::info The usual presentation
The standard statement of the algorithm uses a **uniform** hash and counts the number of **trailing zeros** in each hash value, tracking the maximum. That is the same idea: a hash with $k$ trailing zeros has probability $2^{-k}$, so seeing one suggests about $2^k$ distinct inputs. The exponential-hash framing above and the trailing-zero framing are two ways of describing one mechanism.
:::

A single bitstring is very noisy, since $R$ moves in whole powers of two and one lucky hash shifts the estimate by a factor of two. Running $k$ independent hash functions and averaging the positions $R$ before exponentiating gives $2^b/C$ for the average $b$, which is steadier.

The memory is the attraction: $k$ hash functions over a stream of $N$ distinct values need $O(k \log N)$ bits, against the $O(N)$ of a hash table.

:::warning Averaging the exponents is not enough
Plain averaging is biased, and the bias is not small, because the estimator is exponential in the quantity being averaged. Averaging $2^R$ directly is worse still: one large $R$ dominates the mean.

The standard remedy is **median of means**: split the hash functions into groups, average within each group, and take the median of the group averages. The median resists the outliers that the mean chases, while the averaging within groups reduces variance. HyperLogLog, the algorithm in practical use today, refines this further with a harmonic mean and small-cardinality corrections, and estimates cardinalities into the billions from a few kilobytes.
:::

## Moments

Distinct-element counting turns out to be one case of a family.

Let $A$ be the set of distinct values in a stream and $m_i$ the number of times value $i$ occurs. The **$k$-th moment** is

$$
\sum_{i \in A} (m_i)^k
$$

:::example Reading the first three
For $S = [x, y, x, y, z, z, z, x, z]$ the counts are $m_x = 3$, $m_y = 2$ and $m_z = 4$, so the second moment is

$$
3^2 + 2^2 + 4^2 = 29
$$
:::

The low moments are all familiar quantities in disguise:

- the **0th moment** counts the distinct elements, since $m_i^0 = 1$ for every value present. That is exactly the problem above;
- the **1st moment** is the stream's length, $|S|$, since the counts simply sum;
- the **2nd moment** measures how **uneven** the distribution is, and is called the **surprise number**.

:::example Why the second moment is a surprise number
Two streams of the same length, each over eleven distinct values, with counts

$$
[10, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9] \quad\text{and}\quad [90, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
$$

Both total $100$ elements, so their first moments are identical and the mean count is the same. Their second moments are $910$ and $8110$.

Squaring is what separates them: it punishes concentration, so an even spread scores low and a stream dominated by one value scores high. A first moment cannot see the difference at all.
:::

:::note Not written up
The source opens a section on the **AMS method**, an unbiased estimator for the $k$-th moment, and records only "confused by the algorithm" in place of it. It is left open here rather than filled in.
:::
