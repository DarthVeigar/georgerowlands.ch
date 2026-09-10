---
title: Hamiltonian Graphs
type: concept
created: 2026-09-10
updated: 2026-09-10
tags: [theory, math]
status: draft
sources: ["src:d6b1ee1d9a"]
---

# Hamiltonian Graphs

Change one word in the [[eulerian-graphs|Eulerian]] question and the problem changes completely. A **Hamiltonian path** visits every **vertex** exactly once; a **Hamiltonian cycle** does the same and returns to its start. Unlike the Eulerian case these really are a [[walks-paths-cycles|path and a cycle]], since no vertex repeats.

The two questions look like mirror images and are nothing alike in difficulty. Euler's question is answered by counting degrees in linear time. Deciding whether a graph has a Hamiltonian cycle is **NP-complete**, so a polynomial algorithm for it would give one for every problem in NP.

## Brute force, and why it is hopeless

The direct approach tries every ordering of the vertices and checks whether consecutive ones are joined, costing $O(n!)$.

In a complete graph the count of distinct Hamiltonian cycles is

$$
\frac{(n-1)!}{2}
$$

dividing by $n$ because the cycle may be started at any of its vertices and by $2$ because it may be walked in either direction.

Neither is tractable. At $n = 20$ there are already about $2.4 \times 10^{18}$ orderings, so a machine checking a billion per second would need roughly seventy years.

## Held-Karp

Dynamic programming does much better than $n!$, though still not polynomially. The **Bellman-Held-Karp** algorithm builds up over **subsets** of vertices rather than orderings.

Fix a start vertex $1$. For a subset $S \subseteq V$ containing $1$, and a vertex $x \in S$, define

$$
P_{S,x} =
\begin{cases}
1 & \text{if some path from } 1 \text{ to } x \text{ visits exactly the vertices of } S \\
0 & \text{otherwise}
\end{cases}
$$

A Hamiltonian cycle exists exactly when some neighbour $x$ of $1$ has $P_{V,x} = 1$: that path covers everything and the edge back to $1$ closes it.

The recurrence removes $x$ and asks where the path came from. A path covering $S$ and ending at $x$ must have reached $x$ from some neighbour $y$ of $x$ inside $S$, along a path covering $S \setminus \{x\}$:

$$
P_{S,x} = \max_{y \in (S \cap N(x)) \setminus \{1\}} P_{S \setminus \{x\},\, y}
$$

with the base case $P_{\{1,x\},x} = 1$ whenever $x$ is a neighbour of $1$.

```pseudocode
for x in N(1):
    P[{1, x}][x] = 1

for k = 3 to n:
    for each subset S of size k containing 1:
        for x in S, x != 1:
            P[S][x] = max over y in (S ∩ N(x)) \ {1} of P[S \ {x}][y]

return true if P[V][x] = 1 for some x in N(1)
```

Summing the work over subset sizes gives the cost:

$$
\sum_{k=3}^{n}\ \sum_{\substack{S \subseteq V,\ |S| = k,\ 1 \in S}}\ \sum_{\substack{x \in S,\ x \neq 1}} O(n)
= \sum_{k=3}^{n} \binom{n-1}{k-1}(k-1)\,O(n)
= O(n^2 2^n)
$$

since the binomial coefficients over all $k$ sum to $2^{n-1}$ and each inner factor is at most $n$. Space is $O(n 2^n)$, one bit for every subset and endpoint, and that memory is the practical limit rather than the time.

:::note An open question from the source
The source asks whether bitmasks could improve the space complexity and leaves it there. It is left open here.
:::

## Counting cycles by inclusion-exclusion

A different exponential algorithm trades the huge table for a small one, keeping only $O(n^2)$ space at the cost of more time. It counts Hamiltonian cycles instead of searching for one, and reports existence when the count is positive.

For $S \subseteq V \setminus \{1\}$, let $W_S$ be the set of **walks** of length $n$ that start and end at $1$ and never visit any vertex of $S$. Walks are easy to count, unlike paths: $|W_S|$ is the $(1,1)$ entry of $A_S^n$, where $A_S$ is the adjacency matrix with the rows and columns of $S$ zeroed out.

A closed walk of length $n$ from $1$ that misses no vertex must visit all $n$ of them, and having only $n$ steps it cannot repeat any, so it is exactly a Hamiltonian cycle. Inclusion-exclusion over which vertices are excluded therefore isolates them:

$$
\text{number of Hamiltonian cycles} = \frac{1}{2}\sum_{S \subseteq V \setminus \{1\}} (-1)^{|S|}\,|W_S|
$$

The factor of $\tfrac12$ removes the double count from walking each cycle in both directions.

```pseudocode
Z = (A^n)[1][1]
for each non-empty S ⊆ V \ {1}:
    Z += (-1)^|S| * (A_S^n)[1][1]
return Z / 2 > 0
```

Each matrix power costs $O(n^3 \log n)$ by repeated squaring, or $O(n^{2.81}\log n)$ with Strassen's algorithm, and there are $2^{n-1}$ subsets, so the total is $O(2^n \cdot n^3 \log n)$. Slower than Held-Karp in time, but the space drops from $O(n2^n)$ to $O(n^2)$, which is what makes it usable at sizes where the table would not fit.

