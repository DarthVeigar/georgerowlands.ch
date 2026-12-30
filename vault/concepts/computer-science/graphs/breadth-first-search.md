---
title: Breadth First Search
type: concept
created: 2026-09-10
updated: 2026-12-30
tags: [theory, math]
status: draft
sources: ["src:bc3d183aee"]
---

# Breadth First Search

The **breadth first search** (BFS) algorithm is probably the simplest algorithm on graphs to understand, and along with [[depth-first-search|depth first search]] (DFS) it is one of the most widely used. Both of these algorithms are used to traverse a [[graphs|graph]], so starting at a given vertex, they visit all the vertices that can be reached from it. The difference between the two algorithms is the order in which they visit the vertices.

Whilst DFS explores the graph by following a path as deep as it can go, hence the name depth first search, BFS visits all the vertices at the present level before moving on to the next level. So it goes as wide as possible before going one level deeper, hence the name breadth first search.

![Comparison of graph traversal using DFS and BFS. The numbers show the order in which the vertices are visited, and the orange vertex is the one that is visited in the current step.|700](../../../assets/breadth-first-search/traversal-comparison.webp)

## The algorithm

The idea of BFS is rather simple when implementing it with a **queue**. We add a starting vertex to the queue and mark it as visited. We then enter a loop where we dequeue a vertex from the queue, add all its unvisited neighbours to the queue and mark them as visited. We continue this process until the queue is empty.

![BFS starting at vertex 1. The orange vertex is taken out of the queue in the current step. The filled purple vertices have already been taken out, and the purple vertices without a filling are waiting in the queue.|680](../../../assets/breadth-first-search/queue-run.webp)

Notice that we mark a vertex as visited when we add it to the queue and not when we take it out again. This is because a vertex can be a neighbour of multiple vertices. So for example in the figure above vertex $4$ is a neighbour of $2$ and of $3$. When we take out $3$, vertex $4$ is still waiting in the queue, but it is already marked and is therefore not added a second time.

