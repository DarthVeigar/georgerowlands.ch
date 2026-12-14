---
title: Graphs
type: concept
created: 2026-09-10
updated: 2026-09-10
tags: [theory, math]
status: draft
sources: ["src:55a8adf2a5"]
---

# Graphs

A **graph** records which things are related to which. It is a pair $G = (V, E)$ where $V$ is a set of **vertices** and $E$ is a set of **edges**, each edge an unordered pair $\{u, v\}$ of vertices. When $\{u,v\} \in E$ the vertices $u$ and $v$ are **adjacent**, or neighbours, and the edge is **incident** to both of them.

The definition is almost content-free, which is the source of its usefulness: anything that can be phrased as "these entities, and which pairs of them are related" is a graph. For the moment we exclude two things that complicate the definitions, and add them back later where they matter: **multiple edges** between the same pair, and **self-loops** $\{u, u\}$.

Take a social network in which the vertices are people and an edge means the two are friends, with no edge meaning they are not:

- $V = \{\text{Bob}, \text{Alice}, \text{Michael}, \text{Urs}, \text{Karen}, \text{John}\}$
- $E = \{\{\text{Bob}, \text{Alice}\},\allowbreak \{\text{Bob}, \text{Michael}\},\allowbreak \{\text{Alice}, \text{Urs}\},\allowbreak \{\text{Alice}, \text{Karen}\}\}$

![Six people as dots joined by four edges: Bob to Alice and to Michael, Alice to Urs and to Karen, with John standing apart, joined to nobody.](../../../assets/graphs/friendship-graph.webp)

Three quantities describe such a graph immediately.

- The **order** of a graph is its number of vertices, $|V|$. This one has order $6$.
- The **degree** of a vertex $v$, written $\deg(v)$, is the number of edges incident to it. Here $\deg(\text{Alice}) = 3$, so Alice has the most friends.
- An **isolated vertex** has degree $0$. John is isolated: he is in the network but connected to nobody.

:::warning Adjacency is not an equivalence relation
It is tempting to read "$u$ is adjacent to $v$" as an [[equivalence-relations|equivalence relation]], since it is visibly symmetric on an undirected graph. It is not, and it fails both of the other two conditions.

It is not **reflexive**, because reflexivity would require $\{v, v\} \in E$ for every vertex, which is exactly the self-loop just excluded. It is not **transitive**, and the graph above is its own counterexample: Bob is adjacent to Alice and Alice is adjacent to Urs, but Bob and Urs are not adjacent, which is the whole point of a friendship network.

The relation that *is* an equivalence relation is **connectivity**, "there is a path from $u$ to $v$", and its equivalence classes are exactly the [[connected-components]]. Reflexivity holds by the empty path, symmetry by reversing a path, and transitivity by concatenating two. The distinction matters because the partition into components depends on it.
:::

## The handshaking lemma

Degrees and edges are not independent. Summing every vertex's degree counts every edge exactly twice, once from each end:

$$
\sum_{v \in V} \deg(v) = 2|E|
$$

The name comes from reading it as a room of people shaking hands. Each handshake involves two outstretched arms, so counting arms always gives twice the number of handshakes. Two consequences follow immediately, and both get used later.

**The average degree is $2|E|/|V|$.** Dividing the lemma by $|V|$ gives it directly. Since an average is bracketed by the extremes, there must exist vertices $x, y \in V$ with

$$
\deg(x) \geq \frac{2|E|}{|V|} \qquad \text{and} \qquad \deg(y) \leq \frac{2|E|}{|V|}
$$

**The number of odd-degree vertices is even.** Split the sum by parity, writing $V_{\text{even}}$ and $V_{\text{odd}}$ for the vertices of even and odd degree:

$$
\sum_{v \in V} \deg(v) = \sum_{v \in V_{\text{even}}} \deg(v) + \sum_{v \in V_{\text{odd}}} \deg(v) = 2|E|
$$

The total is even and the first group is a sum of even numbers, hence even, so the second group must be even too. A sum of odd numbers is even only when there is an even count of them, so $|V_{\text{odd}}|$ is even. No graph has exactly one vertex of odd degree.

A graph in which every vertex has the same degree $k$ is **$k$-regular**. By the lemma such a graph has $k|V| = 2|E|$, which already tells you that $k$ and $|V|$ cannot both be odd.

## Directed graphs