:::warning Signs and unions
The single alternating sum above is the whole statement. Writing it as "the walks from $|W_\emptyset|$ minus the union of the $|W_{\{i\}}|$" invites two mistakes: a union of *sets* cannot be subtracted from a *number*, and expanding the union by inclusion-exclusion introduces a $(-1)^{k+1}$ that then has to be negated again when it is subtracted. Collecting everything into $\sum_S (-1)^{|S|}|W_S|$ avoids both, and is what the pseudocode does.
:::

## Special cases that are easy

### Grid graphs

A **grid graph** $M_{m,n}$ has the cells of an $m \times n$ grid as vertices, joined when they are horizontally or vertically adjacent. Here the question collapses to a parity check.

> For $m, n \geq 2$, the grid graph $M_{m,n}$ has a Hamiltonian cycle **if and only if** $m$ or $n$ is even.

:::proof A parity argument
Colour each vertex by the parity of $x + y$, like a chessboard. Two vertices are adjacent exactly when they differ by one in a single coordinate, so adjacent vertices always have **opposite** parity, and every step of a walk flips the colour.

A cycle must return to its starting vertex, hence to the starting colour, so it takes an even number of steps. A Hamiltonian cycle visits all $mn$ vertices and so has length $mn$, which forces $mn$ to be even, and a product is even exactly when one of its factors is.
:::

The same colouring shows the grid graph is [[bipartite-graphs|bipartite]], and that generalizes:

> If $G$ is bipartite with parts $A$ and $B$ and $|A| \neq |B|$, then $G$ has no Hamiltonian cycle.

A Hamiltonian cycle in a bipartite graph must alternate sides at every step, so it uses the two sides equally often and they must be equal in size. The converse fails: equal sides do not guarantee a Hamiltonian cycle.

### Hypercubes

The **hypercube** $Q_D$ has the $2^D$ binary strings of length $D$ as vertices, joined when they differ in exactly one bit, so every vertex has degree $D$.

> $Q_D$ has a Hamiltonian cycle for every $D > 1$.

:::proof Induction on the dimension
For $D = 2$ the hypercube is a four-cycle, which is its own Hamiltonian cycle.

Assume $Q_K$ has a Hamiltonian cycle $C$ for some $K \geq 2$. Delete one edge of $C$ to leave a Hamiltonian **path** through all of $Q_K$, running from some vertex $a$ to some vertex $b$.

$Q_{K+1}$ consists of two copies of $Q_K$, those strings starting with $0$ and those starting with $1$, plus an edge joining each string to its counterpart in the other copy. Take the Hamiltonian path in the $0$ copy, from $0a$ to $0b$; cross the joining edge from $0b$ to $1b$; take the same path reversed through the $1$ copy, from $1b$ back to $1a$; and cross back from $1a$ to $0a$. That covers every vertex of $Q_{K+1}$ once and closes, so it is a Hamiltonian cycle.
:::

![Two copies of the square Q2 joined into the cube Q3, with a Hamiltonian path traced through each copy and two joining edges closing them into a single cycle.](../../../assets/hamiltonian-graphs/hypercube-induction.png)

The construction is the **Gray code**: listing the vertices in cycle order gives a sequence of binary strings in which consecutive entries differ in one bit.

:::note Not written up
The source's todo also names the **Petersen graph** as the standard example of a non-Hamiltonian graph and does not develop it. It is left open here.
:::

### Dirac's theorem

Enough edges force a Hamiltonian cycle regardless of arrangement.

> **Dirac's theorem.** If $G$ has $n \geq 3$ vertices and every vertex has degree at least $n/2$, then $G$ has a Hamiltonian cycle.

Read socially: if everyone in a room knows at least half the others, they can all be seated around one table with each person beside acquaintances. The threshold is sharp, and dropping just below $n/2$ admits graphs with no Hamiltonian cycle.

:::proof Longest path, then rotate
**The graph is connected.** Take any two vertices $x$ and $y$. Their neighbourhoods have at least $n/2$ vertices each and both live inside the $n$ vertices of the graph, so if $x$ and $y$ were non-adjacent with no common neighbour, the two disjoint neighbourhoods plus $x$ and $y$ themselves would need more than $n$ vertices. So $x$ and $y$ are adjacent or share a neighbour.

**Now take a longest path** $P = (v_1, \ldots, v_k)$. Every neighbour of $v_1$ lies on $P$, since a neighbour outside it would extend the path and contradict maximality, and the same holds for $v_k$.

**There is an index $i$ with $v_1$ adjacent to $v_i$ and $v_k$ adjacent to $v_{i-1}$.** Consider the $k-1$ positions $i = 2, \ldots, k$. At least $n/2$ of them have $v_1$ adjacent to $v_i$, and at least $n/2$ of them have $v_k$ adjacent to $v_{i-1}$. Since $k \leq n$, those two sets of positions total at least $n$ within at most $n-1$ slots, so by pigeonhole some position lies in both.

**That gives a cycle on $P$'s vertices**, namely

$$
(v_1, v_2, \ldots, v_{i-1}, v_k, v_{k-1}, \ldots, v_i, v_1)
$$

which uses each vertex of $P$ exactly once.

**Finally the cycle covers everything.** If some vertex $w$ were off the cycle, connectivity would give a path from $w$ to it, and entering the cycle at any vertex and then walking round would produce a path longer than $P$, contradicting maximality. So $k = n$ and the cycle is Hamiltonian.
:::

Dirac's condition is constructive. Starting from any single vertex, extending the path while possible and rotating as in the proof when it is not, a Hamiltonian cycle is found in $O(n^2)$. The high minimum degree is what guarantees an extension or a rotation is always available.
