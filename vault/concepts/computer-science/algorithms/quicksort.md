---
title: Quicksort
type: concept
created: 2026-09-10
updated: 2026-09-10
tags: [theory, math]
status: draft
sources: ["src:ee634009e5"]
---

# Quicksort

[[merge-sort|Merge sort]] reaches $O(n\log n)$ but pays $\Theta(n)$ in extra space. **Quicksort** is the other divide-and-conquer sort, and it works **in place**.

The trade is in where the effort goes. Merge sort splits trivially, down the middle, and does all its work in the merge. Quicksort inverts that: it does all its work in the **split**, and then has nothing left to do afterwards.

## Partitioning

One step of quicksort is:

1. choose an element as the **pivot**;
2. **partition** the array so that everything smaller than the pivot is to its left and everything larger to its right, which puts the pivot in its final position;
3. recurse on the two parts, excluding the pivot.

There is no combine step. Once the pivot is placed it never moves again, and once both sides are sorted the whole array is.

```java
public void quickSort(int[] arr) {
    quickSort(arr, 0, arr.length - 1);
}

private void quickSort(int[] arr, int low, int high) {
    if (low < high) {
        int pivotIndex = partition(arr, low, high);
        quickSort(arr, low, pivotIndex - 1);
        quickSort(arr, pivotIndex + 1, high);
    }
}

private int partition(int[] arr, int low, int high) {
    int pivot = arr[high];        // the last element, for now
    int i = low - 1;              // everything up to i is smaller than the pivot
    for (int j = low; j < high; j++) {
        if (arr[j] < pivot) swap(arr, ++i, j);
    }
    swap(arr, i + 1, high);       // drop the pivot between the two groups
    return i + 1;
}

private void swap(int[] arr, int i, int j) {
    int temp = arr[i];
    arr[i] = arr[j];
    arr[j] = temp;
}
```

![An array being partitioned around a pivot, with smaller elements gathered to the left and larger to the right before the pivot is swapped into the gap.](../../../assets/quicksort/partitioning.png)

Correctness needs no induction beyond the obvious. Partitioning puts the pivot where it belongs in the final ordering, since exactly the elements that should precede it do. The two recursive calls then place everything else, and no later step can disturb the pivot because neither call touches it.

## The pivot decides everything

The cost depends entirely on how evenly the pivot splits the array, and the two extremes are far apart.

**Worst case.** If the pivot is always the smallest or largest element, one side is empty and the other holds everything but the pivot. With the last element as pivot, that is exactly what an already-sorted array produces:

$$
T(n) = \begin{cases}
d & n = 1 \\
T(n-1) + T(0) + cn & n > 1
\end{cases}
$$

which telescopes to $\Theta(n^2)$, no better than [[elementary-sorts|insertion sort]] and on the very input insertion sort handles best.

![The quicksort recursion when every pivot is extreme, producing a chain of n levels each doing linear work.](../../../assets/quicksort/worst-case.png)

**Best case.** If the pivot is always the median, both sides are half the array:

$$
T(n) = \begin{cases}
d & n = 1 \\
2T(n/2) + cn & n > 1
\end{cases}
$$

which is merge sort's recurrence exactly, giving $\Theta(n\log n)$.

![The quicksort recursion when every pivot is the median, producing a balanced tree of log n levels.](../../../assets/quicksort/best-case.png)

## Randomized quicksort

The worst case is not a rare accident; taking the last element as pivot makes sorted and reverse-sorted input, the two most common shapes real data arrives in, the two worst cases.

Choosing the pivot **at random** fixes this. It does not improve the worst case, which is still $\Theta(n^2)$, but it makes that case depend on the algorithm's coin flips rather than on the input. No arrangement of data is bad for randomized quicksort; it is only unlucky runs that are bad, and their probability falls off very fast.

The expected running time is $O(n\log n)$. The reason it holds is that a pivot does not need to be the median, only roughly central: a pivot in the middle half of the array already reduces the larger side to at most $\tfrac34 n$, and half of all choices do that, so a constant fraction of levels make real progress and the depth stays logarithmic in expectation.

With random pivots, in-place operation and good cache behaviour from its sequential scan, quicksort is usually faster in practice than merge sort despite the identical asymptotics. What it gives up is [[elementary-sorts|stability]], since partitioning swaps distant elements past each other.

:::note Not written up
The source states the $O(n\log n)$ expected bound and says outright that it does not yet know how to prove it. The proof is left open here.
:::

## Median of medians

Randomization avoids the worst case with high probability. Removing it altogether means actually finding a good pivot, and the **median of medians** algorithm does so in guaranteed linear time: split into groups of five, take each group's median, then recursively take the median of those medians.

That pivot is guaranteed to be better than at least $30\%$ and worse than at least $30\%$ of the elements, which bounds the split and makes quicksort $\Theta(n\log n)$ in the **worst** case. The constant factor is poor enough that the guarantee is mostly of theoretical interest, and randomized pivots are what implementations use.

:::note Not written up
The source opens this section with the observation that the median would be the ideal pivot and that finding it quickly is not trivial, and stops there. The algorithm and its analysis are left open.
:::
