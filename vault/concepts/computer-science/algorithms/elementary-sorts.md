---
title: Elementary Sorts
type: concept
created: 2026-09-10
updated: 2026-09-10
tags: [theory, math]
status: draft
sources: ["src:dadffed23e"]
---

# Elementary Sorts

[[searching|Binary search]] is fast only on sorted data, which raises the prior question of how the data got sorted.

> Given a collection $A$ of $n$ items, find a permutation of them with $A[0] \leq A[1] \leq \cdots \leq A[n-1]$.

The three algorithms here are all $O(n^2)$ and all superseded in practice by [[merge-sort]] and [[quicksort]]. They are worth working through anyway, because each one is the previous one's **loop invariant** read differently, which is the cleanest small demonstration of designing an algorithm from the property it is meant to maintain.

Checking whether an array is already sorted is the natural starting point, and it is the inner comparison of everything below:

```java
public boolean isSorted(int[] arr) {
    for (int i = 0; i < arr.length - 1; i++) {
        if (arr[i] > arr[i + 1]) return false;
    }
    return true;
}
```

:::warning O, Omega and Theta are not best, worst and average
Sorting tables often label the best case $\Omega$, the worst case $O$ and the tight case $\Theta$. That is a conflation of two independent things, as [[computational-complexity]] sets out: $O$, $\Omega$ and $\Theta$ bound a function from above, below, or both, while best and worst case choose **which input** the function measures. A worst-case running time has a lower bound just as a best-case one does.

The tables below therefore say best and worst case in words, and use $O$, $\Omega$ and $\Theta$ only for what they mean.
:::

## Bubble sort

Sweep the array, comparing each adjacent pair and swapping them when they are out of order. Repeat $n$ times.

```java
public void bubbleSort(int[] arr) {
    for (int i = 0; i < arr.length; i++) {
        for (int j = 0; j < arr.length - 1; j++) {
            if (arr[j] > arr[j + 1]) {
                int temp = arr[j];
                arr[j] = arr[j + 1];
                arr[j + 1] = temp;
            }
        }
    }
}
```

The name comes from the picture: each pass carries the largest remaining element rightwards to its place, as though it were bubbling up.

![An animation of bubble sort, each pass carrying the largest remaining element to the end of the array.](../../../assets/elementary-sorts/bubble-sort.gif)

### Correctness

The invariant is what makes the proof short:

$$
\text{Invariant}(i): \text{ after the } i\text{th pass, the } i \text{ largest elements are in their final positions.}
$$

:::proof By induction on the pass number
**Base case.** In the first pass, once the sweep reaches the largest element it carries it along, swapping at every subsequent comparison, so the largest element ends at the far right.

**Inductive step.** Assume the $i$ largest elements occupy the last $i$ positions. In pass $i+1$, the sweep behaves the same way over the unsorted prefix, carrying the largest element remaining there to the right until it meets the already-placed block. So $i+1$ elements are in place.

After $n$ passes all $n$ elements are placed and the array is sorted.
:::

### Analysis

The outer loop runs $n$ times and the inner one $n-1$ times regardless of the contents, so the comparison count is exactly $n(n-1)$ and is $\Theta(n^2)$ for every input. Swaps depend on the data: none if the array is already sorted, and one per comparison if it is reversed, so between $O(1)$ and $O(n^2)$.

Two easy improvements follow from the invariant. Since the last $i$ elements are already final after pass $i$, the inner loop can stop $i$ places earlier:

```java
for (int i = 0; i < arr.length; i++) {
    for (int j = 0; j < arr.length - 1 - i; j++) {
        // as before
    }
}
```

which brings the comparison count to a Gaussian sum,

$$
(n-1) + (n-2) + \cdots + 1 = \sum_{i=1}^{n-1} i = \frac{n(n-1)}{2}
$$

halving the constant and leaving $\Theta(n^2)$ intact. As a [[solving-recurrences|recurrence]] this is $T(n) = T(n-1) + (n-1)$ with $T(1) = 0$, whose closed form is $\frac{n(n-1)}{2}$.

The second improvement changes the asymptotics for good inputs. If a pass makes no swap at all, the array is sorted and the remaining passes are pointless:

```java
public void bubbleSort(int[] arr) {
    for (int i = 0; i < arr.length; i++) {
        boolean swapped = false;
        for (int j = 0; j < arr.length - 1 - i; j++) {
            if (arr[j] > arr[j + 1]) {
                int temp = arr[j];
                arr[j] = arr[j + 1];
                arr[j + 1] = temp;
                swapped = true;
            }
        }
        if (!swapped) break;
    }
}
```

An already-sorted array now costs one pass, so the best case is $O(n)$ and bubble sort is no longer $\Theta(n^2)$ overall, only in the worst case.

| | Comparisons | Swaps | Total |
| --- | --- | --- | --- |
| Worst case | $O(n^2)$ | $O(n^2)$ | $O(n^2)$ |
| Best case | $O(n)$ | $O(1)$ | $O(n)$ |

