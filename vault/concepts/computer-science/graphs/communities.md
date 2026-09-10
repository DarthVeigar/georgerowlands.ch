---
title: Communities
type: concept
created: 2026-09-10
updated: 2026-09-10
tags: [theory, math]
status: draft
sources: ["src:20205742fe"]
---

# Communities

A **community** is a set of vertices better connected to each other than to the rest of the [[graphs|graph]]. Real networks are full of them, because they form around something: a family, a workplace, a topic, a hobby.

[[connected-components|Connected components]] are the crudest case, where a group has *no* edges at all to the rest. The interesting communities are subtler, being well connected inside and merely less connected outside.

![A network whose vertices fall into several densely connected groups joined by a few edges between them.](../../../assets/communities/communities.png)

Two families of approach run through this page. **Rule-based** definitions say exactly what shape a community must have, and range from very strict to progressively relaxed. **Clustering algorithms** impose no shape and instead optimize a score.

## Neighbourhoods

Everything below is phrased in neighbourhoods, so the notation needs pinning down. The **neighbourhood** $N(v)$ of a vertex is the set of vertices joined to it by an edge, which is the **open** neighbourhood, excluding $v$. The **closed** neighbourhood $N[v] = N(v) \cup \{v\}$ includes $v$ itself.

:::warning The brackets are the whole distinction
Square brackets include the vertex, round brackets do not. It is easy to write $N[c] = \{a,b,d\}$ when the vertex $c$ has neighbours $a$, $b$ and $d$, but that set is $N(c)$; the closed neighbourhood is $N[c] = \{a,b,c,d\}$. The distinction matters wherever a formula counts a neighbourhood's size, which is most of them, and it is what makes several [[link-prediction|link prediction]] scores come out right.
:::

## Cliques and their relaxations

### Cliques

A **clique** is a [[graphs|complete]] subgraph: every vertex joined to every other. In a social network that is a group who all know each other; in a communication network it is redundant wiring.

![A graph with two overlapping cliques highlighted, each a set of vertices all mutually connected.](../../../assets/communities/cliques.png)

Cliques are the strictest possible notion of community, and correspondingly rare and expensive to find. Deciding whether a clique of a given size exists is NP-complete.

:::note Not yet written up
The source notes that clique algorithms divide into finding a **maximal** clique and finding cliques of a **given size**, and does not go further. That is left open here.
:::

### Clustering coefficient

Rather than demanding a clique, the **clustering coefficient** measures how close a neighbourhood comes to being one. The **local** coefficient at $v$ asks what fraction of the possible edges among $v$'s neighbours are actually present:

$$
C(v) = \frac{2 \cdot |\{\text{edges among } N(v)\}|}{|N(v)| \cdot (|N(v)| - 1)}
$$

The denominator is the number of pairs among $|N(v)|$ neighbours, so the ratio lands in $[0,1]$, reaching $1$ exactly when the neighbourhood is a clique.

![Two graphs with the same centre vertex and the same three neighbours, one with the neighbours fully joined giving coefficient one, the other with no edges among them giving coefficient zero.](../../../assets/communities/clustering-coefficient.webp)

Averaging over the vertices gives a single number for the graph:

$$
\bar{C}(G) = \frac{1}{|V|}\sum_{v \in V} C(v)
$$

:::warning Average clustering is not global clustering
This average is the **average clustering coefficient**, due to Watts and Strogatz. It is often called the global clustering coefficient, and that name belongs to a different quantity, the **transitivity**:

$$
T(G) = \frac{3 \times \text{number of triangles}}{\text{number of paths of length two}}
$$

The two disagree, and can disagree badly. The average weights every vertex equally, so a large number of low-degree vertices dominates it; transitivity weights every triangle equally, so high-degree vertices dominate. A network of many small cliques plus one huge star has high average clustering and low transitivity. [[all-pairs-shortest-paths|Counting triangles]] from the adjacency matrix is what feeds the second formula.
:::

### k-core

A **$k$-core** relaxes the clique condition to a degree condition: a subgraph in which every vertex has at least $k$ neighbours **within the subgraph**.

![The same graph decomposed into its one-core, two-core and three-core, each nested inside the previous.](../../../assets/communities/k-cores.png)

The cores nest, since a $k$-core is contained in every $j$-core for $j < k$, and peeling them off is exactly the degeneracy peeling used for [[graph-coloring|greedy colouring]]: repeatedly deleting vertices of degree below $k$ leaves the $k$-core, and the largest $k$ for which a non-empty core survives is the graph's **degeneracy**.

The condition is still demanding. A vertex genuinely embedded in a community, but with only $k-1$ neighbours inside it, is excluded outright.

### p-clique

A **$p$-clique** fixes that by making the requirement proportional rather than absolute. Here $p$ is a fraction, and a vertex qualifies when at least that fraction of **its own** edges stay inside the subgraph.

In a $0.5$-clique every member has at least half its edges within the group. A vertex with three connections, two of them inside, now qualifies where a $3$-core would have rejected it for having too few.

### n-clique

An **$n$-clique** relaxes in a different direction, bounding distance rather than density: a maximal subgraph in which every pair of vertices is joined by a path of length at most $n$. A $1$-clique is an ordinary clique.

:::warning Two unrelated meanings of "$k$-clique"
A clique on $k$ vertices is often called a $k$-clique, so a triangle is a $3$-clique. That is not what $n$-clique means here. When a source writes "$4$-clique" without saying which it means, the ambiguity is real.
:::

