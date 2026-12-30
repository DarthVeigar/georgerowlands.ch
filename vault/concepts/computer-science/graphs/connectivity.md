---
title: Connectivity
type: concept
created: 2026-09-10
updated: 2026-12-30
tags: [theory, math]
status: draft
sources: ["src:32fee03245"]
---

# Connectivity

[[connected-components|Connected or disconnected]] is a yes-or-no question, and it is too coarse. Some connected graphs fall apart if a single vertex fails; others survive losing many. **Connectivity** measures which, by asking how much has to be removed before the graph comes apart.

![Two graphs with the same vertices and similar edge counts, one falling apart on a single removal and one not, asking which is more connected.](../../../assets/connectivity/which-is-more-connected.svg)

[[graphs|Density]] is one attempt at this and a poor one, because it counts edges without looking at where they are. A graph can be dense and still hang on one vertex. Counting **removals to disconnection** looks at structure directly, which is also why the same quantity is called graph **resilience**: it is exactly the number of component failures a network survives.

## Vertex connectivity

> A graph $G = (V,E)$ is **$k$-connected** if $|V| \geq k+1$ and, for every $X \subseteq V$ with $|X| < k$, the induced subgraph $G[V \setminus X]$ is connected.

The $|V| \geq k+1$ requirement stops the definition being trivially satisfied by removing everything.

Being $k$-connected implies being $(k-1)$-connected, so the useful statement is always the **largest** $k$ that holds, called the vertex connectivity $\kappa(G)$. The [[graphs|complete graph]] $K_n$ has $\kappa = n-1$, since no removal short of taking all but one vertex can disconnect it.

A set $X$ whose removal disconnects the graph is a **separator**, which gives an equivalent definition:

> A graph is $k$-connected if every separator has size at least $k$.

Fixing two vertices, a **$u$-$v$ separator** is a set whose removal leaves no route from $u$ to $v$.

### Menger's theorem

Finding the smallest separator sounds like a search over subsets. It is not, because separator size is exactly a path count.

Two $u$-$v$ paths are **internally disjoint** when they share no vertex except $u$ and $v$. Each such path must be broken separately, since breaking one leaves the others intact, so $k$ internally disjoint paths force every separator to have at least $k$ vertices.

![Three routes from u to v sharing no interior vertex, so no separator of fewer than three vertices can disconnect them.](../../../assets/connectivity/internally-disjoint-paths.webp)

**Menger's theorem** says the converse also holds, so the bound is tight:

> For $u \neq v$, every $u$-$v$ separator has size at least $k$ **if and only if** there are at least $k$ internally disjoint $u$-$v$ paths.

Equivalently, the size of the smallest $u$-$v$ separator equals the **maximum** number of internally disjoint $u$-$v$ paths. This is a min-max theorem of the same family as max-flow min-cut, and it turns connectivity into something a flow algorithm can compute.

