---
title: Knapsack
type: concept
created: 2026-09-10
updated: 2026-09-10
tags: [theory, math, optimization]
status: draft
sources: ["src:6e8287b823"]
---

# Knapsack

> Given items each with a weight and a value, choose which to pack so as to maximize total value while keeping total weight within the knapsack's limit.

![A knapsack beside a set of items each labelled with a weight and a value, only some of which fit.](../../../assets/knapsack/knapsack.png)

Four variants recur, differing only in how many copies of an item may be taken:

- **0/1 knapsack**: each item taken at most once. The basic case, and the one below.
- **Unbounded**: any item any number of times.
- **Bounded**: each item up to a stated limit.
- **Fractional**: any fraction of an item, which is the one case a greedy algorithm solves exactly.

[[subset-sum|Subset sum]] is the special case where each item's value equals its weight and the goal is to hit a target exactly rather than maximize.

Formally, given a weight limit $W$ and $n$ items with weights $w_i \in \mathbb{N}$ and values $p_i \in \mathbb{N}$, find $I \subseteq \{1,\dots,n\}$ with

$$
\sum_{i \in I} w_i \leq W
\qquad \text{maximizing} \qquad
\sum_{i \in I} p_i
$$

Trying every subset costs $O(2^n)$. Discarding items heavier than $W$ first costs $O(n)$ and prunes a little, and also gives two easy bounds on the optimum, since the best single item is always available and no solution can beat taking everything:

$$
p_{\max} \;\leq\; \sum_{i \in OPT} p_i \;\leq\; \sum_{i=1}^{n} p_i \;\leq\; n \cdot p_{\max}
$$

## Greedy does not work

The instinctive approach is to take the best item first, by some measure. Three measures suggest themselves: highest value, lowest weight, or highest value-to-weight ratio.

![Items being packed by taking the highest value-to-weight ratio first until the knapsack is full.](../../../assets/knapsack/greedy-ratio.png)

Each has a counterexample.

:::example Two failures
Take $W$ items of weight $1$ and value $1$, plus one item of weight $W$ and value $2$, with a limit of $W$.

| Item | Weight | Value |
| --- | --- | --- |
| $1 \ldots W$ | $1$ | $1$ |
| $W+1$ | $W$ | $2$ |

The optimum takes all $W$ light items, for a value of $W$. **Highest value first** takes the heavy item instead, filling the knapsack for a value of $2$.

Now take two items, with a limit of $W$:

| Item | Weight | Value | Ratio |
| --- | --- | --- | --- |
| $1$ | $1$ | $1$ | $1$ |
| $2$ | $W$ | $W-1$ | $1 - \tfrac{1}{W}$ |

The optimum takes the second item alone, for $W-1$. **Lowest weight first** takes the first item, after which the second no longer fits, for a value of $1$. **Best ratio first** does the same, since item 1's ratio is higher.
:::

Greedy does solve the **fractional** variant exactly, because a fraction of the best-ratio item can always fill the remaining space. It is the indivisibility that breaks it.

## The dynamic program

A first attempt at a subproblem is to ask, for each prefix of items, weight and value, whether that combination is achievable:

$$
T(i, w, p) = \begin{cases} 1 & \text{some subset of the first } i \text{ items weighs } w \text{ and is worth } p \\ 0 & \text{otherwise}\end{cases}
$$

That is a table of size $n \times W \times P$, and it is wasteful. For a fixed $i$ and $w$ there is no reason to record every achievable value when only the **largest** matters.

So let $P(i, w)$ be the greatest value obtainable from the first $i$ items within weight $w$. For item $i$ there are two choices:

- **leave it**, and the best is whatever the first $i-1$ items managed within the same weight, $P(i-1, w)$;
- **take it**, gaining $p_i$ and leaving $w - w_i$ for the rest, so $p_i + P(i-1, w - w_i)$.

Guarding against an item too heavy to fit,

$$
P(i, w) = \begin{cases}
P(i-1, w) & w_i > w \\
\max\big(P(i-1, w),\; p_i + P(i-1, w - w_i)\big) & \text{otherwise}
\end{cases}
$$

with $P(0, w) = 0$ and $P(i, 0) = 0$.

```java
public int maxProfit(int[] weights, int[] values, int weightLimit) {
    int n = weights.length;
    int[][] dp = new int[n + 1][weightLimit + 1];

    for (int i = 1; i <= n; i++) {
        for (int w = 1; w <= weightLimit; w++) {
            if (weights[i - 1] > w) {
                dp[i][w] = dp[i - 1][w];                       // does not fit
            } else {
                dp[i][w] = Math.max(dp[i - 1][w],
                                    values[i - 1] + dp[i - 1][w - weights[i - 1]]);
            }
        }
    }
    return dp[n][weightLimit];
}
```

![The knapsack table indexed by item and weight, each cell holding the best value achievable.](../../../assets/knapsack/profit-table.png)

## Pseudo-polynomial

The table is $n \times W$, so the cost is $O(nW)$. That looks polynomial and is not, which is the point worth understanding.

