---
title: Union-Find
type: concept
created: 2026-09-10
updated: 2026-09-10
tags: [theory, math]
status: draft
sources: ["src:64947542e4"]
---

# Union-Find

**Union-find**, also called a disjoint-set structure, maintains a partition of elements into disjoint sets and supports two operations:

- `find(a)` returns which set $a$ belongs to;
- `union(a, b)` merges the two sets containing $a$ and $b$.

It is what [[minimum-spanning-trees|Kruskal's algorithm]] needs to ask whether an edge's endpoints are already connected, and it is one of the few structures whose analysis produces a genuinely strange bound.

The representation is minimal. Each set is identified by a **representative** element, and two elements are in the same set exactly when they share one:

$$
\mathrm{rep}(a) = \mathrm{rep}(b) \iff a \text{ and } b \text{ lie in the same set}
$$

Every element stores a reference to another element in its set, so the sets form trees, and the **true** representative of a set is the element that refers to itself. Finding it means following the chain until it stops moving.

![Elements arranged into representative trees, each element pointing at another and each root pointing at itself.](../../../assets/union-find/representative-tree.png)

```java
public class UnionFind {
    private int[] reps;

    public UnionFind(int n) {
        reps = new int[n];
        for (int i = 0; i < n; i++) reps[i] = i;   // everyone starts alone
    }

    public int find(int a) {
        while (reps[a] != a) a = reps[a];
        return a;
    }

    public void union(int a, int b) {
        reps[find(a)] = find(b);
    }
}
```

Union does almost nothing: one assignment, once the two representatives are known. All the cost is in `find`, and in the naive version that cost is unbounded, because nothing stops the trees growing into chains.

![A representative tree degenerated into a long chain, so that finding the root takes a walk of length n.](../../../assets/union-find/deep-tree.png)

Merging $n$ elements one at a time can build exactly that chain, and the finds along the way cost $1 + 2 + \cdots + (n-1)$, giving $O(n^2)$ overall.

:::warning Union is not $O(1)$
It is tempting to call `union` constant time, since the linking is a single assignment. But it calls `find` twice first, so it is exactly as expensive as a find, which in the naive version is $O(n)$. Only the **linking** is constant.
:::

## Path compression

The first fix costs nothing and helps enormously. While walking up to the root, the walk already visits every element on the path, so it may as well **repoint each of them straight at the root** on the way back.

![The same tree after a find with path compression, every element on the traversed path now pointing directly at the root.](../../../assets/union-find/path-compression.png)

```java
public int find(int a) {
    if (reps[a] != a) reps[a] = find(reps[a]);   // repoint on the way back up
    return reps[a];
}
```

Each find pays for itself: the walk it just made can never be made again along that path. Trees flatten as they are queried, and repeated finds on the same elements become effectively free. Path compression alone brings the amortized cost to $O(\log n)$ per operation.

## Union by rank

The second fix attacks the cause rather than the symptom. When merging, the naive version picks arbitrarily which root becomes the child, and picking badly is what creates depth. Attaching the **shallower** tree under the deeper one never increases the depth at all, unless the two are equal.

The **rank** is an upper bound on a tree's depth, starting at $0$ and rising only when two equal-rank trees merge.

![Two trees merged by attaching the shallower one beneath the deeper root, keeping the result flat.](../../../assets/union-find/union-by-rank.png)

```java
public class UnionFind {
    private int[] reps;
    private int[] ranks;

    public UnionFind(int n) {
        reps = new int[n];
        ranks = new int[n];
        for (int i = 0; i < n; i++) reps[i] = i;
    }

    public int find(int a) {
        if (reps[a] != a) reps[a] = find(reps[a]);
        return reps[a];
    }

    public void union(int a, int b) {
        int repA = find(a), repB = find(b);
        if (repA == repB) return;                  // already together
        if (ranks[repA] < ranks[repB])      reps[repA] = repB;
        else if (ranks[repA] > ranks[repB]) reps[repB] = repA;
        else { reps[repA] = repB; ranks[repB]++; } // a tie is the only thing that deepens a tree
    }
}
```

Tracking the **size** of each set instead of the rank works equally well and gives the same bound.

Union by rank alone keeps every tree at depth $O(\log n)$, since a tree of rank $r$ contains at least $2^r$ elements, so both operations become $O(\log n)$ and merging everything costs $O(n\log n)$.

## Both together

The two optimizations are worth combining, and the result is the strange part. With **path compression and union by rank together**, $m$ operations on $n$ elements cost

$$
O(m \cdot \alpha(n))
$$

where $\alpha$ is the inverse Ackermann function. It grows so slowly that $\alpha(n) \leq 4$ for every $n$ that could be written down, so union-find is constant time for any practical purpose without being constant time in theory.

:::warning Path compression alone is not constant
It is easy to conclude from the flattening picture that compression makes find constant, and the source says as much. It does not. A single find can still walk a long path, and compression only guarantees it will not walk that path again, which is an **amortized** $O(\log n)$ rather than a worst-case $O(1)$. The near-constant bound needs union by rank as well, and even then it is $\alpha(n)$ rather than a constant.
:::

:::note Not written up
The source marks the use of union-find for cycle detection as a todo. The idea is that processing edges one at a time, an edge whose endpoints already share a representative would close a cycle, which is exactly the test [[minimum-spanning-trees|Kruskal's algorithm]] uses to reject an edge. Working it through is left open.
:::
