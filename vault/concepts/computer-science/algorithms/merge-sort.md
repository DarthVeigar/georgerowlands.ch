---
title: Merge Sort
type: concept
created: 2026-09-10
updated: 2026-09-10
tags: [theory, math]
status: draft
sources: ["src:a62b2280b4"]
---

# Merge Sort

[[searching|Binary search]] gets its speed from halving, and [[elementary-sorts|the quadratic sorts]] never halve anything. Applying divide and conquer to sorting gives **merge sort**, the first $O(n\log n)$ algorithm most people meet.

The idea is short. Split the array in two, sort each half **recursively**, then **merge** the two sorted halves into one. Recursion bottoms out at arrays of length one, which are sorted already.

The merge is where the work happens, and it is easy because both inputs are sorted: compare the two front elements, take the smaller, and repeat. Whichever side runs out first, the remainder of the other is already in order and is copied across.

![The merge sort recursion tree, splitting the array down to single elements and merging pairs back up level by level.](../../../assets/merge-sort/merge-sort.png)

```java
public void mergeSort(int[] arr) {
    int[] temp = new int[arr.length];        // allocated once, not per call
    mergeSort(arr, temp, 0, arr.length);
}

private void mergeSort(int[] arr, int[] temp, int left, int right) {
    if (right - left > 1) {
        int middle = left + (right - left) / 2;
        mergeSort(arr, temp, left, middle);
        mergeSort(arr, temp, middle, right);
        merge(arr, temp, left, middle, right);
    }
}

private void merge(int[] arr, int[] temp, int left, int middle, int right) {
    int i = left, j = middle, k = left;
    while (i < middle && j < right) {
        if (arr[i] <= arr[j]) temp[k++] = arr[i++];   // <= rather than <, so the sort is stable
        else                  temp[k++] = arr[j++];
    }
    while (i < middle) temp[k++] = arr[i++];          // whatever is left of the left half
    while (j < right)  temp[k++] = arr[j++];          // or of the right half

    for (int l = left; l < right; l++) arr[l] = temp[l];
}
```

Two details in the merge are load-bearing. Allocating `temp` once in the wrapper rather than inside each recursive call avoids $O(n)$ allocations, and comparing with `<=` rather than `<` takes from the **left** half when the fronts are equal, which is what makes merge sort [[elementary-sorts|stable]].

## Analysis

Merge sort is **not in-place**. The temporary array costs $\Theta(n)$ extra space, and that is the price paid for the speed.

Because it is not in-place, counting swaps makes no sense; the quantities are **comparisons** and **copies**.

Each level of the recursion tree merges a total of $n$ elements, and each merge copies them into `temp` and back, so a level costs $2n$ copies. The tree has $\log n$ levels, giving about $2n\log n$ copies. Comparisons are fewer, since merging two runs totalling $k$ elements needs at most $k-1$ comparisons, so at most $n-1$ per level and about $(n-1)\log n$ overall.

Formally, taking $n = 2^k$ to avoid rounding, the [[solving-recurrences|recurrence]] is

$$
T(n) = \begin{cases}
d & n = 1 \\
2T(n/2) + cn & n > 1
\end{cases}
$$

with $d$ the cost of a length-one array and $cn$ the cost of merging two halves. This is the master theorem's case 2, with $a = 2$, $b = 2$ and $c_{\text{crit}} = \log_2 2 = 1$ matching the linear merge, so

$$
T(n) = \Theta(n\log n)
$$

## The lower bound for comparison sorting

Merge sort is asymptotically **optimal** among algorithms that sort by comparing elements, and the proof reuses the decision tree from [[searching]].

:::proof Comparison sorting is $\Omega(n\log n)$
Model any comparison-based sorting algorithm as a decision tree. Each internal node is one comparison with two outcomes, so the tree is binary. Each leaf is one permutation the algorithm can output, and running the algorithm is a root-to-leaf path whose length is the number of comparisons made.

The algorithm must be able to produce **every** ordering, since any of them could be the answer, and there are $n!$ orderings of $n$ items. A binary tree of height $h$ has at most $2^h$ leaves, so

$$
n! \;\leq\; \text{leaves} \;\leq\; 2^h
$$

Taking logarithms, $h \geq \log_2(n!)$. By Stirling's approximation $\log_2(n!) = \Theta(n \log n)$, so the worst-case comparison count is $\Omega(n\log n)$.
:::

![A decision tree for a comparison sort, each internal node a comparison and each leaf one of the possible orderings.](../../../assets/merge-sort/decision-tree.png)

So merge sort cannot be beaten in time by any comparison-based method, only matched. It can be beaten in **space**, which is what [[quicksort]] does, and it can be beaten in time by algorithms that do not compare at all, which is what [[counting-sort]] does by assuming something extra about the data.

:::note Two variants not written up
The source names both and develops neither, and they are left open here.

**Bottom-up merge sort** replaces the recursion with iteration, merging runs of length $1$, then $2$, then $4$, which avoids the call stack entirely.

**Natural merge sort** exploits runs that are already sorted in the input rather than starting from length one, so nearly-sorted data costs far less.
:::
