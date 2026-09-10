---
title: Sequence Alignment
type: concept
created: 2026-09-10
updated: 2026-09-10
tags: [theory, math]
status: draft
sources: ["src:5d9dda4f88", "src:c1e3f8b3e7"]
---

# Sequence Alignment

Two classic problems compare a pair of sequences, and they share a table, a shape and a cost. **Longest common subsequence** asks how much two sequences have in common; **edit distance** asks how far apart they are.

Both underpin real tools. `diff` and version control are LCS; spell checkers, fuzzy search and DNA sequence comparison are edit distance.

## Longest common subsequence

> Given two sequences, find the length of the longest subsequence present in both. A **subsequence** keeps relative order but need not be contiguous, so `abc`, `aeg` and `acefg` are all subsequences of `abcdefg`.

For $A = \texttt{TIGER}$ and $B = \texttt{ZIEGE}$ the answer is `IGE`, of length $3$.

Generating every subsequence of both and intersecting costs $O(2^n)$, so the problem needs a subproblem.

The obvious one, "the LCS of the first $i$ characters of each", fails in an instructive way. At $i = 4$ the answer for `TIGE` and `ZIEG` is `IE` **or** `IG`, both of length two. Keeping only one of them loses information: extending to $i=5$ gives `IGE`, which grows from `IG` and not from `IE`.

The fix is to let the two indices move **independently**. Let $dp[i][j]$ be the LCS length of the first $i$ characters of $A$ and the first $j$ of $B$. Three cases:

- if $A[i] = B[j]$, the match extends the best alignment of the two shorter prefixes, so $dp[i][j] = dp[i-1][j-1] + 1$;
- otherwise, either $A[i]$ is unused, giving $dp[i-1][j]$;
- or $B[j]$ is unused, giving $dp[i][j-1]$.

Keeping the maximum resolves the earlier problem, because both partial answers survive in different cells rather than competing for one.

![The LCS table for two strings, each cell taking the diagonal plus one on a match or the larger of its left and upper neighbours otherwise.](../../../assets/sequence-alignment/lcs-table.png)

```java
public int longestCommonSubsequence(char[] A, char[] B) {
    int m = A.length, n = B.length;
    int[][] dp = new int[m + 1][n + 1];        // row and column 0 stay zero: an empty prefix shares nothing

    for (int i = 1; i <= m; i++) {
        for (int j = 1; j <= n; j++) {
            if (A[i - 1] == B[j - 1]) {
                dp[i][j] = dp[i - 1][j - 1] + 1;
            } else {
                dp[i][j] = Math.max(dp[i - 1][j], dp[i][j - 1]);
            }
        }
    }
    return dp[m][n];
}
```

On a match there is no need to also consider the left and upper cells: extending a common subsequence can never be worse than discarding a character.

## Edit distance

> Given two strings, find the minimum number of insertions, removals and replacements that turn one into the other.

This is the **Levenshtein** distance. For `TIGER` and `ZIEGE` it is $3$:

1. replace `T` with `Z`, giving `ZIGER`;
2. insert `E` before `G`, giving `ZIEGER`;
3. remove `R`, giving `ZIEGE`.

Other sequences reach the same result; three is the fewest.

The table has the same shape, with $dp[i][j]$ the cheapest way to turn the first $i$ characters of $A$ into the first $j$ of $B$. Following what happens to $A[i]$ gives the cases:

- $A[i]$ is **removed**, costing one plus $dp[i-1][j]$;
- $B[j]$ is **inserted**, costing one plus $dp[i][j-1]$;
- $A[i]$ **becomes** $B[j]$, costing $dp[i-1][j-1]$ if they already match and one more if they do not.

The base cases are what differ from LCS, and they carry real content: $dp[i][0] = i$, because turning a prefix of length $i$ into nothing takes $i$ removals, and $dp[0][j] = j$ for the same reason with insertions. LCS could leave its edges at zero; edit distance cannot.

![The edit distance table for two strings, its first row and column counting up and each interior cell taking the cheapest of its three neighbours.](../../../assets/sequence-alignment/edit-distance-table.png)

```java
public int minDistance(char[] A, char[] B) {
    int m = A.length, n = B.length;
    int[][] dp = new int[m + 1][n + 1];

    for (int i = 1; i <= m; i++) dp[i][0] = i;      // delete everything
    for (int j = 1; j <= n; j++) dp[0][j] = j;      // insert everything

    for (int i = 1; i <= m; i++) {
        for (int j = 1; j <= n; j++) {
            if (A[i - 1] == B[j - 1]) {
                dp[i][j] = dp[i - 1][j - 1];        // free: nothing to do
            } else {
                dp[i][j] = 1 + Math.min(dp[i - 1][j - 1],                       // replace
                                Math.min(dp[i - 1][j], dp[i][j - 1]));          // remove, insert
            }
        }
    }
    return dp[m][n];
}
```

## Cost

Both fill an $m \times n$ table with $O(1)$ work per cell, so both are $\Theta(mn)$ in time and, naively, $\Theta(mn)$ in space.

The space is avoidable. Every cell reads only its left, upper and upper-left neighbours, all within the current and previous rows, so two rows suffice and the rest can be discarded as the sweep advances. Orienting the table so the **shorter** string indexes the rows gives $O(\min(m,n))$ space.

The catch is that the two-row version can only return the **length** or the **distance**, not the alignment itself, since reconstructing the path needs the whole table to walk back through. Hirschberg's algorithm recovers the alignment in linear space by combining this with divide and conquer, at twice the time.

:::note Better bounds the source names but does not develop
For LCS the source records an $O((n + r)\log n)$ algorithm, where $r$ is the number of matching character pairs and $n > m$, and notes that a **fixed alphabet** allows space to drop to $O(n + m^2)$ with $m$ the shorter string. Neither is worked through, and both are left open here.
:::
