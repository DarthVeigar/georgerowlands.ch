---
title: Multirelational Graphs
type: concept
created: 2026-09-10
updated: 2026-09-10
tags: [theory, math]
status: draft
sources: ["src:eba642eba3"]
---

# Multirelational Graphs

The [[graphs|basic definition]] allows one edge between a pair of vertices and one kind of relation. Real networks rarely oblige. A social network carries friendships, follows and likes at once; a transport network carries roads, rail and flights; and between any two cities there may be several distinct roads.

Two relaxations cover this. A **multigraph** permits more than one edge between the same pair, so $E$ becomes a multiset rather than a set. A **multirelational graph** permits edges of several **types**, which usually implies a multigraph as well, since two vertices may be related in more than one way at once.

![Three cities joined by several separate curved edges, three between the first pair and two between another, showing parallel edges that a simple graph cannot represent.](../../../assets/multirelational-graphs/multigraph.webp)

Adding a second edge type turns the same picture into a multirelational graph. Nothing about the vertices changes; only the edges gain a label saying what kind of relation each one is.

![The same three cities, with some connections drawn in grey as roads and others in orange as flights, so each pair may be joined by more than one kind of link.](../../../assets/multirelational-graphs/multirelational-graph.webp)

## Multiplex graphs

A multirelational graph can be pulled apart into **layers**, one per edge type, each layer holding the same vertex set and only the edges of its own kind. The result is a **multiplex graph**, and the two views carry the same information.

![A multirelational graph separated into stacked layers, each layer holding the same vertices but only one type of edge.](../../../assets/multirelational-graphs/multiplex-layers.png)

The layered view is often the more useful one, because each layer is an ordinary graph and every algorithm from the rest of this track applies to it unchanged. Questions that span layers, such as whether two people connected in one layer tend to be connected in another, are what the multiplex framing is for.

## Signed graphs

A **signed graph** attaches a sign to each edge rather than a weight: positive for one kind of relation, negative for its opposite. Allies and enemies, trust and distrust, agreement and disagreement.

Since a pair can be related positively or negatively, a signed graph is a multirelational graph with exactly two edge types.

![Five people joined by green edges for alliances and red edges for rivalries, so each relationship carries a sign rather than a weight.](../../../assets/multirelational-graphs/signed-graph.webp)

### Balance theory

The interesting question about a signed graph is whether it is stable. **Structural balance theory** answers it through triangles.

A **triad** is a set of three vertices with all three edges present. A triad is **balanced** when its number of negative edges is **even**, counting zero as even. Since each edge is $+$ or $-$, there are four sign patterns, and the rule splits them two and two:

| Triad | Negative edges | Balanced | Reading |
| --- | --- | --- | --- |
| $+\,+\,+$ | 0 | yes | three mutual friends |
| $+\,-\,-$ | 2 | yes | the enemy of my enemy is my friend |
| $+\,+\,-$ | 1 | no | two friends who are enemies of each other |
| $-\,-\,-$ | 3 | no | three mutual enemies |

![Four triads on the same three people, the two balanced ones with an even number of negative edges shown above the two unbalanced ones with an odd number.](../../../assets/multirelational-graphs/balanced-triads.png)

The unbalanced cases are the ones under social pressure. If Alice and Bob are both allied with Eve while being enemies of each other, Eve is caught between them, and the configuration tends to resolve, either by Alice and Bob reconciling or by Eve dropping one of them. Three mutual enemies is unstable for the mirror-image reason: any two of them have a common enemy and a reason to combine.

A whole signed graph is **balanced** when every one of its triads is balanced. Reading a triad as a cycle of length three, $C_3$, points at the general statement: balance is a condition on cycles, and the theorem behind it is that a signed graph is balanced exactly when its vertices can be split into two groups with all positive edges inside the groups and all negative edges between them.

:::warning An even count of negatives, not a simple one
The rule is about parity, not about how few negatives there are. A triad with two negative edges is balanced while one with a single negative edge is not, which is the opposite of what "fewer conflicts is more stable" would suggest. The parity reading is what makes "the enemy of my enemy is my friend" come out balanced.
:::

## N-mode networks

A different generalization concerns the **vertices** rather than the edges. An **$n$-mode network** has $n$ kinds of vertex, and edges may only join vertices of different kinds. An ordinary graph is a 1-mode network, having one kind of vertex and no such restriction.

The 2-mode case is by far the most common, and it is exactly a [[bipartite-graphs|bipartite graph]]: people and the films they rated, authors and the papers they wrote, customers and the products they bought. That case is common enough, and has enough machinery of its own, to be treated separately.
