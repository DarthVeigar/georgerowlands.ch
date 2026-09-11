---
title: Sliding Window Counting
type: concept
created: 2026-09-11
updated: 2026-09-11
tags: [theory, math]
status: draft
sources: ["src:80c3c9be36"]
---

# Sliding Window Counting

Questions about a [[data-streams|stream]] are usually about its **recent** past: sales this week, errors this hour, clicks in the last thousand impressions. That is a **sliding window** of the last $N$ elements, and the window moves with every arrival.

![A stream with a window of fixed width covering its most recent elements, sliding forward as new elements arrive.](../../../assets/sliding-window-counting/sliding-window.png)

Take a binary stream, one bit per event, and the question:

> How many $1$s are among the last $k$ elements, for any $k \leq N$?

Amazon asking how often a product sold in its last $k$ sales is exactly this, with $1$ for a sale of that product and $0$ otherwise.

Storing the window outright answers it exactly in $N$ bits. That is fine for one stream and hopeless for a million of them, which is the situation that motivates everything below.

## Why two counters are not enough

The cheapest possible sketch keeps $A$, the number of $1$s seen since the stream began, and $B$, the number of $0$s, and scales to the window:

$$
N \cdot \frac{A}{A + B}
$$

This assumes the stream is **uniform** over time, and streams rarely are. Ice cream sales estimated this way are badly wrong in both January and July, because the historical ratio says nothing about the current window. What is needed is a sketch that stays faithful to *recent* structure without storing it.

## DGIM

The **DGIM** method answers the query to within a bounded relative error, using $O(\log^2 N)$ bits and assuming nothing about the distribution.

Each position carries a timestamp, and timestamps are stored modulo $N$, which is enough to locate anything inside the window and costs $\log N$ bits rather than unboundedly many.

The window is partitioned into **blocks**, each recording:

- the **timestamp of its right end**, at $\log N$ bits;
- the **number of $1$s it contains**, constrained to be a power of two, so only the exponent is stored, at $\log \log N$ bits.

Four rules keep the structure small:

1. a block's count of $1$s is a power of two;
2. there are **one or two** blocks of each size;
3. blocks do not overlap;
4. sizes are non-decreasing going back in time, so older blocks are never smaller than newer ones;
5. a block is dropped once its right end falls out of the window.

![A binary stream partitioned into blocks whose sizes grow as powers of two towards the older end of the window.](../../../assets/sliding-window-counting/dgim-blocks.png)

Rules 1 and 2 bound the count. Sizes double and at most two blocks share each size, so there are $O(\log N)$ blocks, each costing $O(\log N)$ bits, giving $O(\log^2 N)$ in total. The exponential growth is what makes it work: **recent** history is recorded in fine-grained blocks and the distant past is summarized coarsely, which is exactly the resolution the question needs.

### Updating

A $0$ changes nothing. A $1$ triggers:

1. create a new block of size $1$ holding it, stamped with the current time;
2. if there are now three blocks of size $1$, merge the **two oldest** into one block of size $2$;
3. repeat upwards: three blocks of any size means merging the two oldest of that size.

![Three blocks of equal size being merged into one of double the size, cascading up through the larger sizes.](../../../assets/sliding-window-counting/dgim-update.png)

Merging is why the counts stay powers of two, and the cascade terminates because each merge halves the number of blocks at that size.

### Querying

To estimate the $1$s in the last $k$ elements, sum the sizes of every block fully inside the window and add **half** the size of the oldest block that straddles the boundary.

Half is a guess, and it is where the error comes from: the structure records how many $1$s that block holds but not *where* in the block they fall, so how many are still inside the window is unknown.

:::proof The relative error is under 50%
Let the straddling block have size $2^r$. The estimate contributes $2^{r-1}$ for it, so the error is at most $2^{r-1}$, the case where all or none of its $1$s remain.

By rule 4 there is at least one block of every smaller size, all fully inside the window, contributing at least

$$
1 + 2 + 4 + \cdots + 2^{r-1} = 2^r - 1
$$

to the true count. So the relative error is at most

$$
\frac{2^{r-1}}{2^r - 1}
$$

which is just under $\tfrac12$, and approaches it as $r$ grows.
:::

### Buying accuracy with space

Fifty percent is a weak guarantee, and it is tunable. Allowing $x-1$ or $x$ blocks of each size, rather than one or two, shrinks the straddling block relative to what sits inside the window, and the error falls to at most $\tfrac{1}{x}$.

The cost is proportional: more blocks per size means more blocks to store. That dial between error and memory is the characteristic shape of a streaming sketch, and it recurs in [[bloom-filters]] and [[counting-distinct-elements]].

:::note Open questions from the source
The source asks for a worked worst case exhibiting the 50% error, and raises a confusion about the end timestamp, observing that a block whose end is more than $N$ old would already have been dropped. Both are left open here.
:::
