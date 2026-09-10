---
title: All Pairs Shortest Paths
type: concept
created: 2026-09-10
updated: 2026-09-10
tags: [theory, math, optimization]
status: draft
sources: ["src:ec91e3ce3b"]
---

# All Pairs Shortest Paths

[[shortest-path|Single-source shortest paths]] cost the same whether one target is wanted or all of them, so the natural next question is the distance between **every** pair of vertices. The obvious approach is to run a single-source algorithm from each vertex in turn, which multiplies the cost by $n$:

| Weights | Algorithm | One-to-all | All-to-all |
| --- | --- | --- | --- |
| None, or all equal and positive | Breadth first search | $O(m + n)$ | $O(n(m + n))$ |
| Non-negative | Dijkstra with a Fibonacci heap | $O(m + n\log n)$ | $O(n(m + n\log n))$ |
| Real | Bellman-Ford | $O(mn)$ | $O(n^2 m)$ |
| Real | Floyd-Warshall | — | $O(n^3)$ |
| Real | Johnson | — | $O(n(m + n\log n))$ |

Negative cycles remain excluded throughout: where one exists no shortest path exists either, so the question has no answer to compute.

The two dedicated algorithms both beat repeated Bellman-Ford's $O(n^2 m)$ on real weights, and they do it in different ways. Floyd-Warshall ignores the graph structure and works on the matrix; Johnson repairs the weights so that Dijkstra becomes legal.

## Floyd-Warshall

Floyd-Warshall is a dynamic program over which vertices a path is allowed to pass through. Number the vertices $1$ to $n$ and define

$$
D[u, v, k] = \text{the shortest } u \to v \text{ distance using only } 1, \ldots, k \text{ as intermediate vertices}
$$

Adding vertex $k$ to the permitted set leaves two possibilities for the best route from $u$ to $v$:

1. it does not use $k$, so it is unchanged and equals $D[u,v,k-1]$;
2. it uses $k$ exactly once, splitting into a best route from $u$ to $k$ and one from $k$ to $v$, neither of which may use $k$ itself, so it equals $D[u,k,k-1] + D[k,v,k-1]$.

A third case, using $k$ more than once, would mean revisiting $k$, which only pays if some cycle has negative weight. Excluding negative cycles excludes it. So the recurrence takes the better of the two:

$$
D[u,v,k] = \min\big(D[u,v,k-1],\; D[u,k,k-1] + D[k,v,k-1]\big)
$$

with the base case using no intermediate vertices at all: $D[u,v,0] = w(u,v)$ if the edge exists, $0$ if $u = v$, and $\infty$ otherwise. The answer is $D[u,v,n]$, once every vertex is permitted.

The third index is only ever read one layer back, so it can be dropped entirely and the table updated in place. That is the form the algorithm is normally written in, three nested loops with $k$ outermost:

```java
public static final int INF = Integer.MAX_VALUE / 2;   // headroom, so INF + INF cannot overflow

public int[][] floydWarshall(int[][] w) {              // w[u][v] is the edge weight, or INF
    int n = w.length;
    int[][] d = new int[n][n];
    for (int u = 0; u < n; u++) {
        for (int v = 0; v < n; v++) {
            d[u][v] = (u == v) ? 0 : w[u][v];
        }
    }

    for (int k = 0; k < n; k++) {                      // every vertex gets its turn as intermediate
        for (int u = 0; u < n; u++) {
            for (int v = 0; v < n; v++) {
                if (d[u][k] + d[k][v] < d[u][v]) {
                    d[u][v] = d[u][k] + d[k][v];
                }
            }
        }
    }

    for (int u = 0; u < n; u++) {
        if (d[u][u] < 0) return null;                  // a negative cycle through u
    }
    return d;
}
```

:::warning Two traps in the loop bounds and the sentinel
The $k$ loop must give **every** vertex a turn as an intermediate. Running it to $n-1$ and reading the answer off the second-to-last layer, as is easy to do when translating the three-index recurrence into zero-based arrays, leaves one vertex permanently forbidden and silently returns distances that are too large. The three-index version also needs its last dimension sized $n+1$, not $n$, since the layers run $0$ through $n$.

The infinity sentinel needs headroom for the same reason it does in [[shortest-path|Bellman-Ford]]. With `Integer.MAX_VALUE`, the sum `d[u][k] + d[k][v]` of two absent edges overflows to a large negative number and beats every real route. Using `Integer.MAX_VALUE / 2` leaves room for the addition and costs nothing.
:::

A negative diagonal entry is exactly a negative cycle. The distance from a vertex to itself should be $0$, and it can only come out lower if some closed route through that vertex has negative total weight.

## Johnson's algorithm

Johnson's algorithm attacks the same problem from the other side. Dijkstra is the fastest single-source algorithm available, and it is only barred by negative weights, so the plan is to **reweight** the graph until every weight is non-negative, without disturbing which paths are shortest.

The obvious reweighting fails. Adding the largest negative weight's magnitude to every edge does make all weights non-negative, but it also penalizes paths in proportion to how many edges they use, so a path with many cheap edges can lose to one with few expensive edges that was previously worse.