## Selection sort

The same invariant admits a different algorithm. If the goal is to put the largest remaining element at the end, there is no need to bubble it along one swap at a time: **find** it and move it there directly.

```java
public void selectionSort(int[] arr) {
    for (int i = arr.length - 1; i > 0; i--) {
        int maxIndex = 0;
        for (int j = 1; j <= i; j++) {
            if (arr[j] > arr[maxIndex]) maxIndex = j;
        }
        int temp = arr[i];
        arr[i] = arr[maxIndex];
        arr[maxIndex] = temp;
    }
}
```

Repeatedly **selecting** the extreme element is where the name comes from, and it is what most people do when sorting a hand of cards. The mirror-image variant selects the smallest and moves it to the front, which needs the invariant restated for the prefix.

![An animation of selection sort, scanning for the smallest remaining element and moving it to the front.](../../../assets/elementary-sorts/selection-sort.gif)

### Analysis

Comparisons are again content-independent, at $\frac{n(n-1)}{2}$ and $\Theta(n^2)$. The gain is in **swaps**: one per outer iteration rather than one per comparison, so $O(n)$ rather than $O(n^2)$.

That matters whenever a swap is much more expensive than a comparison, which is the case for large records. Guarding the swap costs $n-1$ extra comparisons, which changes nothing asymptotically, and drops the best case to no swaps at all:

```java
if (maxIndex != i) {
    int temp = arr[i];
    arr[i] = arr[maxIndex];
    arr[maxIndex] = temp;
}
```

| | Comparisons | Swaps | Total |
| --- | --- | --- | --- |
| Worst case | $\Theta(n^2)$ | $O(n)$ | $\Theta(n^2)$ |
| Best case | $\Theta(n^2)$ | $O(1)$ | $\Theta(n^2)$ |

## Insertion sort

A different invariant gives a genuinely different algorithm:

$$
\text{Invariant}(i): \text{ after the } i\text{th iteration, the first } i \text{ elements are sorted among themselves.}
$$

The distinction from the previous invariant is worth pausing on. Those first $i$ elements are **not** necessarily the ones that finally belong there; they are merely in order relative to each other. Each step takes the next element and **inserts** it into that sorted prefix.

This is the other way people sort cards: hold a sorted fan, take the next card, and slide it into place.

```java
public void insertionSort(int[] arr) {
    for (int i = 1; i < arr.length; i++) {
        int key = arr[i];
        int j = i - 1;
        while (j >= 0 && arr[j] > key) {
            arr[j + 1] = arr[j];      // shift right to make room
            j--;
        }
        arr[j + 1] = key;
    }
}
```

![An animation of insertion sort, each element being shifted left into its place within the sorted prefix.](../../../assets/elementary-sorts/insertion-sort.gif)

### Analysis

Unlike the other two, insertion sort's comparison count depends on the input. A reversed array forces every new element all the way to the front, giving $\frac{n(n-1)}{2}$ comparisons and as many shifts. An already-sorted array stops each inner loop immediately, giving $n-1$ comparisons and no shifts.

| | Comparisons | Shifts | Total |
| --- | --- | --- | --- |
| Worst case | $O(n^2)$ | $O(n^2)$ | $O(n^2)$ |
| Best case | $O(n)$ | $O(1)$ | $O(n)$ |

That linear best case is why insertion sort is not merely a teaching example. It is genuinely the fastest choice on nearly-sorted data and on very short arrays, which is why optimized implementations of [[quicksort]] and [[merge-sort]] switch to it below a threshold of a few dozen elements.

Since the prefix is sorted, [[searching|binary search]] can find the insertion point instead of scanning. **Binary insertion sort** cuts comparisons to $\Theta(n\log n)$, and leaves shifts at $O(n^2)$, since the elements still have to physically move:

```java
public void binaryInsertionSort(int[] arr) {
    for (int i = 1; i < arr.length; i++) {
        int key = arr[i];
        int j = insertionPoint(arr, key, 0, i - 1);   // first index whose value exceeds key
        for (int k = i; k > j; k--) arr[k] = arr[k - 1];
        arr[j] = key;
    }
}
```

The movement, not the comparing, is the bottleneck, which is exactly what the $O(n^2)$ refuses to improve.

## Stability

One property separates these algorithms beyond their speed.

> A sorting algorithm is **stable** if it preserves the relative order of elements that compare equal.

![Records sorted by one key, shown twice: a stable sort leaving equal keys in their original relative order, and an unstable one reordering them.](../../../assets/elementary-sorts/stability.png)

With bare integers this is invisible, since equal integers are indistinguishable. It matters as soon as items carry data the sort key ignores. Sorting employees by department and then by salary gives, under a stable sort, employees grouped by department and ordered by salary within each; under an unstable one the first sort's work is scrambled.

Bubble sort and insertion sort are stable, because both only ever exchange **adjacent** elements and neither does so when they compare equal. Selection sort is not: moving a distant element into place jumps it over everything in between, which can carry it past an equal element it started behind.
