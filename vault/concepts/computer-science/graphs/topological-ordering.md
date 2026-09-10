---
title: Topological Ordering
type: concept
created: 2026-09-10
updated: 2026-09-10
tags: [theory, math]
status: draft
sources: ["src:e874331491"]
---

# Topological Ordering

Read a directed [[graphs|graph]] as a set of dependencies, where an edge from $a$ to $b$ means $a$ must be done before $b$. A **topological ordering** is then an arrangement of the vertices into a sequence in which every dependency is already satisfied by the time each vertex comes up. Finding one is also called topological sorting.

![A directed graph beside its vertices laid out in a line in topological order, with every edge pointing rightwards, and a note that after vertex four several orders are equally valid.](../../../assets/topological-ordering/topological-order.png)

Four properties are visible in that picture, and each is used by the algorithms below.

- **Acyclic.** A graph has a topological ordering **if and only if** it is acyclic. A cycle is a set of tasks each waiting on the next, so whichever is placed first still has an unmet dependency.
- **Sink.** Because the graph is acyclic, at least one vertex has no outgoing edges. Following edges forward can never revisit a vertex, so the walk must stop somewhere, and where it stops is a sink. A sink can always go last.
- **Source.** By the same argument run backwards, at least one vertex has no incoming edges. A source can always go first.
- **Left to right.** The ordering is not unique, and typically many orderings are valid. What every valid one shares is that, laid out in a line, all edges point forwards. An edge pointing backwards would mean a vertex placed before something it depends on, and tracing such an edge would close a cycle.

:::example Getting dressed
The classic illustration is the order in which clothes go on. Socks before shoes, underwear before trousers, trousers before belt, but shirt and socks are independent of each other and may be done in either order.

![A directed graph whose vertices are garments and whose edges are must-be-put-on-before dependencies, such as socks before shoes and trousers before belt.](../../../assets/topological-ordering/getting-dressed.png)

Because independent garments can be interleaved freely, one dependency graph admits many valid dressing sequences.

![The full set of valid topological orders for the getting-dressed graph, showing how independent garments may be interleaved in any relative order.](../../../assets/topological-ordering/getting-dressed-orders.png)
:::

Two algorithms are standard, and both exploit acyclicity. Both run in $O(|V| + |E|)$ on [[graphs#adjacency-lists|adjacency lists]], and both report failure exactly when the graph has a cycle.

## Reverse post-order of a depth first search

[[depth-first-search|DFS]] already produces a **post-order**, the sequence in which vertices finish. Consider the first vertex to finish. Its call returned without recursing anywhere new, so every neighbour was either absent or already visited. In a DAG that means it is a sink, and a sink belongs at the end of a topological ordering.

The argument repeats all the way up: a vertex only finishes once everything reachable from it has finished, so it always finishes *after* all its dependents. Finishing order is therefore reverse dependency order, and **reversing the post-order gives a topological ordering**.

```java
public List<Integer> topologicalOrder(List<List<Integer>> graph) {
    int n = graph.size();
    int[] state = new int[n];         // 0 = unvisited, 1 = on the stack, 2 = finished
    List<Integer> order = new ArrayList<>();

    for (int v = 0; v < n; v++) {
        if (state[v] == 0 && !dfs(graph, v, state, order)) {
            return Collections.emptyList();   // a cycle was found
        }
    }

    Collections.reverse(order);
    return order;
}

private boolean dfs(List<List<Integer>> graph, int node, int[] state, List<Integer> order) {
    state[node] = 1;
    for (int neighbor : graph.get(node)) {
        if (state[neighbor] == 1) return false;                       // back edge: cycle
        if (state[neighbor] == 0 && !dfs(graph, neighbor, state, order)) return false;
    }
    state[node] = 2;
    order.add(node);
    return true;
}
```

:::warning An already-visited neighbour is not a cycle
The natural-looking test, treating any neighbour that is already visited as evidence of a cycle, rejects perfectly good DAGs. In the graph $1 \to 2$, $1 \to 3$, $2 \to 3$, a DFS from $1$ visits $2$, from there visits and finishes $3$, and then, back at $1$, meets $3$ again. Nothing is wrong: that is a forward edge, not a cycle.

A cycle corresponds to a **back edge**, an edge to a vertex whose call is still open. Distinguishing the two needs three states rather than a boolean, which is what `state` above provides: $1$ marks a vertex on the current recursion stack, $2$ marks one already finished. Only an edge into a state-$1$ vertex is a cycle.

The loop over all vertices matters for the same kind of reason. A single DFS from one start only reaches that vertex's descendants, so a DAG in several pieces, or one whose chosen start is not a source, would come back incomplete.
:::

## Kahn's algorithm

The second approach builds the ordering from the front rather than the back. A **source** has no unmet dependencies, so it can be emitted immediately; removing it may leave other vertices with no remaining dependencies, and those become the next sources.

Concretely, compute every vertex's in-degree, put all the in-degree-zero vertices in a queue, and repeatedly take one, append it to the ordering, and decrement the in-degree of each of its successors, enqueueing any that reach zero. When the queue empties, every vertex has been emitted unless some in-degrees never reached zero, which happens exactly when those vertices lie on or below a cycle.

```java
public List<Integer> topologicalOrder(List<List<Integer>> graph) {
    int[] inDegree = new int[graph.size()];
    for (List<Integer> neighbors : graph) {
        for (int neighbor : neighbors) {
            inDegree[neighbor]++;
        }
    }

    Queue<Integer> queue = new LinkedList<>();
    for (int i = 0; i < inDegree.length; i++) {
        if (inDegree[i] == 0) {
            queue.add(i);
        }
    }

    List<Integer> order = new ArrayList<>();
    while (!queue.isEmpty()) {
        int node = queue.poll();
        order.add(node);
        for (int neighbor : graph.get(node)) {
            if (--inDegree[neighbor] == 0) {
                queue.add(neighbor);
            }
        }
    }

    if (order.size() != graph.size()) {
        return Collections.emptyList();   // a cycle was found
    }
    return order;
}
```

Computing the in-degrees touches every edge once, and the main loop dequeues each vertex once and walks each edge once, so the whole thing is $O(|V| + |E|)$.

![Kahn's algorithm run step by step on a graph, repeatedly removing a vertex with no incoming edges and deleting its outgoing edges, which exposes the next sources.](../../../assets/topological-ordering/kahns-algorithm.png)

:::info Sources or sinks
Kahn's algorithm has a mirror image. Peeling off **sinks** instead of sources, using out-degrees rather than in-degrees, is equally valid, but it produces the ordering back to front, so the result must be reversed before it is used. The version above peels sources and needs no reversal, which is why it is the usual one. Whichever end is chosen, the correctness argument is the same: an acyclic graph always has at least one vertex of the relevant degree zero, so the process never gets stuck before finishing.
:::

The two algorithms differ mainly in what falls out alongside the ordering. The DFS version gives the finishing times, which the same traversal can reuse for [[connected-components|strongly connected components]]. Kahn's version processes vertices in dependency-level order and naturally reports *which* vertices are stuck in a cycle, since exactly those are the ones missing from the output.
