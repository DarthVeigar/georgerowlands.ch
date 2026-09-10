---
title: Subset Sum
type: concept
created: 2026-09-10
updated: 2026-09-10
tags: [theory, math, optimization]
status: draft
sources: ["src:0ba9c3d5c7"]
---

# Subset Sum

Given an array of positive integers and a positive target, can some selection of them add up to the target? That is **subset sum**, and it is the purest illustration of [[memoization-and-tabulation|dynamic programming]] because the same question can be asked five ways, each a small variation on one recurrence.

:::warning This page allows repeats
The source permits each array element to be used **more than once**, which is the *unbounded* variant, also known as coin change. Classic subset sum uses each element at most once. The recurrences differ in exactly one place: unbounded recursion passes the whole array down, while the at-most-once version has to pass the remaining elements. Everything else on this page carries over.
:::

Five questions, each named after its function:

- **canSum**: is the target reachable at all?
- **countSum**: how many selections reach it?
- **howSum**: give one selection that reaches it.
- **bestSum**: give the **shortest** selection that reaches it.
- **allSum**: give every selection that reaches it.

:::example The five answers
For `[2, 3, 5]` targeting `8`:

- `canSum` is `true`
- `countSum` is `2`, from $2+2+2+2$ and $3+5$
- `howSum` is `[2,2,2,2]`, whichever the loop finds first
- `bestSum` is `[3,5]`, two elements rather than four

For `[2, 4]` targeting `7`, everything fails: no combination of even numbers is odd, so `canSum` is `false`, `countSum` is `0`, and both `howSum` and `bestSum` are `null`.

For `[1, 2, 5, 25]` targeting `100`, `bestSum` is `[25,25,25,25]` while `howSum` returns a hundred ones, because the loop reaches $1$ first.
:::

## canSum

The brute force is a direct reading of the question: subtract each element from the target and ask the same question of the remainder. Reaching exactly $0$ is success; going below it is failure.

```java
public boolean canSum(int targetSum, int[] numbers) {
    if (targetSum == 0) return true;
    if (targetSum < 0)  return false;

    for (int num : numbers) {
        if (canSum(targetSum - num, numbers)) return true;
    }
    return false;
}
```

![The recursion tree for canSum, each node branching once per array element and each branch subtracting that element from the remaining target.](../../../assets/subset-sum/can-sum-tree.png)

The tree has one child per array element, so branching factor $n$, and its depth is at most $m$, the target, reached when the array contains a $1$. So the cost is $O(n^m)$.

The same remainder is reached along many different paths, which is the overlapping-subproblems property, so memoizing on the remainder collapses the tree to one node per distinct remainder and brings the cost to $O(nm)$.

```java
public boolean canSum(int targetSum, int[] numbers) {
    if (targetSum < 0) throw new IllegalArgumentException("targetSum must be non-negative");
    Boolean[] memo = new Boolean[targetSum + 1];      // null means not yet computed
    memo[0] = true;
    return canSumMemo(targetSum, numbers, memo);
}

private boolean canSumMemo(int targetSum, int[] numbers, Boolean[] memo) {
    if (targetSum < 0) return false;                  // checked before indexing the memo
    if (memo[targetSum] != null) return memo[targetSum];

    for (int num : numbers) {
        if (canSumMemo(targetSum - num, numbers, memo)) {
            memo[targetSum] = true;
            return true;
        }
    }
    memo[targetSum] = false;
    return false;
}
```

:::warning Two traps in the memoized version
**Check the sign before indexing.** Testing `memo[targetSum]` before `targetSum < 0` indexes the array at a negative position and throws. The order above is the safe one.

**A `boolean[]` memo does not memoize failures.** With a primitive `boolean[]`, an uncomputed entry and a computed `false` are indistinguishable, so every failed remainder is recomputed from scratch on every visit and the $O(nm)$ bound is not achieved. Three states are needed: `Boolean[]` with `null` as above, or a parallel `visited` array.
:::

Bottom-up, the table is an array of size $m+1$ with index $0$ set to `true`, since an empty selection sums to zero. Sweeping left to right, whenever index $i$ is reachable, every $i + \textit{num}$ is marked reachable too.

![The subset sum table filled left to right, each reachable position marking the positions one element further along.](../../../assets/subset-sum/table.png)

## countSum

Counting rather than deciding needs one change: the base case returns $1$ instead of `true`, and results are summed rather than short-circuited.

![The recursion tree for countSum, each successful leaf contributing one to the count that propagates up.](../../../assets/subset-sum/count-sum-tree.png)

Note that this counts **ordered** selections unless the recursion is restricted, since $2+3$ and $3+2$ are different paths through the tree. The source's own worked answer for `[1,2,5,25]` targeting `100` is `154050750`, recorded with the note "seems about right".

## howSum and bestSum

**howSum** returns a witness rather than a verdict: on success, the recursive call's array with the current element appended.

**bestSum** keeps going after the first success, comparing every candidate and keeping the shortest.

```java
public int[] bestSum(int targetSum, int[] numbers, int[][] memo) {
    if (targetSum < 0) return null;
    if (memo[targetSum] != null) return memo[targetSum];

    int[] shortest = null;
    for (int num : numbers) {
        int[] result = bestSum(targetSum - num, numbers, memo);
        if (result != null) {
            int[] candidate = new int[result.length + 1];
            System.arraycopy(result, 0, candidate, 0, result.length);
            candidate[result.length] = num;
            if (shortest == null || candidate.length < shortest.length) shortest = candidate;
        }
    }
    memo[targetSum] = shortest;
    return shortest;
}
```

The memo is a jagged `int[targetSum + 1][]`, with `memo[0]` the empty array.

Both are asymptotically worse than `canSum` because of the copying. Each successful call allocates and copies an array of length up to $m$, so the $O(nm)$ of `canSum` becomes $O(nm^2)$ in time and $O(m^2)$ in space. Returning parent pointers instead of arrays, and reconstructing one path at the end, avoids that.

## Pseudo-polynomial time

$O(nm)$ looks polynomial and is not, for the same reason as [[knapsack]].

The **input length** is $O(n + \log m)$, since the target is a number written in $\log m$ bits, not $m$ of them. An algorithm polynomial in the numeric **value** of an input rather than the **length** of its encoding is **pseudo-polynomial**.

The consequence is concrete. With $m = n^c$ the algorithm runs in $O(n^{c+1})$ and is genuinely fast. With $m = 2^n$, which is only $n$ bits of input, it runs in $O(n2^n)$ and is useless. Subset sum is [[np-completeness|NP-complete]], and the pseudo-polynomial algorithm does not contradict that.

:::note Not written up
The source leaves **allSum**, which returns every selection reaching the target, at a description and a note that it has not been implemented, along with the tabulation versions of `howSum`, `bestSum` and `countSum`. All are left open here.
:::