![Two routes from u to v where adding a constant to every edge weight makes the previously longer route the shorter one, because the two routes use different numbers of edges.](../../../assets/all-pairs-shortest-paths/naive-shift-fails.png)

What is needed instead is a change that shifts every $u \to v$ path by the same amount, whatever its length. Assign each vertex a number $h(v)$, called its **potential** or height, and reweight each edge by the difference across it:

$$
\hat{w}(u, v) = w(u, v) + h(u) - h(v)
$$

Summing along a path $u = u_0, u_1, \ldots, u_k = v$, the interior heights each appear once positive and once negative and cancel, leaving only the endpoints:

$$
\begin{align*}
\hat{w}(u \to v) &= \sum_{i=0}^{k-1} \hat{w}(u_i, u_{i+1}) \\
&= \sum_{i=0}^{k-1} \big(w(u_i, u_{i+1}) + h(u_i) - h(u_{i+1})\big) \\
&= \sum_{i=0}^{k-1} w(u_i, u_{i+1}) + h(u_0) - h(u_k) \\
&= w(u \to v) + h(u) - h(v)
\end{align*}
$$

Every route from $u$ to $v$ changes by the same $h(u) - h(v)$, so their ranking is untouched and the shortest stays shortest, whatever heights are chosen.

![A path with the heights of its vertices marked, showing each interior height added once and subtracted once so that only the endpoint heights survive.](../../../assets/all-pairs-shortest-paths/potential-reweighting.png)

That freedom leaves one requirement: the new weights must be non-negative,

$$
\hat{w}(u, v) = w(u, v) + h(u) - h(v) \geq 0
$$

Johnson's choice makes this automatic. Add a new vertex $z$ with a zero-weight edge to every original vertex, and set each height to the shortest distance from $z$:

$$
h(v) = d(z, v)
$$

![A graph with an extra vertex z joined to every other by a zero-weight edge, and the shortest distance from z to each vertex marked as its height.](../../../assets/all-pairs-shortest-paths/heights-from-z.png)

Every height is $0$ or negative, since the direct zero-weight edge from $z$ is always available and only a negative-weight route can beat it. The required inequality then follows from

$$
h(v) \leq h(u) + w(u, v)
$$

which rearranges directly into $\hat{w}(u,v) \geq 0$.

![The same graph after reweighting, every edge now carrying a non-negative weight while the shortest routes are unchanged.](../../../assets/all-pairs-shortest-paths/reweighted-graph.png)

:::note An open question from the source
The source marks the inequality $h(v) \leq h(u) + w(u,v)$ with "why does the first inequality hold?" and leaves it there. It is left open here too rather than answered. The tools for it are on [[shortest-path]], in the section on what makes the problem tractable.
:::

The algorithm assembles from parts already built:

1. add $z$ and its $n$ zero-weight edges, in $O(n)$;
2. run [[shortest-path|Bellman-Ford]] from $z$ to get the heights, in $O(nm)$, which also reports a negative cycle if one exists and lets the whole computation stop;
3. reweight every edge, in $O(m)$;
4. run Dijkstra from each of the $n$ vertices on the reweighted graph, in $O(n(m + n\log n))$;
5. undo the shift on each answer, recovering $d(u,v) = \hat{d}(u,v) - h(u) + h(v)$.

The last step is easy to forget and is what turns the reweighted distances back into real ones. The total is dominated by step 4, and Johnson beats Floyd-Warshall on sparse graphs, where $m$ is closer to $n$ than to $n^2$, while Floyd-Warshall wins on dense ones and is far simpler to write.

## Reachability by matrix powers

A different question, and a much cruder tool. Entry $(u,v)$ of the adjacency matrix $A$ says whether a walk of length exactly $1$ runs from $u$ to $v$, and multiplying matrices composes walks, so $(A^k)[u][v]$ counts the walks of length exactly $k$.

For **reachability** rather than exact length, a walk of any length up to $n-1$ will do, which is arranged by adding a self-loop at every vertex, letting a walk wait in place. Then $A^{n-1}$ has a non-zero entry wherever one vertex reaches another. Computing it by repeated squaring needs $\log n$ multiplications rather than $n-1$, giving $O(n^3 \log n)$ with schoolbook multiplication.

### Counting triangles

A triangle is a cycle of length $3$, so triangles show up on the diagonal of $A^3$: an entry $(A^3)[u][u]$ counts the closed walks of length three starting at $u$, and in a simple graph the only such walks are trips round a triangle.

Each triangle is counted many times over. It is counted once for each of its three vertices as a starting point, and once for each of the two directions round it, so six times in total:

$$
\text{number of triangles} = \frac{1}{6}\sum_{i=1}^{n} (A^3)[i][i] = \frac{\mathrm{tr}(A^3)}{6}
$$

Checking on $K_3$, whose one triangle is its whole self: $A^3$ has $2$ on each diagonal entry, so the trace is $6$ and the formula gives $1$.

:::warning The divisor is six, not three
Dividing by three counts only the choice of starting vertex and forgets that each triangle can be walked clockwise or anticlockwise. On $K_3$ that would report two triangles where there is one.
:::

:::note Not yet written up
The source opens a section on counting squares and leaves it at the observation that it is harder than triangles because a four-cycle can be traversed in more ways. It is left open here.
:::
