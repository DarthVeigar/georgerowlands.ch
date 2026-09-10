---
title: Matchings
type: concept
created: 2026-09-10
updated: 2026-09-10
tags: [theory, math, optimization]
status: draft
sources: ["src:267afa61d0"]
---

# Matchings

Jobs have to be handed out to workers, and no worker can take two jobs while no job can go to two workers. A dating app pairs people off, and nobody is paired twice. Both are the same question about a [[graphs|graph]]: pick a set of edges that share no endpoints.

> $M \subseteq E$ is a **matching** if every two **distinct** edges $e, f \in M$ are disjoint, $e \cap f = \emptyset$.

Because no two of its edges touch, a matching is also called an **independent edge set**. A vertex is **matched**, or covered, when one of the matching's edges is incident to it, and the matching is **perfect** when every vertex is matched, which forces $|M| = |V|/2$.

How large a matching can be depends entirely on the shape of the graph. A graph with an odd number of vertices can never have a perfect matching, since one vertex is always left over. A star, however many leaves it has, has matchings of size at most $1$, because every edge passes through the centre.

## Maximal is not maximum

Two different notions of "as big as possible" are easy to confuse, and the difference matters.

- A matching is **maximal** when no further edge can be added without breaking the definition. It is a local condition: nothing can be improved by a single step.
- A matching is **maximum**, or maximum-cardinality, when no matching anywhere in the graph is larger. It is a global condition.

Every maximum matching is maximal; the converse fails. On the path $a - b - c - d$ with three edges, taking the middle edge $\{b,c\}$ gives a maximal matching of size $1$, since both other edges touch it, while $\{a,b\}$ together with $\{c,d\}$ is a matching of size $2$.

A maximal matching is easy to build greedily in $O(m)$: walk the edges, take any edge whose endpoints are both still free, and move on. What makes this worth doing despite settling for maximal is a guarantee:

> A maximal matching is at least half the size of a maximum matching.

The reason is that every edge of a maximum matching must touch some edge of the maximal one, or the greedy pass would have taken it, and each maximal edge can be touched by at most two maximum edges, one at each endpoint.

## Hall's theorem

For [[bipartite-graphs|bipartite graphs]] there is an exact condition for when one side can be matched completely. Write $N(S)$ for the set of vertices adjacent to anything in $S$.

> **Hall's theorem.** Let $G = (A \uplus B, E)$ be bipartite. Then $G$ has a matching covering all of $A$, so $|M| = |A|$, **if and only if** $|S| \leq |N(S)|$ for every $S \subseteq A$.

One direction is immediate: if some set $S$ of jobs collectively has fewer than $|S|$ qualified workers between them, those jobs cannot all be filled. The other direction, that no such bottleneck means a full matching exists, is the substantial half and goes by induction on $|A|$.

A corollary due to Frobenius follows: **every $k$-regular bipartite graph has a perfect matching**. Regularity forces the two sides to be equal in size and makes Hall's condition hold automatically, since the $k|S|$ edge-endpoints leaving $S$ can be absorbed by no fewer than $|S|$ vertices. Bipartiteness is essential here; the corollary is false for general regular graphs, and a single odd cycle is a counterexample.

:::note Open questions from the source
The source records several questions it does not settle, and they are left open here rather than answered.

- Whether a maximal matching is also an edge dominating set.
- How the $O(|E|)$ construction for the $k$-regular bipartite case works when $k$ is not a power of two, noting that the power-of-two case uses Eulerian tours.
- Whether a graph can be described as a union of perfect matchings.
- An exercise result that a $(k,\ell)$-regular bipartite graph, with $A$-side degree $k$ and $B$-side degree $\ell$, has a matching of size $|A|$ when $k \geq \ell$, kept here as stated but not proved.
:::

## Augmenting paths

The route to a **maximum** matching is the augmenting path. An **augmenting path** starts and ends at unmatched vertices and alternates between edges outside the matching and edges inside it. Because it begins and ends outside, it has one more non-matching edge than matching edge, so flipping every edge along it, taking those outside and dropping those inside, leaves a valid matching one edge larger.

That gives both an algorithm and a stopping criterion: keep finding augmenting paths until none exists, at which point the matching is maximum.

For bipartite graphs the **Hopcroft-Karp** algorithm finds them in batches with a breadth-first search and reaches a maximum matching in $O(\sqrt{|V|}\,|E|)$.

For general graphs augmenting paths are harder, because an odd cycle can be entered and left in ways a bipartite search never encounters. **Edmonds' blossom algorithm** handles this by contracting such cycles, running in $O(|V|^2 |E|)$. Micali-Vazirani and Gabow-Tarjan bring general graphs down to the same $O(\sqrt{|V|}\,|E|)$ as the bipartite case, and for dense graphs a matrix-multiplication approach by Mucha, Sankowski and Zych reaches $O(|V|^{2.376})$.

:::note Not written up here
The source records that the proofs surrounding augmenting paths are "all rather lengthy and not very intuitive" and does not give them. They are left out here too.
:::