The friendship graph assumed the relation runs both ways. Many do not: "liked a post", "links to", "depends on". A **directed graph** takes $E$ to be a set of **ordered** pairs $(u, v)$, called arcs or directed edges, where $(u,v)$ and $(v,u)$ are different edges. This is the ordinary distinction between a set and a tuple, applied to edges.

For an arc $(u,v)$, the starting vertex $u$ is the **tail**, initial vertex or direct predecessor, and the vertex the arrowhead touches, $v$, is the **head**, terminal vertex or direct successor.

Reusing the same six people, but with an edge meaning "liked the other's post":

- $E = \{(\text{Bob},\text{Alice}),\allowbreak (\text{Bob},\text{Michael}),\allowbreak (\text{Alice},\text{Urs}),\allowbreak (\text{Alice},\text{Karen}),\allowbreak (\text{Karen},\text{Alice})\}$

![The same six people with directed arcs: Bob to Alice and to Michael, Alice to Urs, and a two-headed arc between Alice and Karen where each has liked the other.](../../../assets/graphs/directed-likes.webp)

Degree splits in two:

- the **in-degree** $\deg_{\text{in}}(v)$ counts arcs pointing at $v$, so $\deg_{\text{in}}(\text{Alice}) = 2$,
- the **out-degree** $\deg_{\text{out}}(v)$ counts arcs pointing away, so $\deg_{\text{out}}(\text{Alice}) = 2$.

And the split gives two new kinds of vertex, replacing the single notion of isolation:

- a **source** has in-degree $0$, so edges only flow out of it. Bob is a source.
- a **sink** has out-degree $0$, so edges only flow into it. Michael and Urs are sinks.

The handshaking lemma still holds in the form $\sum_v \deg_{\text{in}}(v) = \sum_v \deg_{\text{out}}(v) = |E|$, since each arc contributes one head and one tail.

## Weighted graphs

Often the edge carries a number: a distance, a cost, a capacity, a similarity. A **weighted graph** is a triple $G = (V, E, w)$ with a weight function $w: E \to \mathbb{R}$ assigning a number to each edge.

A road network is the standard picture, with cities as vertices and the distance in kilometres as the weight.

![A triangle of three cities, London, Paris and Berlin, with each edge labelled by the distance between its endpoints: 343, 933 and 878 kilometres.](../../../assets/graphs/weighted-cities.webp)

Every unweighted graph is the special case $w \equiv 1$, which is worth remembering because it lets one algorithm cover both, and it is why breadth-first search finds shortest paths on unweighted graphs.

## Complete graphs and density

A **complete graph** has every possible edge: every vertex adjacent to every other. The complete graph on $n$ vertices is written $K_n$, and it fixes the maximum number of edges any graph on $n$ vertices can have. Counting them means connecting the first vertex to the other $n-1$, the second to the $n-2$ not already covered, and so on:

$$
(n-1) + (n-2) + \cdots + 1 = \sum_{i=1}^{n-1} i = \frac{n(n-1)}{2} = \frac{|V|(|V|-1)}{2}
$$

which is also just the number of ways to choose an unordered pair, $\binom{n}{2}$; see [[binomial-coefficient]].

![The complete graph on five vertices, with all ten possible edges drawn, labelled K five.](../../../assets/graphs/complete-graph.webp)

With the maximum known, the **density** of a graph is the fraction of possible edges it actually has, a number between $0$ and $1$ measuring how close the graph is to complete:

$$
D = \frac{|E|}{\frac{|V|(|V|-1)}{2}} = \frac{2|E|}{|V|(|V|-1)}
$$

In a directed graph each ordered pair is available, so there are $|V|(|V|-1)$ possible edges rather than half that, and the density loses its factor of two:

$$
D = \frac{|E|}{|V|(|V|-1)}
$$

![Three versions of the same vertex set with progressively more edges drawn, showing the density rising from a sparse graph towards a fully connected one.](../../../assets/graphs/density.png)

Density is also what decides how a graph should be stored, which is the next section.

## Storing a graph

Three representations are in common use. The choice is not cosmetic: it changes both the memory an algorithm needs and the cost of its inner loop, often by a factor of $|V|$. Writing $n = |V|$ and $m = |E|$ throughout, the deciding property is density, because real graphs are overwhelmingly **sparse**, with $m$ closer to $n$ than to $n^2$.

### Adjacency matrix

An $n \times n$ matrix whose entries say which pairs are adjacent, holding $0$ and $1$ for an unweighted graph and the weights for a weighted one.

![A four-vertex undirected graph beside its four by four adjacency matrix, with a one in every cell whose row and column are joined by an edge, symmetric about the diagonal.](../../../assets/graphs/adjacency-matrix.png)

