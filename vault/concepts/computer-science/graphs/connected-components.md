---
title: Connected Components
type: concept
created: 2026-09-10
updated: 2026-09-10
tags: [theory, math]
status: draft
sources: ["src:55a8adf2a5"]
---

# Connected Components

A [[graphs|graph]] need not be in one piece. A **connected component** is a maximal [[walks-paths-cycles|subgraph]] in which every vertex can reach every other, and the components of a graph partition its vertices into groups with no edges running between them.

The partition is not an informal notion, and this is the payoff of getting the relation right. Define $u \sim v$ to mean "there is a path from $u$ to $v$". That relation is an [[equivalence-relations|equivalence relation]]:

- **reflexive**, since the single-vertex walk joins $v$ to itself,
- **symmetric**, by reversing a path,
- **transitive**, by concatenating a $u$-to-$v$ path with a $v$-to-$w$ path, and discarding any repeated section if the result needs to be a path rather than a walk.

Its equivalence classes are exactly the connected components, so every vertex lies in exactly one, and the components are forced rather than chosen. Note that adjacency itself is not an equivalence relation, only reachability is, which is the distinction drawn on [[graphs]].

A graph with a single component is **connected**; one with more is **disconnected**.

## Undirected graphs

In an undirected graph there is only one kind of component, and it is what the eye picks out immediately: a group of vertices with paths between all of them and nothing joining them to the rest.

![A graph whose vertices fall into two groups with no edge running between them, illustrating two connected components.](../../../assets/connected-components/connected-components.png)

Read as a communication network, a component is a set of people who can pass a message between them, possibly through intermediaries. Two components mean two groups that cannot reach each other at all.

Finding them needs no special algorithm. Run [[depth-first-search]] or [[breadth-first-search]] from any unvisited vertex and it will reach precisely that vertex's component; repeating from the next unvisited vertex finds the next component. Counting the restarts counts the components:

```java
public int numberOfConnectedComponents(List<List<Integer>> graph) {
    int n = graph.size();
    boolean[] visited = new boolean[n];
    int count = 0;
    for (int i = 0; i < n; i++) {
        if (!visited[i]) {
            dfs(graph, visited, i);
            count++;
        }
    }
    return count;
}
```

Every vertex and edge is examined once across all the searches, so this costs $O(|V| + |E|)$ in total, not $O(|V| \cdot (|V|+|E|))$: the `visited` array is shared between restarts, so the work is not repeated.

## Directed graphs

Once edges have a direction, "can reach" stops being symmetric, and the single notion splits in two.

### Weakly connected components

The **weakly connected components** are found by ignoring the directions entirely. Formally they are the connected components of the **underlying graph**, the undirected graph with one edge $\{u,v\}$ for each arc $(u,v)$.

![A directed graph whose arcs, with their directions ignored, join the vertices into two groups, giving two weakly connected components.](../../../assets/connected-components/weakly-connected.png)

This is the weaker and easier notion: it asks only whether the vertices are joined at all, so the algorithm above applies unchanged to the underlying graph.

### Strongly connected components

A **strongly connected component** requires the paths to respect the arrows in *both* directions: for every pair $u, v$ in the component there must be a directed path from $u$ to $v$ and one from $v$ to $u$. Following the arcs out from any vertex, you must be able to get back.

![A directed graph partitioned into four strongly connected components, where the vertices within each group can all reach one another following the arrow directions.](../../../assets/connected-components/strongly-connected.png)

Strong connectivity is genuinely more demanding, and a directed graph can be weakly connected in one piece while splitting into many strong components. A single vertex with no return route is a strong component of size one, which is why the counts in the two figures differ so much for graphs of similar shape.

Contracting each strong component to a single vertex always produces a DAG, since a cycle among the contracted vertices would have merged them into one component. That **condensation** is the standard reason to compute strong components: it reduces reasoning about an arbitrary directed graph to reasoning about an acyclic one. Computing them takes $O(|V|+|E|)$ by Tarjan's or Kosaraju's algorithm, both built on the [[depth-first-search|DFS]] finishing order.

## Giant components

In large observed networks the component sizes are usually wildly unequal, with one component containing most of the graph and the rest being fragments. Such a dominant component is called a **giant component**.

The term is descriptive rather than exact. There is no agreed threshold, though it is often applied when a component holds more than half the vertices. It earns its name from random graph theory, where the giant component appears abruptly: as edges are added to a random graph, the largest component stays logarithmically small until the average degree passes $1$, and then rapidly grows to occupy a constant fraction of the graph.
