---
title: Memoization and Tabulation
type: concept
created: 2026-09-10
updated: 2026-09-10
tags: [theory, math, optimization]
status: draft
sources: ["src:0e0aaa9d24"]
---

# Memoization and Tabulation

**Dynamic programming** is an algorithmic design paradigm, alongside divide and conquer and greedy algorithms. Like divide and conquer it breaks a problem into subproblems and solves them recursively. Unlike divide and conquer, it expects those subproblems to **repeat**, and its whole contribution is to solve each one only once.

Two properties are required, and a problem has to have both:

- **Overlapping subproblems.** Solving the original problem re-encounters the same subproblems many times. Without repetition there is nothing to save, which is why [[merge-sort]] is divide and conquer rather than dynamic programming: its two halves never overlap.
- **Optimal substructure.** An optimal solution to the whole is built from optimal solutions to the parts. Without this, a subproblem's best answer might not be the one the whole problem needs.

A useful signal: when a problem reads "compute some value for input $n$", ask whether it can be phrased in terms of the same value for some $i < n$. Finding that phrasing is the hard part, and it usually takes trial and error.

## Fibonacci, as the standard example

The [[recurrence-relations|Fibonacci sequence]] has both properties:

$$
\mathrm{fib}(0) = 0, \qquad \mathrm{fib}(1) = 1, \qquad \mathrm{fib}(n) = \mathrm{fib}(n-1) + \mathrm{fib}(n-2)
$$

```java
public int fib(int n) {
    if (n <= 1) return n;
    return fib(n - 1) + fib(n - 2);
}
```

Drawing the recursive calls as a tree, which is always worth doing on a dynamic programming problem, shows the waste immediately. Computing $\mathrm{fib}(6)$ computes $\mathrm{fib}(3)$ three separate times, each from scratch.

![The recursion tree for fib of six, with repeated subtrees such as fib of three appearing several times in different branches.](../../../assets/memoization-and-tabulation/fib-tree.png)

The duplication compounds at every level, giving exponential time, loosely $O(2^n)$. Optimal substructure holds too: $\mathrm{fib}(6)$ is built from the correct values of $\mathrm{fib}(5)$ and $\mathrm{fib}(4)$, and there is no other way to build it.

## Top-down: memoization

The first fix stores each result the first time it is computed and looks it up thereafter. The store is called a **memo**, and the technique **memoization**.

It is **top-down** because it starts at the original problem, at the top of the tree, and descends into subproblems as they are needed.

The store has to answer lookups quickly, so it is almost always an array indexed by the input, or a [[hash-tables|hash map]] keyed by it.

```java
public int fib(int n) {
    if (n < 0) throw new IllegalArgumentException("n must be non-negative");
    if (n <= 1) return n;

    Integer[] memo = new Integer[n + 1];    // boxed, so null marks "not computed yet"
    memo[0] = 0;
    memo[1] = 1;
    return fibMemo(n, memo);
}

private int fibMemo(int n, Integer[] memo) {
    if (memo[n] != null) return memo[n];
    memo[n] = fibMemo(n - 1, memo) + fibMemo(n - 2, memo);
    return memo[n];
}
```

The array must be `Integer[]` rather than `int[]`, since the `null` test is what distinguishes an uncomputed entry from a computed zero. A sentinel like $-1$ on an `int[]` works too and is cheaper, wherever a valid answer can never be $-1$.

Each subproblem is now solved once, so the tree collapses to $n$ nodes and the cost drops to $O(n)$.

![The same recursion tree after memoization, each distinct subproblem computed once and looked up thereafter.](../../../assets/memoization-and-tabulation/fib-tree-memoized.png)

## Bottom-up: tabulation

The second approach turns the recursion inside out. Rather than starting at the original problem and descending, start at the **base cases** and build upward until the original problem falls out.

The results live in a table, of whatever dimension the problem needs, so the technique is **tabulation**.

```java
public int fib(int n) {
    if (n < 0) throw new IllegalArgumentException("n must be non-negative");
    if (n <= 1) return n;

    int[] table = new int[n + 1];
    table[0] = 0;
    table[1] = 1;
    for (int i = 2; i <= n; i++) {
        table[i] = table[i - 1] + table[i - 2];
    }
    return table[n];
}
```

Also $O(n)$, with no recursion at all.

### Six questions

Where memoization is helped by drawing the call tree, tabulation is helped by drawing the **table**. Six questions get from a problem to a bottom-up solution, and answering them in order is most of the work:

1. **Dimensions.** How many dimensions does the table need? Fibonacci needs $1 \times n$.
2. **Subproblem.** What does one entry *mean*? For Fibonacci, the $i$-th Fibonacci number.
3. **Base cases.** Which entries are known outright? $\mathrm{fib}(0)$ and $\mathrm{fib}(1)$.
4. **Recurrence.** How is an entry computed from earlier ones? The sum of the previous two.
5. **Order.** In what order must the table be filled, so that every entry an entry depends on is already there? Left to right.
6. **Extraction.** Where is the answer? The last entry.

Question 5 is the one with no counterpart in the top-down approach, where recursion works the order out for itself, and it is where bottom-up solutions usually go wrong.

### Saving space

Once the order is explicit, the table is often mostly dead weight. Fibonacci looks back only two entries, so two variables suffice and the space drops from $O(n)$ to $O(1)$:

```java
public int fib(int n) {
    if (n < 0) throw new IllegalArgumentException("n must be non-negative");
    if (n <= 1) return n;

    int a = 0, b = 1;
    for (int i = 2; i <= n; i++) {
        int c = a + b;
        a = b;
        b = c;
    }
    return b;
}
```

The same trick generalizes: a two-dimensional table whose entries look back only one row can keep two rows rather than all of them, cutting space from $O(nm)$ to $O(m)$. That is what [[sequence-alignment]] does.

The paradigm reaches well beyond array problems. [[dynamic-programming|Planning in a Markov decision process]] is the same technique applied to the Bellman equations, where the overlapping subproblems are state values reused across trajectories rather than table cells reused across indices.

## Which approach

Bottom-up is usually preferred:

- the code is simpler, being loops rather than recursion;
- there is no call-stack overhead and no risk of overflowing it;
- the order of computation is explicit and controllable;
- space can often be cut dramatically, as above, because the order reveals what can be discarded.

Top-down keeps two real advantages:

- it is easier to write, since the recurrence usually *is* the recursive function, and the order sorts itself out;
- it computes only the subproblems actually reached. Bottom-up fills the whole table whether or not every entry is needed, which matters when the reachable subproblems are a sparse subset of the possible ones.

:::note An open question from the source
The source marks the exponential bound with a note to show, from an exercise, that Fibonacci is $c \cdot \tfrac13 \cdot 1.5^n$. The true growth rate is $\varphi^n/\sqrt5$ for the golden ratio $\varphi \approx 1.618$, so the constants in that note do not obviously match; it is recorded here as an open item rather than resolved.
:::
