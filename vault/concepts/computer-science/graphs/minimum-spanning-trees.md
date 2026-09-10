---
title: Minimum Spanning Trees
type: concept
created: 2026-09-10
updated: 2026-09-10
tags: [theory, math, optimization]
status: draft
sources: ["src:5af024d472"]
---

# Minimum Spanning Trees

Take a [[graphs|graph]] whose vertices are the capital cities of Europe, with an edge wherever a direct flight exists and the fare as its weight. Every capital is reachable from every other, so the graph is connected.

A company wants its employees to be able to reach every capital, and wants exactly one route to each, with no redundant alternatives. One route between every pair means no cycles, and reaching everywhere means connected, so what they want is a **tree**. Since it has to include every city, it is a **spanning tree**.

> A **spanning tree** of a graph $G$ is a subgraph that is a tree and contains every vertex of $G$.

![A graph beside several of its spanning trees, each one touching every vertex while using only enough edges to stay connected without closing a cycle.](../../../assets/minimum-spanning-trees/spanning-trees.png)

Every spanning tree of a graph has the same number of edges, $|V| - 1$. One more would close a cycle, and one fewer would leave some vertex unreachable, so the count is forced by the two defining conditions rather than chosen.

Writing the **total weight** of a graph as the sum over its edges,

$$
\mathrm{weight}(G) = \sum_{e \in E} w(e)
$$

the company's real question is which spanning tree is cheapest. That is the **minimum spanning tree** problem.

![A weighted graph beside all of its spanning trees, with their total weights compared and the lightest, at weight eight, marked as the minimum spanning tree.](../../../assets/minimum-spanning-trees/all-spanning-trees.png)

Airfares are never negative, but nothing in the problem requires that. Unlike [[shortest-path|shortest paths]], where a negative cycle destroys the question, negative weights change nothing here: a spanning tree has a fixed number of edges and cannot go round a cycle to accumulate savings. The minimum spanning tree may simply have negative total weight.

## What the algorithms rely on

Three properties do all the work, and every algorithm below is a different order of applying them. Each needs a word of care about ties, which is where the usual informal statements go wrong.

### The cut property

A **cut** is a partition of the vertices into two non-empty disjoint sets $S$ and $T$ with $S \cup T = V$. An edge **crosses** the cut when one endpoint is in $S$ and the other in $T$, and the **cut-set** is the collection of all such edges. Cutting Europe into western and eastern capitals makes the cut-set the flights between the two halves.

> For **any** cut, a minimum-weight edge crossing it belongs to **some** minimum spanning tree. If that minimum crossing edge is unique, it belongs to **every** minimum spanning tree.

![A graph split into two groups of vertices with several edges crossing between them, the lightest crossing edge marked as belonging to the minimum spanning tree.](../../../assets/minimum-spanning-trees/cut-property.png)

The uniqueness clause is not pedantry, it is what the statement can honestly claim. If two crossing edges tie for lightest, an MST may use either, so no *particular* one is in every MST. The proof is an exchange argument: take any MST not containing the light crossing edge $e$, add $e$ to it and a cycle forms, and that cycle must cross the cut a second time at some edge $f$. Swapping $f$ for $e$ keeps the tree spanning and does not increase its weight, so an MST containing $e$ exists.

### The cycle property

> If $e$ is the **unique** heaviest edge on some cycle, then $e$ is in no minimum spanning tree.

Suppose an MST contained such an $e$. Removing $e$ splits the tree into two components, so $e$ crosses that cut. Its cycle leaves one component and must return, so the cycle contains another edge crossing the same cut, and that edge is strictly lighter than $e$ because $e$ was the unique heaviest on the cycle. Swapping it in reconnects the tree at strictly lower weight, contradicting minimality.

![A cycle inside a graph with its heaviest edge marked, that edge being the one no minimum spanning tree can use.](../../../assets/minimum-spanning-trees/cycle-property.png)

:::warning The heaviest edge in a cycle can be in an MST if it ties
Drop the word "unique" and the property becomes false. In a triangle whose three edges all weigh $5$, every edge is a heaviest edge of that cycle, and every spanning tree of the triangle uses two of them. The exchange argument breaks at exactly the point where it needs the replacement to be *strictly* lighter.
:::

### The minimum-cost edge

The lightest edge in the whole graph is a special case of the cut property: any cut separating its two endpoints has it as a minimum crossing edge, so it lies in some MST. If it is uniquely lightest, it lies in every MST.

## Uniqueness

A graph can have several minimum spanning trees, and ties in the weights are the reason. Where two edges of equal weight are interchangeable, both choices give the same total.

![Two different spanning trees of the same graph, both of minimum total weight, made possible by two edges sharing a weight.](../../../assets/minimum-spanning-trees/uniqueness.png)

The converse holds cleanly:

> If every edge of the graph has a distinct weight, the minimum spanning tree is unique.

Ties are also not automatically fatal to uniqueness. Adding many equal-weight edges to a graph, all heavier than the heaviest edge already in its MST, leaves that MST both minimum and unique, since none of the new edges could ever lighten it.

:::note Not yet written up
The source marks the uniqueness proof as a todo, sketched as "show that there are two edges that must have the same weight because of the cycle property". It is left open here rather than filled in.
:::

## Boruvka's algorithm

