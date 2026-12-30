---
title: Shortest Paths
type: concept
created: 2026-09-10
updated: 2026-12-30
tags: [theory, math, optimization]
status: draft
sources: ["src:d7033d7f20"]
---

# Shortest Paths

Given two vertices $u$ and $v$ of a [[graphs|graph]], which route between them is cheapest? The question is the shortest path problem, and what counts as cheapest depends on the graph: fewest edges when the graph is unweighted, least total weight when it is not.

![A maze rendered as a graph, with the route from entrance to exit marked as the shortest path through it.](../../../assets/shortest-path/maze-as-graph.png)

One quantity summarizes all the answers at once. The **diameter** of a graph is the longest of its shortest paths, taken over every pair of vertices, so it measures how far apart the two most distant vertices are. In the friendship graph on [[graphs]] the diameter is $3$, realized between Michael and Karen, whose only route runs Michael, Bob, Alice, Karen.

## Unweighted graphs

With no weights, the shortest path is simply the one with fewest edges, and the distance is that count:

$$
\mathrm{dist}(u, v) = \text{the number of edges on a shortest path from } u \text{ to } v
$$

This is the same problem as a graph whose edges all carry the same positive weight, since minimizing the number of edges then minimizes the total.

[[breadth-first-search|Breadth first search]] already solves it. BFS visits everything at distance $1$ from the source, then everything at distance $2$, and so on, so the first time it reaches the target it has reached it along a path with the fewest edges. Recovering the route rather than just its length needs one extra array, recording which vertex each one was discovered from.

```java
public List<Integer> shortestPath(List<List<Integer>> graph, int start, int target) {
    boolean[] visited = new boolean[graph.size()];
    int[] parent = new int[graph.size()];      // which vertex we arrived from
    Arrays.fill(parent, -1);
    Queue<Integer> queue = new LinkedList<>();
    queue.add(start);
    visited[start] = true;

    while (!queue.isEmpty()) {
        int node = queue.poll();
        if (node == target) break;
        for (int neighbor : graph.get(node)) {
            if (!visited[neighbor]) {
                visited[neighbor] = true;
                parent[neighbor] = node;
                queue.add(neighbor);
            }
        }
    }

    if (target != start && parent[target] == -1) {
        return Collections.emptyList();        // unreachable
    }

    List<Integer> path = new ArrayList<>();    // walk the parents back
    for (int at = target; at != -1; at = parent[at]) {
        path.add(at);
    }
    Collections.reverse(path);
    return path;
}
```

BFS costs $O(n + m)$, and that is the cost whether one target is wanted or all of them: in the worst case the search visits every vertex and edge either way. Finding the distance to one vertex is therefore no cheaper than finding the distance to all, which is why the problem is normally stated as **single-source shortest paths**, one-to-all rather than one-to-one.

Drawing the vertices in levels by distance from the source, with each vertex joined to the one it was discovered from, gives the **BFS tree** or **shortest path tree**. It is a subgraph containing every reachable vertex, and the route from the root to any vertex in it is a shortest path in the original graph.

![A graph redrawn as a tree rooted at the source, with every vertex placed at the level matching its distance from the root.](../../../assets/shortest-path/shortest-path-tree.png)

[[depth-first-search|DFS]] can also be made to find shortest paths here, but BFS is preferred: DFS has no level structure to stop it wandering far away before coming back, and pays the overhead of deep recursion. On a DAG, a [[topological-ordering|topological ordering]] gives a third route, relaxing edges in topological order in $O(n+m)$ even with weights.

## What makes the problem tractable

Two properties hold for shortest paths and are what every algorithm below exploits.

The **triangle inequality** says that detouring through a third vertex never helps:

$$
d(u, v) \leq d(u, w) + d(w, v)
$$

Going from $u$ to $v$ via $w$ is one particular way of getting there, so the best route overall can be no worse. It is not a claim that the direct edge is the shortest route, which is often false; it is a claim about which of two options can win.

![Three vertices with the direct route from u to v drawn against the two-leg route through w, the direct distance never exceeding the sum of the two legs.|480](../../../assets/shortest-path/triangle-inequality.webp)

**Optimal substructure** follows from it. If $v_1, v_2, \ldots, v_k$ is a shortest path from $v_1$ to $v_k$, then every stretch of it is itself a shortest path between its own endpoints. Were some stretch $v_i, \ldots, v_j$ beatable, substituting the better route would beat the whole path, contradicting that it was shortest.

That is what makes the problem a dynamic program rather than a search over all routes. It also means a shortest path is always a **path** and never a longer walk, since with non-negative weights revisiting a vertex only adds cost. Concretely, the distance to $v$ is achieved through one of its in-neighbours:

$$
d(u, v) = \min_{(x,v) \in E} \big( d(u, x) + w(x, v) \big)
$$

which is the equation every algorithm here is solving, differing only in the order they take the vertices.

## Dijkstra's algorithm

For weighted graphs with **non-negative** weights, Dijkstra's algorithm computes the distance from one source to every vertex.

It keeps a tentative distance for each vertex and improves it whenever a better route appears, an update called **relaxation**: if $d[x] + w(x,v) < d[v]$, then $d[v]$ becomes $d[x] + w(x,v)$. The difficulty is knowing when a tentative distance has become final, because relaxing from $x$ is only sound if $d[x]$ is already correct.

Dijkstra's answer is to take the vertices in order of distance. The closest unfinished vertex cannot be improved by any route through a further one, since every remaining route out of the frontier only adds non-negative weight. So a **priority queue** ordered by tentative distance yields vertices in exactly the order that makes each one final on extraction.

