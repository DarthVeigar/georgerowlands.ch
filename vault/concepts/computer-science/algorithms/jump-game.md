---
title: Jump Game
type: concept
created: 2026-09-10
updated: 2026-09-10
tags: [theory, math]
status: draft
sources: ["src:4105116b04"]
---

# Jump Game

> Given an array $A$ of non-negative integers, where $A[i]$ is the furthest you may jump from index $i$, starting at index $0$, can you reach the last index?

![An array of jump lengths with arrows showing every index reachable from each position.](../../../assets/jump-game/jumps.png)

The variant that makes a better [[memoization-and-tabulation|dynamic programming]] example asks not **whether** the end is reachable but in **how few jumps**, and it is worth following because three solutions sit at three complexities, each removing work the previous one wasted.

## Minimum jumps, $O(n^2)$

The natural subproblem is "how few jumps reach index $i$". An index is reached from any earlier index whose range covers it:

$$
\mathrm{minJumps}(i) = \min\{\, 1 + \mathrm{minJumps}(j) \;\mid\; j < i \text{ and } j + A[j] \geq i \,\}
$$

```java
int minJumps(int[] A) {
    int n = A.length;
    int[] dp = new int[n];
    Arrays.fill(dp, Integer.MAX_VALUE);
    dp[0] = 0;

    for (int i = 1; i < n; i++) {
        for (int j = 0; j < i; j++) {
            if (j + A[j] >= i && dp[j] != Integer.MAX_VALUE) {
                dp[i] = Math.min(dp[i], 1 + dp[j]);
            }
        }
    }
    return dp[n - 1];
}
```

The guard on `dp[j]` matters for the same reason it does in [[shortest-path|Bellman-Ford]]: adding one to `Integer.MAX_VALUE` overflows to a large negative number, and an unreachable index would then look like the cheapest way in.

Every pair $(i, j)$ is examined, so this is $\Theta(n^2)$.

## Turning the table around, still $O(n^2)$

Scanning all earlier indices for each target is the waste. Inverting the table removes the search: instead of "how many jumps to reach index $i$", store "the furthest index reachable **with** $i$ jumps".

$$
\mathrm{maxIndex}(i) = \max\{\, j + A[j] \;\mid\; 0 \leq j \leq \mathrm{maxIndex}(i-1) \,\}
$$

The table is no larger, since the worst case is an array of ones needing $n$ jumps, and the question becomes when the last index falls inside the reachable range.

```java
int minJumps(int[] A) {
    int n = A.length;
    int[] dp = new int[n];
    int j = 0;
    dp[0] = 0;
    while (dp[j] < n - 1) {
        j++;
        for (int i = 0; i <= dp[j - 1]; i++) {
            dp[j] = Math.max(dp[j], i + A[i]);
        }
    }
    return j;
}
```

Still $\Theta(n^2)$: each round rescans from index $0$, re-examining every position the previous rounds already covered.

## Not rescanning, $\Theta(n)$

The fix is the observation that a rescan can never help. Everything up to $\mathrm{maxIndex}(j-2)$ was already considered when computing round $j-1$, so round $j$ need only look at what is **new**, the window from $\mathrm{maxIndex}(j-2)$ to $\mathrm{maxIndex}(j-1)$.

```java
int minJumps(int[] A) {
    int n = A.length;
    int[] dp = new int[n + 1];
    dp[0] = 0;
    int j = 0, scanned = 0;                     // scanned: first index not yet examined
    while (dp[j] < n - 1) {
        j++;
        dp[j] = dp[j - 1];
        for (int i = scanned; i <= dp[j - 1]; i++) {
            dp[j] = Math.max(dp[j], i + A[i]);
        }
        scanned = dp[j - 1] + 1;                // never look at these again
    }
    return j;
}
```

Each index is examined exactly once across all rounds, so the total is $\Theta(n)$.

:::warning Tracking the window with `dp[j-2]` goes out of bounds
The natural way to express the window is to start the scan at `dp[j-2]`, and on the very first round $j = 1$ that reads `dp[-1]` and throws. The source's version carries a comment about initializing to $-1$ to allow for it, and the code does not do so.

Carrying the frontier in its own variable, as `scanned` above, sidesteps the indexing entirely and states the invariant more directly: everything below `scanned` has been examined and never needs looking at again.
:::

Written this way the algorithm is really greedy rather than tabulated, since the array only ever holds the current and previous frontier. Keeping two variables instead is the same $O(1)$-space collapse as [[maximum-segment-sum|Kadane's algorithm]].

:::note Not written up
The source leaves the **reachability** version, the original problem, as a todo, recording only that brute force is exponential, memoization brings it to $O(n^2)$, and a greedy sweep does it in $O(n)$ by moving the target position backwards whenever it becomes reachable. It also notes that the greedy solution to the minimum-jumps version resembles a breadth first search, which is exactly right: each jump count is one BFS level. Neither is worked through here.
:::
