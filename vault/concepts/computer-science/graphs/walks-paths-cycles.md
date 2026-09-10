---
title: Walks, Paths and Cycles
type: concept
created: 2026-09-10
updated: 2026-09-10
tags: [theory, math]
status: draft
sources: ["src:55a8adf2a5"]
---

# Walks, Paths and Cycles

A [[graphs|graph]] is often a map of somewhere you can move through. Picture each vertex as a house and each edge as a gravel path between two of them, and the question becomes which houses you can reach and by what routes. Nearly every graph algorithm is phrased in the vocabulary this section defines.

## Subgraphs

A **subgraph** of $G = (V,E)$ is a graph formed by taking a subset of the vertices together with a subset of the edges among them. The whole graph counts as a subgraph of itself, and so does the result of deleting any collection of vertices and edges, provided no edge is left with a missing endpoint.

An **induced subgraph** is the special case where the edges are not chosen freely: pick a vertex subset $S \subseteq V$ and keep *every* edge of $G$ with both endpoints in $S$. The vertex set alone determines the induced subgraph, written $G[S]$, so "the subgraph induced by these vertices" is unambiguous where "a subgraph on these vertices" is not.

## Walks

A **walk** is the direct formalization of following the gravel paths: a sequence of vertices in which consecutive entries are joined by an edge.

> A sequence of vertices $(v_1, v_2, \ldots, v_k)$ with $v_i \in V$ for all $i$ is a **walk** if $\{v_i, v_{i+1}\} \in E$ for all $1 \leq i < k$.

The **length** of a walk is the number of edges it uses, so the walk above has length $k-1$. A vertex $v$ is **reachable** from $u$ if some walk starts at $u$ and ends at $v$, and reachability is the relation that [[connected-components]] is built on.

Leaving home in the morning and returning in the evening gives a **closed walk**.

> A walk $(v_1, v_2, \ldots, v_k)$ is a **closed walk** if $3 \leq k$ and $v_1 = v_k$.

The requirement $3 \leq k$ excludes the degenerate case of standing still, which is not much of a walk. Note that a walk may revisit vertices and edges freely: home to the park, back home, then to the shop and home again is one perfectly good closed walk.

:::warning What is even about a closed walk
A closed walk enters and leaves each vertex the same number of times, so the number of edge-*traversals* it makes at any vertex is even, counting a traversal each time the walk arrives or departs. That is a statement about the walk.

It is not a statement about the graph, and it does not say that the vertices of a closed walk have even degree. A triangle with one extra edge hanging off a corner has a closed walk through that corner, whose degree is $3$. The confusion is worth heading off because the version that *is* about degrees is the theorem behind Euler circuits, where the parity condition applies to a closed walk using every edge exactly once.
:::

## Paths and cycles

Restricting which repeats are allowed gives the two most useful specializations. A **path** never revisits a vertex.

> A walk $(v_1, v_2, \ldots, v_k)$ is a **path** if $v_i \neq v_j$ for all $i \neq j$.

Since revisiting an edge would force revisiting its endpoints, a path never repeats an edge either. Applying the closed-walk idea to a path gives a **cycle**.

> A walk $(v_1, v_2, \ldots, v_k)$ is a **cycle** if $4 \leq k$, $v_1 = v_k$, and $v_i \neq v_j$ for all $1 \leq i < j \leq k-1$.

The distinctness condition has to stop short of the final vertex, because $v_1 = v_k$ is what makes the walk closed in the first place. Requiring every pair to differ, endpoints included, would define nothing at all: no sequence can satisfy both conditions. With the endpoints excused, $k = 4$ gives the shortest possible cycle in a simple graph, $(v_1, v_2, v_3, v_1)$, a triangle.

Between "repeats nothing" and "repeats anything" sits a third option, forbidding repeated *edges* while allowing repeated vertices. Open, this is a **trail**; closed, a **circuit**. The six terms are exactly the combinations of two questions:

| | Repeated vertices | Repeated edges | Open or closed |
| --- | --- | --- | --- |
| **Walk** | allowed | allowed | open |
| **Closed walk** | allowed | allowed | closed |
| **Trail** | allowed | not allowed | open |
| **Circuit** | allowed | not allowed | closed |
| **Path** | not allowed | not allowed | open |
| **Cycle** | not allowed | not allowed | closed |

Every definition carries over to directed graphs unchanged, except that consecutive vertices now need an arc pointing the right way. A route that exists in the underlying undirected graph may not exist as a directed walk, which is what makes strong connectivity a stricter condition than ordinary connectivity.

## Acyclic graphs

A graph is **acyclic** if it contains no cycle. Stating it in terms of cycles matters: the tempting phrasing "there is no path from $v$ back to $v$" is vacuous, since a path may not repeat a vertex and so can never return anywhere.

![A directed acyclic graph drawn in four levels, with vertex five as the only source at the top and every arc pointing downwards, so no route returns to where it started.](../../../assets/walks-paths-cycles/acyclic-graph.webp)

Acyclicity is a strong structural promise, and a surprising number of algorithms are built on it. A [[topological-ordering|topological ordering]] exists exactly when a directed graph is acyclic, which is why the abbreviation **DAG**, for directed acyclic graph, is so common. Dependency graphs, build systems, task schedules and probabilistic graphical models are all DAGs by construction, and detecting an accidental cycle in one is a standard use of [[depth-first-search]].

## Trees and forests

A **tree** is a graph that is both connected and acyclic. Those two conditions together force a much stronger property:

> In a tree there is exactly **one** path between any two vertices.

At least one path exists because the tree is connected. If two different paths joined the same pair of vertices, following one out and the other back would produce a cycle, which acyclicity forbids. So the path is unique, and this uniqueness is what makes trees the backbone of so many data structures.

![A tree drawn with a single route between two marked vertices, and beside it the same graph after adding a second route, which closes a cycle and stops it being a tree.](../../../assets/walks-paths-cycles/tree-vs-cycle.png)

Dropping the connectivity requirement but keeping acyclicity gives a **forest**: any acyclic graph at all. Each of its [[connected-components|connected components]] is itself connected and acyclic, so a forest is precisely a disjoint collection of trees, which is where the name comes from.

![Three graphs side by side: a general graph containing a cycle, a tree with no cycle and one component, and a forest made of several disjoint trees.](../../../assets/walks-paths-cycles/graph-tree-forest.png)

Trees carry enough structure of their own to be worth separate treatment, including rooted trees, traversal orders, and the balanced search trees built on them.