Two consequences are surprising, and both come from the path being allowed to run through vertices **outside** the subgraph.

The subgraph's own **diameter can exceed $n$**. If the short route between two members goes through a non-member, the distance measured inside the subgraph is longer than the distance that qualified them.

![A two-clique whose own diameter is three, because the qualifying paths between its members run through vertices outside it.](../../../assets/communities/n-clique-diameter.png)

The subgraph can even be **disconnected**, for the same reason: two pieces joined only through outside vertices still satisfy the distance condition while sharing no internal route.

![Two different two-cliques of one graph, each disconnected, because including a linking vertex would force a different vertex out.](../../../assets/communities/n-clique-disconnected.png)

## Clustering

Clustering drops the rules and optimizes instead. Approaches split into **bottom-up**, starting with every vertex alone and merging, and **top-down**, starting with one cluster and splitting.

### Girvan-Newman

Girvan-Newman is top-down and works by **removal** rather than grouping. It repeatedly computes the **edge betweenness** of every edge, the [[centrality|betweenness]] measure applied to edges, and deletes the highest.

The reasoning is that the edges carrying the most shortest paths are the bridges between communities, since traffic between two groups is funnelled through whatever few edges join them. Deleting them separates the groups, and the [[connected-components|components]] that fall out are the clusters.

![A graph annotated with the edge betweenness of every edge, the highest being the edges joining two dense groups.](../../../assets/communities/girvan-newman-before.png)

![The same graph after the highest-betweenness edge has been removed, splitting it towards two components.](../../../assets/communities/girvan-newman-after.png)

The cost is the problem. One round of edge betweenness is $O(|V||E|)$, and it must be recomputed after every deletion, giving roughly $O(|V||E|^2)$, which on a sparse graph is about $O(n^3)$. That rules it out for large networks.

### Label propagation

The **label propagation algorithm** (LPA) is bottom-up and much cheaper, running in near-linear time per round.

Preparation has two steps. Give every vertex a unique label, $0$ through $|V|-1$; these labels become the clusters. Then [[graph-coloring|colour the graph]], so that no two adjacent vertices share a colour, which is what lets a whole colour class be updated at once without a vertex reacting to a neighbour's change in the same sweep.

Then iterate. Taking the colours in a fixed order and the vertices within each colour in a fixed order, look at each vertex's neighbours' labels and adopt the most common one. Ties are broken by rule: keep the current label if it is among the most common, otherwise take the highest-valued of the tied labels. Any consistent rule works. Repeat until no label changes.

:::example One sweep
![A graph whose vertices each carry a unique initial label and a colour from the preparatory colouring.](../../../assets/communities/lpa-1.png)

Processing order is blue $B, F$, then green $D, A, H, C$, then brown $E, G$.

Vertex $B$ has label $1$ and neighbours labelled $0, 2, 3, 4$. Every neighbouring label occurs once, so the tie-break applies, and since $B$'s own label is not among them it takes the highest, $4$. Vertex $F$ resolves the same way and takes $7$.

![The graph after the blue vertices have been updated.](../../../assets/communities/lpa-2.png)

![The graph after the green vertices have been updated.](../../../assets/communities/lpa-3.png)

![The final state after the brown vertices, with two labels surviving and so two clusters.](../../../assets/communities/lpa-4.png)

One sweep suffices here, leaving two clusters: the vertices labelled $4$ and those labelled $7$.
:::

LPA is fast and simple, which makes it the usual choice on large graphs, and it is **not deterministic**: different colour and vertex orders give different clusterings. Running it several times and taking the most frequent result is the standard mitigation.

:::note Open questions from the source
The source marks this section with a wish to redraw the figures processing the graph alphabetically, asks what to do when more than two clusters are wanted, and notes that LPA might be presented in the context of semi-supervised labelling. All are left open here.
:::

### Modularity and Louvain

The Louvain algorithm optimizes a score called **modularity**, which measures how much better a clustering is than chance.

The idea is to compare the edges falling inside clusters against the number that would fall inside if the same degrees were wired at random:

$$
Q = \frac{1}{2m}\sum_{i,j \in V}\left(A_{ij} - \frac{\deg(i)\deg(j)}{2m}\right)\delta(c_i, c_j)
$$

where $A_{ij}$ is the weight of the edge between $i$ and $j$, $\delta(c_i,c_j)$ is $1$ when both are in the same cluster and $0$ otherwise, and $m$ is the total edge weight, so $2m = \sum_{i,j} A_{ij}$ and $m = |E|$ for an unweighted graph.

Subtracting the chance term is what stops the score being maximized by putting everything in one cluster. Modularity ranges over $[-\tfrac12, 1]$; anything above $0$ beats random wiring, and above about $0.3$ is conventionally taken as real community structure.

**Louvain** maximizes it greedily in two alternating phases:

1. **Local moving.** With every vertex initially alone, consider moving each vertex into a neighbouring cluster and make the move that increases modularity most, or leave it if none does. Sweep until no move helps.
2. **Aggregation.** Contract each cluster to a single vertex, with a self-loop carrying the total weight of the edges inside it and edges to other contracted vertices carrying the total weight between them.

Then repeat on the smaller graph. Each round works on a graph much smaller than the last, which is what makes Louvain fast enough for networks with millions of vertices, and the aggregation step is what lets it find communities at several scales.

![Successive rounds of the Louvain algorithm, each contracting the clusters found in the previous round into single vertices.](../../../assets/communities/louvain.png)
