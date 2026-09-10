---
title: Maximum Segment Sum
type: concept
created: 2026-09-10
updated: 2026-09-10
tags: [theory, math, optimization]
status: draft
sources: ["src:3b09afb891"]
---

# Maximum Segment Sum

> Given an array of integers, positive and negative, find the contiguous segment with the largest sum.

$$
\mathrm{maxSegmentSum}(A) = \max_{1 \leq i \leq j \leq n} \sum_{k=i}^{j} a_k
$$

![An array of positive and negative integers with its highest-summing contiguous segment marked.](../../../assets/maximum-segment-sum/segment.png)

Read financially, the array holds hourly changes in a stock's price and the answer is the best window to hold it. All-positive input means buy at the start and sell at the end; all-negative input means the best segment is the empty one, worth zero, meaning do not buy at all.

The problem is worth working through in full because four solutions exist at four different complexities, $\Theta(n^3)$, $\Theta(n^2)$, $O(n\log n)$ and $\Theta(n)$, each an improvement on the previous one for a reason worth seeing.

## Brute force, $\Theta(n^3)$

Sum every segment.

```java
int maxSegmentSum(int[] A) {
    int maxSum = Integer.MIN_VALUE;
    for (int i = 0; i < A.length; i++) {
        for (int j = i; j < A.length; j++) {
            int sum = 0;
            for (int k = i; k <= j; k++) sum += A[k];
            maxSum = Math.max(maxSum, sum);
        }
    }
    return maxSum;
}
```

The cost is worth deriving rather than assuming. For a fixed $i$, summing over all $j$ takes

$$
\sum_{j=i}^{n-1} (j - i + 1) = \frac{(n-i)(n-i+1)}{2}
$$

additions, which is bracketed by

$$
\frac{(n-i)^2}{2} \;\leq\; \frac{(n-i)(n-i+1)}{2} \;\leq\; \frac{(n-i+1)^2}{2}
$$

and summing those bounds over $i$ gives $\frac{n^3}{6}$ below and $\frac{n^3}{6} + \frac{n^2}{2} + \frac{n}{3}$ above. Both are cubic, so the algorithm is $\Theta(n^3)$ rather than merely $O(n^3)$.

## Reusing the running sum, $\Theta(n^2)$

The innermost loop recomputes from scratch what the previous iteration almost knew. Extending a segment by one element needs one addition, not $j - i + 1$ of them.

```java
int maxSegmentSum(int[] A) {
    int maxSum = Integer.MIN_VALUE;
    for (int i = 0; i < A.length; i++) {
        int sum = 0;
        for (int j = i; j < A.length; j++) {
            sum += A[j];
            maxSum = Math.max(maxSum, sum);
        }
    }
    return maxSum;
}
```

The cost is now one addition per $(i,j)$ pair:

$$
\sum_{i=0}^{n-1}(n-i) = \frac{n(n+1)}{2} \in \Theta(n^2)
$$

This is already dynamic programming in miniature: a value computed once and reused rather than recomputed.

## Divide and conquer, $O(n\log n)$

Splitting at the midpoint, the best segment must be entirely in the left half, entirely in the right half, or **crossing** the midpoint. The first two are the same problem on half the input; the third is not a recursive call at all.

![An array split at its midpoint, with the best left segment, the best right segment and the best crossing segment compared.](../../../assets/maximum-segment-sum/divide-and-conquer.png)

A crossing segment is fixed at the middle and free at both ends, so it decomposes: the best crossing segment is the best segment **ending** at the midpoint plus the best segment **starting** just after it, and each is found by one scan outward.

```java
int maxSegmentSum(int[] A, int low, int high) {
    if (low == high) return A[low];
    int mid = low + (high - low) / 2;

    int leftMax = Integer.MIN_VALUE, sum = 0;
    for (int i = mid; i >= low; i--) {           // best segment ending at mid
        sum += A[i];
        leftMax = Math.max(leftMax, sum);
    }
    int rightMax = Integer.MIN_VALUE;
    sum = 0;
    for (int i = mid + 1; i <= high; i++) {      // best segment starting after mid
        sum += A[i];
        rightMax = Math.max(rightMax, sum);
    }

    return Math.max(leftMax + rightMax,
           Math.max(maxSegmentSum(A, low, mid), maxSegmentSum(A, mid + 1, high)));
}
```

The crossing scan costs $1 + 2(\tfrac{n}{2} - 1) = n - 1$ additions, giving the [[solving-recurrences|recurrence]]

$$
T(n) = 2T\!\left(\frac{n}{2}\right) + (n-1)
$$

which is master theorem case 2, so $T(n) = \Theta(n\log n)$.

## Kadane's algorithm, $\Theta(n)$

The crossing computation contains the whole idea. It works by asking for the best segment **ending at a fixed position**, and that question, asked at every position, is the dynamic program.

Let

$$
\mathrm{edgeMax}(i) = \max_{0 \leq j \leq i} \sum_{k=j}^{i} A[k]
$$

be the best segment ending exactly at $i$. There are only two candidates: extend the best segment ending at $i-1$, or start fresh at $i$. Starting fresh wins exactly when the previous best was negative, since a negative prefix can only hurt.

$$
\mathrm{edgeMax}(i) = \max\big(\mathrm{edgeMax}(i-1) + A[i],\; A[i]\big)
$$

Every segment ends somewhere, so the answer is the largest entry.

```java
int maxSegmentSum(int[] A) {
    int[] edgeMax = new int[A.length];
    edgeMax[0] = A[0];
    int maxSum = edgeMax[0];
    for (int i = 1; i < A.length; i++) {
        edgeMax[i] = Math.max(edgeMax[i - 1] + A[i], A[i]);
        maxSum = Math.max(maxSum, edgeMax[i]);
    }
    return maxSum;
}
```

This is **Kadane's algorithm**. Since each entry looks back exactly one place, the table collapses to a single variable:

```java
int maxSegmentSum(int[] A) {
    int edgeMax = A[0], maxSum = A[0];
    for (int i = 1; i < A.length; i++) {
        edgeMax = Math.max(edgeMax + A[i], A[i]);
        maxSum = Math.max(maxSum, edgeMax);
    }
    return maxSum;
}
```

Both bounds are optimal. Time cannot beat $\Theta(n)$, since every element must be looked at at least once, and space cannot beat $\Theta(1)$.

:::warning The all-negative case
Every implementation above returns the largest single element when all inputs are negative, not zero. The stock-market reading, where the answer should be zero because the right move is to buy nothing, corresponds to allowing the **empty** segment, which is a different problem.

Whether the empty segment counts has to be decided explicitly. Allowing it means initializing the running maximum to $0$ rather than to $A[0]$; disallowing it means the code above. Neither is more correct, and mixing the two produces an off-by-one that only surfaces on all-negative input.
:::