The convention here is that `G[x][y]` holds the edge **from** `x` **to** `y`, so the row is the source and the column the destination.

```java
int[][] G = new int[n][n];
```

For an undirected graph both `G[x][y]` and `G[y][x]` are set, so the matrix is symmetric, $G = G^\top$, and only one triangle is strictly needed. For a directed graph only `G[x][y]` is set and $G \neq G^\top$ in general.

A missing edge in a weighted graph needs a sentinel, and the choice interacts with the algorithm consuming it. Zero is free, being what the array already holds, and wrong whenever $0$ is a legal weight. `Integer.MAX_VALUE` stands in for infinity and suits shortest-path relaxation, but overflows when two such entries are added. `null` is unambiguous and forces the boxed `Integer[][]`, at a real cost in memory and indirection.

The problem is the $O(n^2)$ space, nearly all of it wasted. A graph with a million vertices and five million edges would need a trillion cells to hold five million facts. Only a graph close to complete earns the matrix.

![A weighted directed graph on five vertices beside its adjacency matrix, where each cell holds the weight of the arc from its row vertex to its column vertex and zero where no arc exists.](../../../assets/graphs/adjacency-matrix-weighted.png)

### Edge list

The most literal representation stores only the edges, mirroring $G = (V, E)$:

```java
class Edge {
    int from, to, weight;
}
```

This uses $O(m)$ memory, optimal for the edges themselves, but leaves the vertices implicit: isolated vertices vanish, and counting vertices means scanning every edge. Adding an explicit vertex list brings it to $O(n + m)$. An edge list is the natural input wherever an algorithm sweeps over edges without looking up neighbours, Kruskal's minimum spanning tree being the standard case.

### Adjacency lists

The representation that usually wins keeps, for each vertex, a list of its neighbours: an array indexed by vertex, holding a list whose length varies per vertex.

Space is $O(n + m)$, which for a sparse graph is the difference between linear and quadratic memory. The larger gain is that iterating the neighbours of $v$ costs $O(\deg(v))$ rather than $O(n)$, and that is exactly why [[breadth-first-search|BFS]] and [[depth-first-search|DFS]] run in $O(n+m)$ on lists and $O(n^2)$ on a matrix. The one thing the matrix does better is answering "is there an edge between $x$ and $y$" in $O(1)$, where a list needs $O(\deg(x))$.

| | Adjacency matrix | Edge list | Adjacency list |
| --- | --- | --- | --- |
| Space | $O(n^2)$ | $O(n + m)$ | $O(n + m)$ |
| Is $\{x,y\}$ an edge? | $O(1)$ | $O(m)$ | $O(\deg(x))$ |
| Iterate neighbours of $x$ | $O(n)$ | $O(m)$ | $O(\deg(x))$ |
| Iterate all edges | $O(n^2)$ | $O(m)$ | $O(n + m)$ |
| Add an edge | $O(1)$ | $O(1)$ | $O(1)$ |

One implementation detail is a genuine trap rather than a slip. Guarding against duplicate edges with a linear `contains` scan over the neighbour list costs $O(\deg(v))$ per insertion, so building a graph edge by edge becomes $O(m \cdot \deg)$ rather than $O(m)$. That is the kind of hidden quadratic that only surfaces on large inputs. A set per vertex, or allowing duplicates and cleaning up afterwards, avoids it.

## Graphs versus networks

The two words are used interchangeably, and the difference is terminology rather than mathematics. A **network** is a graph with a real-world interpretation attached, so the social network above is a network, while $K_5$ is a graph. Along with the word goes a change of vocabulary:

| Graphs | Networks |
| --- | --- |
| Vertices | Nodes |
| Edges | Links |

Nothing in the theory changes, but the literature splits along this line: graph theory tends towards exact algorithms and proofs, network science towards statistics of large observed graphs, which is the material in [[connected-components]] and beyond.

:::info A different sense of the word graph
Before graph theory, "graph" usually means the *graph of a function*: the set of ordered pairs $(x, f(x))$ for $x$ in the domain, drawn as a curve on a Cartesian plane. Formally, for $f$ with domain $D$ and range $R$, the graph of $f$ is

$$
G(f) = \{(x, y) \mid x \in D,\ y = f(x)\}
$$

which is a picture of how inputs map to outputs, and has nothing to do with vertices and edges. The collision is unfortunate and permanent. See [[functions]] for that sense of the word.
:::