If we only marked a vertex when we take it out, then the same vertex could be in the queue multiple times. We can see this in the figure below, where $2$ adds $4$ to the queue a second time. We would then have to check whether a vertex has already been visited after taking it out. The order stays the same, because the first $4$ is still in the same place in the queue. For a [[depth-first-search#using-a-stack|depth first search with a stack]] this is not the case, and there it is important to mark the vertices at the right time.

![The queue before each step, from top to bottom. The orange vertex is at the front and is taken out next. If the vertices are only marked when they are taken out, then 4 is in the queue twice, but the order is the same.|700](../../../assets/breadth-first-search/add-or-take-out.webp)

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

In the implementation above, the outer loop runs at most $n$ times, as every vertex is only added to the queue once. Due to the [[graphs#storing-a-graph|adjacency matrix]] representation of the graph, the inner loop runs $n$ times as well, as we have to check every vertex to see if it is a neighbour of the current vertex. Hence, the time complexity of BFS is $O(n^2)$.

However, if we use adjacency lists to represent the graph, then the work for a vertex $v$ only becomes $1 + \deg(v)$ instead of $n$, where the one operation is to take the vertex out of the queue. If we sum this up over every vertex we can use the [[graphs#the-handshaking-lemma|handshaking lemma]]:

$$
\sum_{v \in V} (1 + \deg(v)) = n + \sum_{v \in V} \deg(v) = n + 2m
$$

So the time complexity becomes $O(n + m)$. This is also true for a directed graph. There we only look at the outgoing edges of each vertex, so the sum is $n + m$.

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

BFS only visits the vertices in the [[connected-components|connected component]] of the starting vertex. If the graph is disconnected and we want to visit all the vertices, then we have to start again from a vertex that hasn't been visited yet. This is also how we can count the connected components of a graph.

## Shortest paths in unweighted graphs

Because BFS goes through the graph level by level, it first visits all the vertices that are one edge away from the start, then all the vertices that are two edges away and so on. This means that when BFS reaches a vertex for the first time, it has also found a [[shortest-path|shortest path]] to it.

:::theorem Shortest paths with BFS
In an unweighted graph, the path over which BFS reaches a vertex has the fewest possible edges of all the paths from the start to this vertex.
:::

:::proof
In the beginning the queue only contains the start, which has distance $0$. Now assume that the queue contains exactly the vertices with distance $d$, and that all the vertices that are closer have already been visited. When we take these vertices out, we add all their unvisited neighbours to the back of the queue. These neighbours can not have a distance of $d$ or less, because then they would have already been visited. So their distance is $d + 1$.

We also don't miss any of them, because every vertex with distance $d + 1$ has a neighbour with distance $d$. So after we have taken out all the vertices with distance $d$, the queue contains exactly the vertices with distance $d + 1$.

More formally, let $a$ be the start and let $\text{dist}(a, b)$ be the number of edges on a shortest path from $a$ to $b$. We write $L_d = \{b \in V \mid \text{dist}(a, b) = d\}$ for the set of all the vertices with distance $d$, so the vertices in level $d$. We want to show that for every level $d$ there is a moment where the queue contains exactly the vertices in $L_d$, and where exactly the vertices in $L_0 \cup L_1 \cup \ldots \cup L_d$ have been visited.

In the beginning this is true for $d = 0$, because $L_0 = \{a\}$. Now assume that it is true for some $d$. A queue returns the vertices in the order in which they were added, so BFS takes out all the vertices in $L_d$ before it gets to any of the new ones. The new vertices are exactly the ones in $L_{d+1}$:

- Every new vertex is in $L_{d+1}$. Let $c$ be a new vertex that was added by $b \in L_d$. A shortest path from $a$ to $b$ together with the edge from $b$ to $c$ has $d + 1$ edges, so $\text{dist}(a, c) \leq d + 1$. The distance also can't be $d$ or less, because then $c$ would have already been visited.
- Every vertex in $L_{d+1}$ is added. Let $c \in L_{d+1}$ and let $b$ be the second to last vertex on a shortest path from $a$ to $c$. Then $b \in L_d$, because if there were a shorter way to $b$, then there would also be a shorter way to $c$. So when $b$ is taken out, $c$ is either added by $b$ or it has already been added by another vertex in $L_d$.

So the statement is also true for $d + 1$. This also means that every vertex in $L_{d+1}$ was added by a vertex in $L_d$. If we follow this back to the start, then the path over which BFS reaches a vertex in $L_d$ has exactly $d$ edges, and there is no path with fewer edges.
:::

This also shows us that BFS doesn't miss any vertices. Every vertex that can be reached from the start has some distance, so it is in one of the levels.

To also get the path itself, we remember for each vertex which vertex added it to the queue. We can then follow these from the target back to the start. So for example in the figure below, vertex $7$ was added by $5$, vertex $5$ was added by $3$ and vertex $3$ was added by $1$. So a shortest path from $1$ to $7$ is $(1, 3, 5, 7)$.

![The same graph with its levels. BFS reached the vertices over the coloured edges, and the orange ones are the shortest path from 1 to 7.|680](../../../assets/breadth-first-search/shortest-paths-by-levels.webp)

The coloured edges form a [[walks-paths-cycles#trees-and-forests|tree]], the so-called **BFS tree**, because every vertex except the start was added by exactly one other vertex. The code that also remembers these vertices can be found in [[shortest-path#unweighted-graphs|shortest paths]].

Let's look at the edges in the figure again. Some of them are between two neighbouring levels, like the edge between $1$ and $2$, and others are inside of a level, like the edge between $2$ and $3$. However, there is no edge that skips a level, so for example none that goes directly from a vertex with distance $1$ to a vertex with distance $3$. Is this just the case for this graph?

Let's see what happens if we add such an edge between $3$ and $7$. Until now the shortest path from $1$ to $7$ was $(1, 3, 5, 7)$, so $7$ had distance $3$. With the new edge we can go directly from $3$ to $7$, so the shortest path becomes $(1, 3, 7)$ and $7$ only has distance $2$. This means that $7$ moves to another level, and the new edge is again between two neighbouring levels:

![On the left the new edge between 3 and 7 would skip a level. On the right are the distances with this edge. The vertex 7 now has distance 2, so no level is skipped.|740](../../../assets/breadth-first-search/skipping-a-level.webp)

So an edge can never skip a level, because it would be a shortcut and the vertex at its other end would then be closer to the start:

:::theorem Levels of an edge
If two vertices of an undirected graph are adjacent and can be reached from the start, then their distances from the start differ by at most $1$.
:::

:::proof
Let $a$ be the start and let $\{b, c\}$ be an edge. If we follow a shortest path from $a$ to $b$ and then the edge from $b$ to $c$, then we get to $c$ with $\text{dist}(a, b) + 1$ edges. A shortest path to $c$ can't have more edges than this, so $\text{dist}(a, c) \leq \text{dist}(a, b) + 1$. We can do the same the other way around, so we also have $\text{dist}(a, b) \leq \text{dist}(a, c) + 1$.
:::

:::example The way out of a maze
We can think of a maze as a [[graphs#grid-graphs|grid graph]] where the walls are missing. Every step is an edge, so the shortest way out is the path with the fewest edges and we can find it with BFS. In the figure below we have written the distance from the start into each square:

![A maze with the distance from the start in each square. The orange squares are the shortest way to the exit.|620](../../../assets/breadth-first-search/maze-distances.webp)

The exit has distance $20$, so we need at least $20$ steps to get out. To find the way we start at the exit and always go to a neighbouring square where the distance is smaller by one, until we are back at the start. There are six other ways out that don't visit a square twice, but they need between $24$ and $36$ steps.
:::

Finding shortest paths with BFS also works if all the edges have the same weight, because then the path with the fewest edges is also the path with the smallest total weight. However, if the weights are different, then a path with more edges can still be the shorter one. In this case we need a priority queue instead of a normal queue, which is the idea of [[shortest-path#dijkstras-algorithm|Dijkstra's algorithm]].

## Applications

Applications of breadth first search include:

- finding the shortest paths in a graph that is unweighted or where all the edges have the same weight,
- finding the [[connected-components|connected components]] of an undirected graph,
- finding cycles in an undirected graph. If a vertex has a neighbour that has already been visited, and it is not the one that added it to the queue, then there is a cycle,
- [[topological-ordering#kahns-algorithm|topological sorting]] with Kahn's algorithm,
- testing whether a graph is [[bipartite-graphs|bipartite]], by giving the levels two alternating colours and checking that no edge connects two vertices with the same colour. Because no edge skips a level, this can only go wrong if there is an edge inside of a level,
- finding the maximum flow in a network. If the Ford-Fulkerson algorithm uses BFS to find its augmenting paths, then it is called the Edmonds-Karp algorithm.
