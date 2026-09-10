---
title: Bipartite Graphs
type: concept
created: 2026-09-10
updated: 2026-09-10
tags: [theory, math]
status: draft
sources: ["src:eba642eba3"]
---

# Bipartite Graphs

A [[graphs|graph]] $G$ is **bipartite** when its vertices split into two disjoint sets with every edge running between them and none inside either:

$$
V = A \uplus B \qquad \text{and} \qquad E \subseteq \big\{\,\{a, b\} \mid a \in A,\ b \in B\,\big\}
$$

This is the 2-mode case of an [[multirelational-graphs|$n$-mode network]]: two kinds of vertex, and edges only between kinds. People and the films they rated, authors and their papers, customers and their purchases.

![Five people on the left and five films on the right, joined by edges labelled with ratings, with no edge joining two people or two films.](../../../assets/bipartite-graphs/two-mode-network.webp)

Several familiar families are bipartite whatever their size: paths, cycles of **even** length, trees, and hypercubes. Odd cycles are the obstruction, and in fact the only one, which is what makes bipartiteness cheap to test.

![Several small bipartite graphs with their two vertex groups drawn apart, showing that every edge crosses between the groups.](../../../assets/bipartite-graphs/bipartite-examples.png)

:::info Testing bipartiteness
A graph is bipartite **if and only if** it contains no odd cycle. Two-colouring by [[breadth-first-search|breadth first search]] decides it in $O(n+m)$: colour the start vertex, colour every neighbour with the opposite colour, and if an edge is ever found joining two vertices of the same colour, the search has closed an odd cycle and the graph is not bipartite. This is also the $\chi(G) \leq 2$ case of [[graph-coloring|graph colouring]], and the only case of it that is easy.
:::

Bipartite structure is what makes [[matchings|matchings]] tractable: Hall's theorem and the Hopcroft-Karp algorithm both need it, and neither extends to general graphs without much heavier machinery.

## Projections

Analysis usually wants a graph on **one** kind of vertex. Given people and the events they attended, the interesting object is often the graph on people alone, with two people joined when they have something in common. Building it is called a **bipartite network projection**, and there are several ways to do it, differing in what weight the projected edge gets.

Take three events and nine people:

![Nine people on the left and three events on the right, with an edge wherever a person attended an event: seven at the concert, four at the open day, and two at the birthday party.](../../../assets/bipartite-graphs/event-bipartite.webp)

### Simple projection

Join two people whenever they share at least one neighbour of the type being removed. Every event becomes a **clique** among its attendees, and the projection is the union of those cliques.

![The nine people alone, joined wherever they attended an event together, with the three pairs who shared two events accented.](../../../assets/bipartite-graphs/event-projection.webp)

This immediately shows who has been in the same room as whom. It also shows the method's weakness: a single large event dominates the picture, since seven concert-goers alone contribute $\binom{7}{2} = 21$ edges, all indistinguishable from the edge between two people who only ever met at a two-person birthday party.

### Weighted projection

Keep the same edges and weight each one by **how many** neighbours the pair shares:

$$
w_{ab} = \sum_{k \in V_2} d_k^a \, d_k^b
$$

where $V_2$ is the vertex set being projected away and $d_k^a$ is $1$ when $a$ and $k$ are joined and $0$ otherwise. The product is $1$ exactly when both attended $k$, so the sum counts shared events.

In the example Michael, Urs and Karen went to both the concert and the open day, so those three pairs weigh $2$ and every other pair weighs $1$. Dividing through by the largest weight normalizes the result into $[0,1]$.

### Newman-weighted projection

Counting shared events still treats a stadium concert and a small birthday party alike, though meeting someone at a two-person party says far more than being in a crowd of five thousand with them. The Newman weighting, also called the collaboration weighting, discounts each shared neighbour by how many other people were there:

$$
w_{ab} = \sum_{k \in V_2} \frac{d_k^a \, d_k^b}{\deg(k) - 1}
$$

Dividing by $\deg(k) - 1$ shares one unit of credit among the other attendees, so an event with two people contributes a full $1$ to that pair while an event with seven contributes only $\tfrac{1}{6}$ to each pair.

The three weightings on the same data, with the concert at degree $7$, the open day at $4$ and the birthday at $2$:

| Pair | Shared events | Simple | Weighted | Newman |
| --- | --- | --- | --- | --- |
| Alice, Bob | birthday | 1 | 1 | $\tfrac{1}{1} = 1$ |
| Bob, Michael | concert | 1 | 1 | $\tfrac{1}{6} \approx 0.17$ |
| John, Michael | open day | 1 | 1 | $\tfrac{1}{3} \approx 0.33$ |
| Michael, Urs | concert, open day | 1 | 2 | $\tfrac{1}{6} + \tfrac{1}{3} = 0.5$ |

The simple projection cannot tell any of these apart. The weighted one separates the last row from the rest. Only the Newman weighting notices that Alice and Bob, who share a single event, have the strongest tie in the graph, because that event was a party of two.

### Overlap weighted projection

A fourth option measures the **fraction** of each pair's neighbourhoods that coincide, using the Jaccard index:

$$
w_{ab} = \frac{|N(a) \cap N(b)|}{|N(a) \cup N(b)|}
$$

This normalizes by activity rather than by event size. Someone who attends everything overlaps with everyone in absolute terms, but their Jaccard similarity to any one person stays low, because the union in the denominator grows with them.
