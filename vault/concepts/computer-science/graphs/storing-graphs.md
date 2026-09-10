---
title: Storing Graphs
type: concept
created: 2026-09-10
updated: 2026-09-10
tags: [theory, reference]
status: draft
sources: ["src:b82962e1a8"]
---

# Storing Graphs

Using [[graphs|graphs]] is one thing; putting them in memory is another. Three representations are in common use, and the choice is not cosmetic: it changes the memory an algorithm needs and the running time of its inner loop, often by a factor of $|V|$. The deciding property is almost always **density**, because real graphs are overwhelmingly sparse.

Throughout, $n = |V|$ is the number of vertices and $m = |E|$ the number of edges.

## Adjacency matrix

The simplest representation is an $n \times n$ matrix whose entries record which pairs are adjacent. For an unweighted graph the entries are $0$ and $1$; for a weighted one they are the weights.

![A four-vertex undirected graph beside its four by four adjacency matrix, with a one in every cell whose row and column are joined by an edge, symmetric about the diagonal.](../../../assets/storing-graphs/adjacency-matrix.png)

The convention used here is that `G[x][y]` holds the edge **from** `x` **to** `y`, so the row is the source and the column is the destination.

```java
int[][] G = new int[n][n];
```

For a weighted graph a missing edge has to be represented somehow, and the choice interacts with the algorithm that consumes it:

- `0`, which is what the array already contains after allocation, and is free. It is wrong whenever $0$ is a legal weight.
- `Integer.MAX_VALUE`, standing for infinity, which suits shortest-path algorithms that relax by comparison. Beware that adding two such entries overflows.
- `null`, which requires the boxed `Integer[][]` rather than `int[][]` and is unambiguous, at a substantial cost in memory and indirection.

For an unweighted graph the same `int[][]` can store $1$ and $0$, but a `boolean[][]` is better. A single `boolean` local occupies a full word, yet inside an **array** the JVM stores each element in one byte, so a boolean array uses a quarter of the space of an `int` array.

### Directed and undirected

For an undirected graph both `G[x][y]` and `G[y][x]` are set, so the matrix is symmetric, $G = G^\top$. Only the upper or lower triangle is strictly needed, which would halve the memory, at the cost of index arithmetic on every access.

For a directed graph only `G[x][y]` is set, and $G \neq G^\top$ in general.

```java
public class UndirectedUnweightedGraph {
    final boolean[][] adjMatrix;
    final int n;

    public UndirectedUnweightedGraph(int numNodes) {
        if (numNodes < 1) throw new IllegalArgumentException();
        this.adjMatrix = new boolean[numNodes][numNodes];
        this.n = numNodes;
    }

    public boolean addEdge(int x, int y) {
        if (0 <= x && x < n && 0 <= y && y < n) {
            if (adjMatrix[x][y]) return false; // already set
            adjMatrix[x][y] = adjMatrix[y][x] = true;
            return true;
        }
        throw new IndexOutOfBoundsException();
    }
}
```

The problem with the matrix is its $O(n^2)$ space, and the fact that nearly all of it is wasted. A graph with a million vertices and five million edges needs a trillion cells to store five million pieces of information. Only for a graph close to [[graphs|complete]] does the matrix earn its cost.

![A weighted directed graph on five vertices beside its adjacency matrix, where each cell holds the weight of the arc from its row vertex to its column vertex and zero where no arc exists.](../../../assets/storing-graphs/adjacency-matrix-weighted.png)

## Edge list

The most literal representation stores nothing but the edges, mirroring the mathematical definition:

```java
class Edge {
    int from, to, weight;
}
```

The `weight` field is dropped for an unweighted graph. For an undirected graph, either store each edge twice or treat `from` and `to` symmetrically when processing.

This uses $O(m)$ memory, which is optimal for the edges themselves. Its weakness is that the vertices are only implicit: isolated vertices leave no trace, and even counting the vertices means scanning every edge. Adding an explicit vertex list fixes that and brings the representation to $O(n + m)$, at which point it is exactly $G = (V, E)$ written out.