```java
public int[] dijkstra(List<List<int[]>> graph, int start) {   // each entry is {neighbor, weight}
    int[] dist = new int[graph.size()];
    Arrays.fill(dist, Integer.MAX_VALUE);
    dist[start] = 0;

    // {vertex, tentative distance}, smallest distance first
    PriorityQueue<int[]> queue = new PriorityQueue<>(Comparator.comparingInt(entry -> entry[1]));
    queue.add(new int[] {start, 0});

    while (!queue.isEmpty()) {
        int[] top = queue.poll();
        int node = top[0];
        if (top[1] > dist[node]) continue;    // a stale entry, already improved on

        for (int[] edge : graph.get(node)) {
            int neighbor = edge[0], weight = edge[1];
            if (dist[node] + weight < dist[neighbor]) {
                dist[neighbor] = dist[node] + weight;
                queue.add(new int[] {neighbor, dist[neighbor]});
            }
        }
    }
    return dist;
}
```

:::warning Java's PriorityQueue has no decrease-key
The textbook statement of Dijkstra calls `decreaseKey` to lower a vertex's priority in place, and `java.util.PriorityQueue` offers no such operation: removing and reinserting is $O(n)$ because it searches linearly for the element.

The usual workaround is the **lazy** variant above. Push a new entry instead of updating the old one, and discard entries whose recorded distance no longer matches `dist` when they surface. A vertex can then appear in the queue several times, so the queue holds up to $m$ entries rather than $n$, which changes no complexity bound and is much simpler than maintaining an index into the heap.
:::

![An animation of Dijkstra's algorithm expanding outward from a source vertex, settling each vertex in order of distance and relaxing the edges leaving it.](../../../assets/shortest-path/dijkstra.gif)

With a binary heap the cost is $O((n + m)\log n)$: $n$ extractions and up to $m$ insertions, each $O(\log n)$. A Fibonacci heap makes decrease-key amortized $O(1)$ while keeping extraction at $O(\log n)$, improving the bound to $O(m + n \log n)$, which matters in theory more than it usually does in practice.

The non-negativity requirement is not a technicality. The argument that an extracted vertex is final assumes that leaving the settled region can only add cost. Allow a negative edge and a vertex can be settled at one distance and then genuinely improved later, which Dijkstra never revisits to notice.

## Bellman-Ford

Bellman-Ford solves the same single-source problem and does tolerate negative weights, at a higher cost of $O(nm)$.

It gives up on choosing a good order. Instead of extracting the closest vertex, it simply relaxes **every edge**, and repeats that $n-1$ times. The justification is a bound on how long a shortest path can be: with no negative cycle, a shortest path never repeats a vertex, so it uses at most $n-1$ edges. Each full pass extends the set of correct distances by at least one more edge of every shortest path, so $n-1$ passes suffice.

```java
public int[] bellmanFord(List<List<int[]>> graph, int start) {   // each entry is {neighbor, weight}
    int[] dist = new int[graph.size()];
    Arrays.fill(dist, Integer.MAX_VALUE);
    dist[start] = 0;

    for (int pass = 0; pass < graph.size() - 1; pass++) {
        for (int u = 0; u < graph.size(); u++) {
            if (dist[u] == Integer.MAX_VALUE) continue;          // nothing to propagate yet
            for (int[] edge : graph.get(u)) {
                if (dist[u] + edge[1] < dist[edge[0]]) {
                    dist[edge[0]] = dist[u] + edge[1];
                }
            }
        }
    }

    for (int u = 0; u < graph.size(); u++) {                      // one pass too many
        if (dist[u] == Integer.MAX_VALUE) continue;
        for (int[] edge : graph.get(u)) {
            if (dist[u] + edge[1] < dist[edge[0]]) {
                return new int[0];                                // still improving: negative cycle
            }
        }
    }
    return dist;
}
```

The `dist[u] == Integer.MAX_VALUE` guard is doing real work. Without it, adding a weight to the sentinel overflows into a large negative number and manufactures shortest paths to vertices that are not reachable at all.

:::example Relaxing edge by edge
Each pass sweeps every edge once, and the distance array fills in as the reachable frontier advances.

![Step one of Bellman-Ford on a five-vertex graph, with only the source at distance zero and the first relaxation setting its neighbour to five.](../../../assets/shortest-path/bellman-ford-relax-1.png)

![Step two, a second pass over every edge, propagating distances one edge further from the source.](../../../assets/shortest-path/bellman-ford-relax-2.png)

![Step three, with a negative edge lowering a distance that an earlier pass had already set.](../../../assets/shortest-path/bellman-ford-relax-3.png)

![Step four, the final pass, after which no edge can be relaxed and the distance array is settled.](../../../assets/shortest-path/bellman-ford-relax-4.png)
:::

### Negative cycles

The one thing Bellman-Ford cannot work around is a **negative cycle**, a cycle whose weights sum to less than zero. Where one exists there is no shortest path at all: going round the cycle again always lowers the total, so distances are unbounded below rather than merely hard to find.

![A directed graph containing a cycle whose edge weights sum to a negative number, so a route can be made arbitrarily cheap by going round it repeatedly.](../../../assets/shortest-path/negative-cycle.png)

Detecting one is free given the algorithm's structure. After $n-1$ passes every genuine shortest path has been found, so an $n$-th pass that still improves something proves that no finite answer exists, which is exactly the second loop above.

:::note Not yet written up
The source lists **A\*** among the shortest-path algorithms and does not cover it, and asks whether the DAG and depth-first variants above are worth working through in full. Both are left open here rather than filled in.
:::