The **input length** is not $W$ but roughly $n + \log W$, since a weight limit is a number and takes $\log W$ bits to write down. So $O(nW)$ is exponential in the number of bits describing $W$. An algorithm polynomial in the numeric **value** of an input rather than its **length** is called **pseudo-polynomial**, and knapsack is [[np-completeness|NP-complete]] despite having one.

The distinction is not academic. With $W = n^c$ the algorithm is genuinely polynomial; with $W = 2^n$, which fits in $n$ bits, it is exponential.

### Turning the table around

Nothing forces weight to be the second axis. Let $G(i, p)$ be the **minimum weight** needed to reach value exactly $p$ using the first $i$ items:

$$
G(i, p) = \begin{cases}
\min\big(G(i-1, p),\; w_i + G(i-1, p - p_i)\big) & p \geq p_i \\
\min\big(G(i-1, p),\; w_i\big) & \text{otherwise}
\end{cases}
$$

with $G(0,0) = 0$ and $G(0,p) = \infty$ for $p > 0$, since no value is reachable with no items. The answer is the largest $p$ whose minimum weight fits the limit.

That table is $n \times P$ where $P = \sum_i p_i$, so the cost is $O(nP)$: pseudo-polynomial again, in the values instead of the weights. Which orientation is cheaper depends on the instance, and having both is what the approximation below exploits.

![The knapsack table indexed by item and value, each cell holding the least weight needed.](../../../assets/knapsack/weight-table.png)

:::warning Infinity as `Integer.MAX_VALUE` overflows
The base case $G(0,p) = \infty$ is naturally written `Integer.MAX_VALUE`, and the recurrence then computes `weights[i-1] + dp[i-1][p - values[i-1]]`, which wraps to a large negative number and looks like the cheapest option available. Use `Integer.MAX_VALUE / 2` as the sentinel, or guard the addition, exactly as in [[shortest-path|Bellman-Ford]].
:::

## Approximation

Since no polynomial exact algorithm is expected, the question becomes how close a polynomial one can get.

The $O(nP)$ formulation gives the handle: its cost is driven by the number of distinct values, so **reducing** that number reduces the cost. Round every value down to a multiple of some $k$:

$$
\hat{p}_i = k \left\lfloor \frac{p_i}{k} \right\rfloor
$$

With $k = 10$, values $(112, 78, 1001, 237)$ become $(110, 70, 1000, 230)$. Only every $k$-th column is now reachable, so the table shrinks to $n \times \tfrac{P}{k}$ and the cost to $O(n \tfrac{P}{k})$.

Two facts make the error analysable. Rounding loses less than $k$ per item, $\hat{p}_i \leq p_i \leq \hat{p}_i + k$, and the weights are untouched, so **exactly the same subsets fit**. Every solution the approximation returns is therefore a legal solution to the original problem, merely perhaps not the best one.

Writing $\overline{OPT}$ for the approximation's choice and $OPT$ for the true optimum, $\overline{OPT}$ maximizes the *rounded* value, so it beats $OPT$ on that measure:

$$
\begin{align*}
P(\overline{OPT}) &= \sum_{i \in \overline{OPT}} p_i \;\geq\; \sum_{i \in \overline{OPT}} \hat{p}_i \\
&\geq \sum_{i \in OPT} \hat{p}_i \;\geq\; \sum_{i \in OPT} (p_i - k) \\
&= P(OPT) - |OPT| \cdot k \;\geq\; P(OPT) - nk
\end{align*}
$$

and since $P(OPT) \geq p_{\max}$,

$$
P(\overline{OPT}) \;\geq\; P(OPT)\left(1 - \frac{nk}{p_{\max}}\right) = (1 - \varepsilon) \, P(OPT)
$$

So the accuracy is a **dial**. Choosing

$$
k = \frac{\varepsilon \cdot p_{\max}}{n}
$$

guarantees a result within a factor $1 - \varepsilon$ of optimal. With $n = 10$ items, $p_{\max} = 1000$ and a target of $\varepsilon = 0.1$, that is $k = 10$: round to multiples of ten and never lose more than $10\%$.

Substituting back, and using $P \leq n \cdot p_{\max}$:

$$
O\!\left(n \cdot \frac{P}{k}\right)
= O\!\left(\frac{n^2 P}{\varepsilon \, p_{\max}}\right)
= O\!\left(\frac{n^3}{\varepsilon}\right)
$$

polynomial in $n$ for any fixed $\varepsilon$, with the cost rising as the tolerance tightens. A scheme of this shape, polynomial in both the input size and $1/\varepsilon$, is a **fully polynomial-time approximation scheme**, and not every NP-hard problem admits one.

:::note Not written up
The source marks a section on knapsack and P versus NP as a todo, noting that knapsack and subset sum are both NP-complete and reduce to each other and to SAT, so a genuinely polynomial algorithm for either would give $P = NP$. The reductions are left open here; [[np-completeness]] covers the general machinery.
:::