An edge list is the natural input for algorithms that sweep over edges without needing to look up neighbours, Kruskal's minimum spanning tree being the standard case.

## Adjacency lists

The representation that wins in practice keeps, for each vertex, a list of its neighbours. The outer structure is an array indexed by vertex; the inner one is often a linked list, since its length varies per vertex and is not known in advance.

Space is $O(n + m)$: one slot per vertex plus one entry per edge, or two for an undirected graph if each edge is recorded at both endpoints. For a sparse graph this is the difference between linear and quadratic memory.

The gain is not only space. Iterating over the neighbours of $v$ costs $O(\deg(v))$ rather than $O(n)$, and this is exactly why [[breadth-first-search|BFS]] and [[depth-first-search|DFS]] run in $O(n+m)$ on adjacency lists and $O(n^2)$ on a matrix. The one thing the matrix does better is answering "is there an edge between $x$ and $y$" in $O(1)$, where an adjacency list needs $O(\deg(x))$.

| | Adjacency matrix | Edge list | Adjacency list |
| --- | --- | --- | --- |
| Space | $O(n^2)$ | $O(n + m)$ | $O(n + m)$ |
| Is $\{x,y\}$ an edge? | $O(1)$ | $O(m)$ | $O(\deg(x))$ |
| Iterate neighbours of $x$ | $O(n)$ | $O(m)$ | $O(\deg(x))$ |
| Iterate all edges | $O(n^2)$ | $O(m)$ | $O(n + m)$ |
| Add an edge | $O(1)$ | $O(1)$ | $O(1)$ |

:::warning The implementation below does not compile as written
The author flagged this listing with a note asking whether it is right, and it is not yet. `UnweightedGraph` calls `super(directed)` although it extends nothing, and calls `isDirected()`, which is never defined. Both suggest the class was extracted from a hierarchy with an abstract `Graph` parent that is missing here. The structure it illustrates, a map from keys to vertex objects each holding its own adjacency list, is sound; treat it as a sketch rather than as code to run.
:::

```java
public class UnweightedGraph<K> {
    private static class Vertex<K> {
        K data;
        int indegree, deg = 0;
        boolean visited;
        List<Vertex<K>> adjList = new LinkedList<Vertex<K>>();

        Vertex(K value) {
            data = value;
        }

        boolean addEdgeTo(Vertex<K> to) {
            return (adjList.contains(to)) ? false : adjList.add(to);
        }
    }

    private Map<K, Vertex<K>> vertices;
    private int nOfEdges = 0;

    public UnweightedGraph() {
        this(false);
    }

    public UnweightedGraph(boolean directed) {
        super(directed);
        vertices = new HashMap<K, Vertex<K>>();
    }

    public UnweightedGraph(UnweightedGraph<K> orig) { // copy constructor
        this(orig.isDirected());
        for (K k : orig.vertices.keySet()) {
            addVertex(k);
        }
        for (Vertex<K> v : orig.vertices.values()) {
            for (Vertex<K> w : v.adjList) {
                addEdge(v.data, w.data);
            }
        }
    }

    public boolean addVertex(K vertex) {
        if (vertex != null && !vertices.containsKey(vertex)) {
            vertices.put(vertex, new Vertex<K>(vertex));
            return true;
        } else {
            return false;
        }
    }

    public boolean addEdge(K from, K to) {
        Vertex<K> vf = vertices.get(from);
        Vertex<K> vt = vertices.get(to);
        if (vf != null && vt != null && vf.addEdgeTo(vt)) {
            vt.indegree++;
            if (!isDirected()) {
                vt.addEdgeTo(vf);
                vf.indegree++;
            }
            nOfEdges++;
            return true;
        } else {
            return false;
        }
    }
}
```

One detail in that sketch is a genuine trap rather than a slip. `addEdgeTo` guards against duplicates with `adjList.contains(to)`, which scans the list and so costs $O(\deg(v))$. Building a graph edge by edge therefore costs $O(m \cdot \deg)$ rather than $O(m)$, which is the kind of hidden quadratic that only shows up on large inputs. Using a set per vertex, or permitting duplicates and cleaning up afterwards, avoids it.