![The source's own illustration of three internally disjoint paths between two vertices, with a separator of size three formed by taking one interior vertex from each.](../../../assets/connectivity/disjoint-paths-source.png)

## Edge connectivity

The same story with edges. A graph is **$k$-edge-connected** if removing fewer than $k$ edges always leaves it connected, and an **edge separator** is a set of edges whose removal disconnects it. Menger's theorem has a matching form with **edge-disjoint** paths, which may share vertices but no edges.

Two bounds follow immediately. Removing every edge at any vertex isolates it, so edge connectivity cannot exceed the smallest degree. And removing a vertex removes all its edges at once, so vertex connectivity cannot exceed edge connectivity:

$$
\kappa(G) \;\leq\; \lambda(G) \;\leq\; \min_{v \in V} \deg(v)
$$

## Bridges and articulation points

The extreme cases have their own names, and they are where the algorithms are.

A **bridge**, or cut edge, is an edge whose removal increases the number of connected components. A graph has a bridge exactly when its edge connectivity is $1$.

An **articulation point**, or cut vertex, is a vertex whose removal does the same. A graph has one exactly when its vertex connectivity is $1$.

![The same graph twice: on the left the single edge joining two triangles is accented as the bridge, on the right the two vertices it joins are accented as the articulation points.](../../../assets/connectivity/bridge-and-cut-vertices.webp)

Removing each edge and re-running a search costs $O(m(n+m))$. **Tarjan's algorithm** finds all of them in one [[depth-first-search|DFS]], in $O(n+m)$.

### How Tarjan's algorithm works

The idea rests on the DFS edge classification. In an undirected graph the only edges are tree edges and back edges, and a back edge is the only way to reach an ancestor without going through the tree.

Alongside the discovery time $\mathrm{pre}[v]$, keep a **low-value** $\mathrm{low}[v]$: the smallest discovery time reachable from $v$'s subtree, either by descending and taking a back edge or by taking one directly. It starts equal to $\mathrm{pre}[v]$ and is lowered as the search returns.

Then, on backtracking from a child $c$ of $v$:

- if $\mathrm{low}[c] > \mathrm{pre}[v]$, nothing in $c$'s subtree can reach $v$ or above without the edge $(v,c)$, so that edge is a **bridge**;
- if $\mathrm{low}[c] \geq \mathrm{pre}[v]$, nothing in $c$'s subtree can reach **above** $v$, so removing $v$ strands the subtree and $v$ is an **articulation point**.

The two conditions differ only in the equality, and the reason is precise. A bridge is about the edge, so a back edge landing exactly on $v$ still saves it. An articulation point is about the vertex, which is being removed, so a back edge landing on $v$ saves nothing and the subtree must reach strictly above.

The **root** needs its own rule, since it has no ancestors to be cut off from: the root is an articulation point exactly when it has more than one child in the DFS tree.

![The possible back edges in the depth-first search tree and how they decide whether v is an articulation point. Only the subtree of c₁ has a back edge to an ancestor of v. If we remove v, then the subtrees of c₂ and c₃ are cut off, so v is an articulation point. The crossed out edges can't exist, because there are no edges between two different branches of the tree.|700](../../../assets/connectivity/pre-and-low-values.webp)

```java
private int time;                          // shared, not a parameter
private int bridges;
private boolean[] cut;

public void tarjan(List<List<Integer>> adj) {
    int n = adj.size();
    boolean[] visited = new boolean[n];
    int[] pre = new int[n], low = new int[n];
    cut = new boolean[n];
    time = 1;
    bridges = 0;
    for (int v = 0; v < n; v++) {
        if (!visited[v]) dfs(v, -1, adj, visited, pre, low);
    }
}

private void dfs(int node, int parent, List<List<Integer>> adj,
                 boolean[] visited, int[] pre, int[] low) {
    visited[node] = true;
    pre[node] = low[node] = time++;
    int children = 0;

    for (int neighbor : adj.get(node)) {
        if (neighbor == parent) continue;
        if (!visited[neighbor]) {
            children++;
            dfs(neighbor, node, adj, visited, pre, low);
            low[node] = Math.min(low[node], low[neighbor]);
            if (low[neighbor] > pre[node]) bridges++;                  // a bridge
            if (low[neighbor] >= pre[node] && parent != -1) {
                cut[node] = true;                                      // an articulation point
            }
        } else {
            low[node] = Math.min(low[node], pre[neighbor]);            // a back edge
        }
    }

    if (parent == -1 && children > 1) cut[node] = true;                // the root rule
}
```

:::warning The clock cannot be a parameter
Passing the timestamp counter into the recursion by value is the same trap as on [[depth-first-search]]: Java copies it, the increment is lost on return, and every subtree restarts from the same time. The `pre` and `low` comparisons then compare meaningless numbers and the algorithm silently reports the wrong bridges. It has to be a field, an `int[1]`, or a returned value.
:::

## Blocks

Bridges and articulation points cut a graph into pieces with no further cut points, and those pieces are worth naming.

Define a relation on the **edges**: $e \sim f$ when $e = f$ or some cycle contains both. Reflexivity and symmetry are immediate; transitivity is not, and is proved with Menger's theorem. The relation is an [[equivalence-relations|equivalence relation]], and its classes are the **blocks**.

![A graph with its blocks in different colours, overlapping exactly at the articulation points.](../../../assets/connectivity/blocks.svg)

Blocks are also called **biconnected components**. Most are 2-connected, which is where the name comes from, and the exceptions are worth knowing: a bridge is a block all by itself and is not 2-connected, since removing either endpoint disconnects it. So a block is a maximal 2-connected subgraph **or** a single bridge.

Two blocks overlap in at most one vertex, and where they do, that vertex is an articulation point. Contracting this structure gives the **block-cut tree**, a [[bipartite-graphs|bipartite]] graph whose two sides are the articulation points and the blocks, with an edge whenever a point lies in a block.

![A graph beside its block-cut tree, the tree's vertices being the graph's blocks and articulation points.](../../../assets/connectivity/block-cut-tree.png)

That it is a **tree** follows from the definition: a cycle in it would put its edges in one block, collapsing the very vertices the cycle ran through.

Blocks make some algorithms cheaper, because a change inside one block cannot affect routing in another: every route between blocks passes through an articulation point. A road network is the standard illustration. When a road closes, only its own block needs recomputing, and everything beyond the articulation points is untouched.

Such clean articulation points are rarer in practice than the example suggests. For traffic in Switzerland the Gotthard tunnel is about the only one.
