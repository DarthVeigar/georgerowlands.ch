---
title: Traveling Salesman
type: concept
created: 2026-09-10
updated: 2026-09-10
tags: [theory, math, optimization]
status: draft
sources: ["src:d6b1ee1d9a"]
---

# Traveling Salesman

The **traveling salesman problem** asks for the cheapest round trip visiting every city once. It is the [[hamiltonian-graphs|Hamiltonian cycle]] problem with costs attached, and turning a yes-or-no question into a cheapest-answer question is what makes it the more useful of the two.

Formally, given a complete graph $K_n$ and a cost function $c: V \times V \to \mathbb{R}$, find the Hamiltonian cycle of least total cost:

$$
C^* = \operatorname*{arg\,min}_{C \text{ a Hamiltonian cycle}} \sum_{e \in C} c(e),
\qquad
\mathrm{opt}(K_n, c) = \min_{C} \sum_{e \in C} c(e)
$$

## The reduction, and why approximation is hopeless

TSP is NP-hard, which follows from a one-line reduction. Given any graph $G$ whose Hamiltonicity is in question, build the complete graph on its vertices and set

$$
c(u,v) = \begin{cases} 0 & \{u,v\} \in E(G) \\ 1 & \text{otherwise} \end{cases}
$$

A Hamiltonian cycle of $G$ becomes a tour of cost $0$, and any tour using an edge $G$ lacks costs at least $1$. So $G$ is Hamiltonian exactly when the optimal tour costs $0$.

The same construction rules out approximation. Suppose an algorithm returned, in polynomial time, a tour costing at most $k \cdot \mathrm{opt}$ for some $k > 1$. On the graph above, $\mathrm{opt} = 0$ whenever $G$ is Hamiltonian, and $k \cdot 0 = 0$, so the algorithm would have to return a zero-cost tour, deciding Hamiltonicity in polynomial time.

> Unless P = NP, general TSP admits **no** polynomial $k$-approximation for any constant $k$.

An algorithm is a **$k$-approximation** when it always returns a solution within a factor $k$ of optimal:

$$
\sum_{e \in C} c(e) \leq k \cdot \mathrm{opt}(K_n, c)
$$

## Metric TSP

The impossibility above leans on a cost function that is free to be wildly inconsistent, jumping between $0$ and $1$ with no regard for geometry. Real distances are not like that, and constraining them restores tractability.

**Metric TSP** requires the cost function to behave like a distance:

$$
c(x,y) = c(y,x), \qquad c(x,y) \geq 0, \qquad c(x,z) \leq c(x,y) + c(y,z)
$$

The third condition, the [[shortest-path|triangle inequality]], is the one that does the work: it says a detour never saves money, so **skipping** a city can only make a tour cheaper.

### The double-tree algorithm

That single fact yields a $2$-approximation, built out of parts already available.

1. Find a [[minimum-spanning-trees|minimum spanning tree]] of $K_n$ under $c$, by Prim or Kruskal.
2. **Double every edge** of the tree. Every vertex now has even degree, so the doubled tree has an [[eulerian-graphs|Eulerian tour]].
3. Walk that tour, and **skip** any city already visited, going directly to the next unvisited one.

Step 3 turns a walk that repeats vertices into a Hamiltonian cycle, and by the triangle inequality each shortcut costs no more than the stretch it replaces.

The approximation factor comes out in two steps. Deleting any single edge from a Hamiltonian cycle leaves a spanning tree, so no spanning tree costs more than the optimal tour:

$$
\mathrm{mst}(K_n, c) \leq \mathrm{opt}(K_n, c)
$$

Doubling the tree costs exactly twice the tree, and shortcutting only reduces that, so

$$
\sum_{e \in C} c(e) \;\leq\; 2 \cdot \mathrm{mst}(K_n, c) \;\leq\; 2 \cdot \mathrm{opt}(K_n, c)
$$

The cost is dominated by the spanning tree. On a complete graph $m \in \Theta(n^2)$, so Prim with an array runs in $O(n^2)$, and both the Eulerian tour and the shortcutting are linear, leaving $O(n^2)$ overall.

### Christofides

Doubling every edge is wasteful. All that step 2 needs is for every vertex to have even degree, and only the **odd-degree** vertices of the tree actually need fixing. There is always an even number of them, by the [[graphs|handshaking lemma]], so they can be paired up.

**Christofides' algorithm** pairs them optimally, adding a minimum-weight perfect [[matchings|matching]] on the odd-degree vertices instead of a second copy of the whole tree. That matching costs at most half the optimal tour, which brings the guarantee down to

$$
\sum_{e \in C} c(e) \leq \tfrac{3}{2} \cdot \mathrm{opt}(K_n, c)
$$

The $\tfrac32$ factor stood as the best known approximation for metric TSP from 1976 until it was improved by a very small margin in 2020.