In 1926 the Czech mathematician Otakar Boruvka was asked to work out the cheapest way to electrify Moravia. The graph had houses and power stations as vertices and possible power lines, with their construction costs, as edges. His solution is the oldest of the three algorithms here.

It applies the cut property to every component at once. Start with each vertex as its own component. In each round, every component finds the lightest edge leaving it and all those edges are added at once, merging components. Repeat until one component remains.

```pseudocode
Boruvka(G):
    MST = empty set
    components = each vertex of G on its own
    while number of components > 1:
        for each component C:
            e_C = the minimum-weight edge with exactly one endpoint in C
        add every e_C to the MST
        merge the components joined by those edges
    return MST
```

![An animation of Boruvka's algorithm, each colour marking a component, with every component adding its own lightest outgoing edge each round until one component remains.](../../../assets/minimum-spanning-trees/boruvka.gif)

Each round at least halves the number of components, since every component is merged with at least one other, so there are at most $\log |V|$ rounds. A round scans every edge and then relabels every vertex, costing $O(|V| + |E|)$, giving $O((|V| + |E|)\log|V|)$ overall. The original graph is connected, so $|E| \geq |V| - 1$ and the edges dominate, which is why the bound is usually written $O(|E| \log |V|)$.

:::warning Boruvka needs a tie-breaking rule
With equal weights, two components can each choose an edge in a way that closes a cycle, and the result is not a tree at all. The standard fix is to make the weights artificially distinct by breaking ties on a fixed edge ordering, such as the index each edge was given on input. Any consistent rule works; having none is what breaks the algorithm.
:::

:::note Not yet written up
The source leaves Boruvka's implementation as a todo, noting that every implementation it found uses union-find and that no efficient alternative came to mind. That is right: merging components and testing membership is exactly what union-find is for, and the implementation is left open here pending a union-find page to build on.
:::

## Prim's algorithm

Prim's algorithm grows a single tree rather than merging many. Start from any vertex; repeatedly add the lightest edge joining the tree to a vertex outside it; stop when every vertex is in.

This is the cut property applied to one cut over and over, the cut between the tree so far and everything else. Each added edge is a minimum crossing edge of that cut, so each is safe.

![An animation of Prim's algorithm growing one tree outward from a starting vertex, each step adding the lightest edge that reaches a vertex not yet in the tree.](../../../assets/minimum-spanning-trees/prim.gif)

Done naively, each step scans all the edges to find the lightest one leaving the tree, which is $O(nm)$ in total. On a complete graph $m \in O(n^2)$, so that is $O(n^3)$.

A priority queue fixes it, and the resulting algorithm is structurally almost identical to [[shortest-path|Dijkstra's]]. Each outside vertex keeps a key, the weight of the lightest single edge joining it to the tree, and the queue yields the smallest.

```pseudocode
Prim(G, s):
    d[s] = 0, d[v] = infinity for every other vertex
    parent[v] = none for every vertex
    Q = priority queue of all vertices, keyed by d
    while Q is not empty:
        v = Q.extractMin()
        for each neighbour u of v still in Q:
            if w(v, u) < d[u]:
                d[u] = w(v, u)
                parent[u] = v
                Q.decreaseKey(u, d[u])
    return { (v, parent[v]) : v != s }
```

The cost is the same $O((|V| + |E|)\log |V|)$, again written $O(|E|\log|V|)$.

The one difference from Dijkstra is the quantity being minimized, and it is the whole difference between the two problems. Dijkstra keys a vertex by $d[v] + w(v,u)$, the total distance from the source, because it is building cheapest *routes*. Prim keys it by $w(v,u)$ alone, the cost of one edge, because it is building a cheapest *tree* and does not care how far from the start the vertex is.

The `parent` array is what the source's version was missing. Tracking the tree's total weight only needs the keys, but reporting the actual edges needs to remember which edge set each key, which is the bookkeeping the note there points at.

## Kruskal's algorithm

Kruskal's algorithm sorts the edges and takes them greedily, cheapest first, skipping any edge whose endpoints are already connected.

```pseudocode
Kruskal(G):
    MST = empty set
    sort the edges of G by weight, ascending
    UF = union-find over the vertices of G
    for each edge e = (u, v) in sorted order:
        if UF.find(u) != UF.find(v):
            add e to the MST
            UF.union(u, v)
    return MST
```

Skipping an edge whose endpoints already share a component is exactly refusing to close a cycle, which the cycle property justifies: at the moment such an edge is considered, every other edge on the cycle it would close has already been taken, so all of them are at most as heavy and this one is a heaviest edge of that cycle.

![An animation of Kruskal's algorithm taking edges in increasing order of weight, adding each one that joins two separate pieces and discarding those that would close a cycle.](../../../assets/minimum-spanning-trees/kruskal.gif)

The cost is dominated by the sort. Testing whether two vertices are already connected is the expensive part if done by a traversal, $O(n+m)$ per edge, but a **union-find** structure answers it in near-constant amortized time. That leaves $O(m \log m)$ for the sort, and since $m \leq n^2$ gives $\log m = O(\log n)$, the bound is usually written $O(m \log n)$, matching the other two algorithms.

All three are greedy, all three are justified by the cut property, and they differ only in which cut they apply it to: Kruskal takes the globally lightest safe edge, Prim takes the lightest edge leaving one growing tree, and Boruvka takes the lightest edge leaving every component at once.
