---
title: Breadth First Search
type: concept
created: 2026-09-10
updated: 2026-09-10
tags: [theory, math]
status: draft
sources: ["src:bc3d183aee"]
---

# Breadth First Search

**Breadth first search** (BFS) and [[depth-first-search|depth first search]] (DFS) are the two ways to systematically visit every vertex of a [[graphs|graph]] reachable from a starting point. Almost every other graph algorithm is one of them with bookkeeping added.

They differ only in the order of visiting. DFS follows one route as far as it goes and backtracks when it gets stuck. BFS visits everything at the current distance from the start before moving one step further out, going as wide as possible before going deeper, which is where the name comes from.

![An animation of the same graph traversed twice, with depth first search running down one branch to its end before backtracking, and breadth first search sweeping outward one level at a time.](../../../assets/breadth-first-search/traversal-comparison.gif)

## The algorithm

The level-by-level order falls out of a **queue**, since first-in-first-out is exactly what defers a newly discovered vertex until everything discovered earlier has been handled. Enqueue the start and mark it visited; then repeatedly dequeue a vertex and enqueue each of its unvisited neighbours, marking them as they go in. Stop when the queue empties.

Marking a vertex visited at the moment it is *enqueued*, rather than when it is dequeued, is what keeps each vertex out of the queue more than once. It is safe here in a way it is not for DFS.

```java
public void bfs(boolean[][] graph, int start) {
    boolean[] visited = new boolean[graph.length];
    Queue<Integer> queue = new LinkedList<>();
    queue.add(start);
    visited[start] = true;
    while (!queue.isEmpty()) {
        int node = queue.poll();
        System.out.println(node);
        for (int i = 0; i < graph.length; i++) {
            if (graph[node][i] && !visited[i]) {
                queue.add(i);
                visited[i] = true;
            }
        }
    }
}
```

Each vertex enters the queue at most once, so the outer loop runs at most $n$ times. With an [[graphs#storing-a-graph|adjacency matrix]], finding the neighbours of a vertex means testing all $n$ candidates, so the inner loop always runs $n$ times regardless of how few neighbours there are. That gives $O(n^2)$.

The wasted work is entirely in the representation, not the algorithm. With adjacency lists, the inner loop for vertex $v$ costs $1 + \deg(v)$ instead of $n$, and summing over every vertex uses the [[graphs|handshaking lemma]]: $\sum_v \deg(v) = 2m$. So the total is $O(n + m)$.

```java
public void bfs(List<List<Integer>> graph, int start) {
    boolean[] visited = new boolean[graph.size()];
    Queue<Integer> queue = new LinkedList<>();
    queue.add(start);
    visited[start] = true;
    while (!queue.isEmpty()) {
        int node = queue.poll();
        System.out.println(node);
        for (int neighbor : graph.get(node)) {
            if (!visited[neighbor]) {
                queue.add(neighbor);
                visited[neighbor] = true;
            }
        }
    }
}
```

A single run reaches exactly the vertices in the start vertex's [[connected-components|connected component]]. Visiting a disconnected graph in full means restarting from each still-unvisited vertex, which is how components are counted.

## What the level order buys

The property that makes BFS more than a traversal is that it discovers vertices in non-decreasing order of distance from the start. When it first reaches a vertex, it has reached it by a path with the fewest possible edges.

That gives **shortest paths in an unweighted graph** for free: record each vertex's discoverer as it is enqueued and the resulting parent pointers spell out a shortest route back to the start. It extends to graphs where every edge has the same weight, since minimizing edges then minimizes total weight, but no further. Once edge weights differ, fewest-edges and least-total-weight come apart, and a priority queue is needed instead of a plain one.

Other standard uses follow from the same traversal:

- finding the [[connected-components|connected components]] of an undirected graph,
- detecting cycles,
- [[topological-ordering|topological sorting]], in the form of Kahn's algorithm,
- testing whether a graph is bipartite, by two-colouring alternate levels and checking no edge joins two vertices of the same colour,
- finding augmenting paths for maximum flow, which is what turns Ford-Fulkerson into the Edmonds-Karp algorithm.
