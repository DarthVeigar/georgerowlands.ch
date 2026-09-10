---
title: Searching
type: concept
created: 2026-09-10
updated: 2026-09-10
tags: [theory, math]
status: draft
sources: ["src:594e9407ba"]
---

# Searching

> Given a collection $A$ of $n$ items and a target $x$, find an index $i$ with $A[i] = x$, or report $-1$ if $x$ does not occur.

How fast this can be done depends entirely on whether the collection has **structure**. An unsorted array offers nothing to exploit and admits no better than looking at everything; a sorted one lets each comparison discard half the remaining candidates. The gap between the two is the difference between $n$ and $\log n$, and it is what makes sorting worth its own cost.

## Linear search

With no structure, the only option is to look at each item in turn.

```java
public int linearSearch(int[] arr, int target) {
    for (int i = 0; i < arr.length; i++) {
        if (arr[i] == target) return i;
    }
    return -1;
}
```

![An animation stepping through an array one element at a time until the target is found.](../../../assets/searching/linear-search.gif)

Correctness is immediate: if the target is present the loop reaches it, and if not the loop exhausts the array and reports $-1$.

Counting comparisons, the worst case is a target that is absent, forcing all $n$ checks, so the cost is $O(n)$, which is what the name refers to. The best case is a target sitting first, at $O(1)$. As a [[solving-recurrences|recurrence]],

$$
T(n) \leq \begin{cases}
c & n = 1 \\
T(n-1) + c & n > 1
\end{cases}
$$

which telescopes to $T(n) \leq cn$.

### It cannot be beaten

Linear search is not merely reasonable, it is **optimal** for unstructured data.

:::proof The lower bound is $\Omega(n)$
Suppose an algorithm inspects only $n-1$ of the items and reports that the target is absent. The one item it never looked at could have been the target, so the report is unjustified. Any correct algorithm must therefore inspect all $n$ items in the worst case.
:::

So unstructured search is $\Theta(n)$, and nothing clever helps.

:::info Except with a quantum computer
**Grover's algorithm** searches an unstructured collection in $O(\sqrt{n})$ queries, using superposition to test many candidates at once. The classical bound above is not violated, because Grover's is not a classical algorithm and does not inspect items one at a time.

The speedup is only quadratic, which is the reason it does not collapse hard problems: applying it to a search space of size $2^n$ gives $2^{n/2}$, still exponential. NP-complete problems stay out of reach.
:::

## Binary search

If the array is **sorted**, meaning $A[i] \leq A[i+1]$ for every $i$, each comparison carries far more information. Compare the target with the middle element:

1. equal, and the search is over;
2. smaller, so the target can only be in the left half;
3. larger, so it can only be in the right half.

Either way half the array is eliminated, and repeating on what remains is a divide-and-conquer search.

```java
public int binarySearch(int[] arr, int target) {
    int low = 0, high = arr.length - 1;
    while (low <= high) {
        int mid = low + (high - low) / 2;      // written this way so low + high cannot overflow
        if (arr[mid] == target) return mid;
        else if (arr[mid] < target) low = mid + 1;
        else high = mid - 1;
    }
    return -1;
}
```

![An animation comparing linear search stepping through an array against binary search halving the remaining range each time.](../../../assets/searching/binary-search.gif)

Writing `mid` as `low + (high - low) / 2` rather than `(low + high) / 2` matters on large arrays: the naive form can overflow a 32-bit `int` when both indices are large, a bug that famously sat undetected in the JDK for years.

Taking $n = 2^k$ to avoid rounding, the recurrence is

$$
T(n) \leq \begin{cases}
c & n = 1 \\
T(n/2) + d & n > 1
\end{cases}
$$

where $d$ is the cost of one comparison and halving.

:::proof $T(n) \leq d\log n + c$ for $n = 2^k$, $k \geq 0$
**Base case**, $k = 0$ so $n = 1$: $T(1) \leq c = d\log 1 + c$, since $\log 1 = 0$.

**Inductive step**, assuming the claim at $n = 2^k$:

$$
\begin{align*}
T(2^{k+1}) &\leq T(2^k) + d \\
&\leq d\log(2^k) + c + d \\
&= dk + c + d \\
&= d(k+1) + c \\
&= d\log(2^{k+1}) + c
\end{align*}
$$

So binary search is $O(\log n)$.
:::

### It cannot be beaten either

:::proof The lower bound is $\Omega(\log n)$
Model any comparison-based search as a **decision tree**. Each internal node is one comparison with a true or false outcome, so the tree is binary, and each leaf is one possible answer the algorithm can give. Running the algorithm is walking a root-to-leaf path, and the worst-case number of comparisons is the tree's **height**.

There are $n+1$ possible answers: the $n$ positions, plus "not present". A binary tree of height $h$ has at most $2^h$ leaves, so

$$
n + 1 \;\leq\; \text{leaves} \;\leq\; 2^h
$$

giving $h \geq \log_2(n+1)$. Any correct algorithm needs at least that many comparisons in the worst case.
:::

![A decision tree for binary search on a small array, each internal node a comparison and each leaf one of the possible answers.](../../../assets/searching/decision-tree.png)

So structured search is $\Theta(\log n)$, and the same decision-tree argument, applied to the $n!$ possible orderings rather than $n+1$ possible answers, gives the [[merge-sort|lower bound for sorting]].

Binary search does more than find things. Searching for a value that is absent leaves `low` at the position where it **would** go, which is exactly what an insertion into a sorted array needs, and what binary insertion sort uses to cut its comparison count.

:::note Not yet written up
The source names two further variants and leaves both at a line. **Interpolation search** guesses where the target should be rather than always halving, which helps when the values are uniformly distributed. **Exponential search** doubles a bound until it overshoots and then binary searches inside it, and the source asks whether it is the same as jump search. Both are left open here.
:::
