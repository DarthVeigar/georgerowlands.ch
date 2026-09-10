---
title: Eulerian Graphs
type: concept
created: 2026-09-10
updated: 2026-09-10
tags: [theory, math]
status: draft
sources: ["src:d6b1ee1d9a"]
---

# Eulerian Graphs

Graph theory begins with a walking puzzle. Königsberg was built across two banks and two islands of the Pregel, joined by seven bridges, and the question was whether a walk could cross every bridge exactly once. Euler's answer, in 1736, was the first theorem about graphs.

The question generalizes cleanly. A walk that uses every **edge** exactly once is an **Eulerian walk** or **Eulerian trail**. If it also returns to where it started it is an **Eulerian tour** or **Eulerian circuit**.

The naming is worth being careful with, because the loose terms are wrong in a way the [[walks-paths-cycles|vocabulary]] already forbids. An Eulerian walk is a **trail**, not a path: it may revisit vertices, and only edges are forbidden from repeating. Likewise an Eulerian tour is a **circuit**, not a cycle.

![Two graphs each traced by a single walk that uses every edge exactly once, with arrows marking the order of the walk rather than the direction of the edges.](../../../assets/eulerian-graphs/eulerian-examples.png)

## When one exists

Euler's insight was that the answer depends only on **degrees**, not on the shape of the graph at all. The reason is a counting argument: each time a walk passes through a vertex it uses one edge to arrive and one to leave, consuming edges in pairs. Only the start and end of the walk escape this pairing.

For a connected undirected graph:

- an Eulerian **tour** exists exactly when **every vertex has even degree**. There is no unpaired start or end, so every visit must pair up.
- an Eulerian **walk** exists exactly when **zero or two vertices have odd degree**. With two, the walk must begin at one and end at the other, since those are the vertices whose edges cannot pair. With zero, any vertex will do and the walk is a tour.

Exactly one odd-degree vertex is impossible, and not merely disallowed: the [[graphs|handshaking lemma]] already showed that the number of odd-degree vertices is always even.

Connectivity is required on top of the degree condition, or rather connectivity of the part of the graph carrying edges: isolated vertices do no harm, but two separate components each with all-even degrees have no single walk covering both.

:::warning The walk condition is zero **or two** odd vertices
It is easy to slip and state the tour's condition, all degrees even, as though it were the walk's. It is not. A graph with exactly two odd-degree vertices has an Eulerian walk and no Eulerian tour, which is precisely the interesting case, and requiring all degrees even would rule it out.
:::

Directed graphs get the same argument with in- and out-degree in place of degree, on a connected underlying graph:

- an Eulerian **tour** exists exactly when $\deg_{\text{in}}(v) = \deg_{\text{out}}(v)$ for every vertex;
- an Eulerian **walk** exists when that holds for every vertex except two, one with in-degree one larger than its out-degree, which must be the end, and one with out-degree one larger, which must be the start.

```java
public boolean couldBeEulerianUndirected(List<List<Integer>> graph) {
    int odd = 0;
    for (List<Integer> neighbors : graph) {
        if (neighbors.size() % 2 == 1) odd++;
    }
    return odd == 0 || odd == 2;   // 0 admits a tour, 2 admits a walk
}

public boolean couldBeEulerianDirected(List<List<Integer>> graph) {
    int n = graph.size();
    int[] in = new int[n], out = new int[n];
    for (int u = 0; u < n; u++) {
        for (int v : graph.get(u)) {
            out[u]++;
            in[v]++;
        }
    }

    int extraIn = 0, extraOut = 0;
    for (int i = 0; i < n; i++) {
        if (in[i] == out[i]) continue;
        if (in[i] == out[i] + 1) extraIn++;
        else if (out[i] == in[i] + 1) extraOut++;
        else return false;         // off by more than one: no walk can fix it
    }
    return (extraIn == 0 && extraOut == 0) || (extraIn == 1 && extraOut == 1);
}
```

Both routines test only the degree half of the condition, which is why they are named for what they permit rather than what they decide. Connectivity has to be checked separately, with one [[depth-first-search|DFS]] over the vertices that have edges, and both together cost $O(n + m)$.

## Hierholzer's algorithm

Knowing a walk exists is not the same as having one. Searching for it by trying orderings of the edges is hopeless: a graph on $n$ vertices can carry about $n^2/2$ edges, so there are up to $(n^2/2)!$ orderings, which is far worse than the $n!$ of permuting vertices.

**Hierholzer's algorithm** finds one in $O(n + m)$ instead, and the idea is that an Eulerian tour is a collection of cycles spliced together.

The source's image for it is a rabbit and a tortoise. Send the rabbit off from the start vertex, following any unused edge it likes and consuming edges as it goes, until it gets stuck with no unused edge available. In a graph whose degrees are all even, the only place the rabbit can get stuck is back at its starting vertex, since every other vertex it enters still has an unused edge to leave by. So the rabbit's route is a **closed** walk, but it may have skipped edges.

Then send the tortoise out from any vertex on that route that still has unused edges. It traces a second cycle by the same argument, and that cycle is spliced into the first at their shared vertex. Repeating until no unused edges remain gives a single closed walk over every edge.

![The recursion tree of Hierholzer's algorithm on a graph, with a separate pink route marking a different but equally valid Eulerian walk.](../../../assets/eulerian-graphs/hierholzer.png)

Where the pre-check found two odd-degree vertices, start at one of them; the walk necessarily ends at the other. Where all degrees are even, any start works.

```java
public List<Integer> eulerianWalk(List<List<Integer>> graph) {
    int n = graph.size(), odd = 0, start = 0;
    for (int i = 0; i < n; i++) {
        if (graph.get(i).size() % 2 == 1) {
            odd++;
            start = i;             // begin at an odd-degree vertex when one exists
        }
    }
    if (odd != 0 && odd != 2) {
        throw new IllegalArgumentException("no Eulerian walk: " + odd + " odd-degree vertices");
    }

    List<Deque<Integer>> unused = new ArrayList<>();
    for (List<Integer> neighbors : graph) {
        unused.add(new ArrayDeque<>(neighbors));
    }

    Deque<Integer> stack = new ArrayDeque<>();
    List<Integer> walk = new ArrayList<>();
    stack.push(start);

    while (!stack.isEmpty()) {
        int u = stack.peek();
        if (!unused.get(u).isEmpty()) {
            int v = unused.get(u).pollFirst();
            unused.get(v).remove(u);      // the same edge, seen from the other end
            stack.push(v);
        } else {
            walk.add(stack.pop());        // stuck: this vertex is finished
        }
    }

    int edges = 0;
    for (List<Integer> neighbors : graph) edges += neighbors.size();
    if (walk.size() != edges / 2 + 1) {   // each undirected edge counted twice
        throw new IllegalArgumentException("graph is not connected");
    }

    Collections.reverse(walk);
    return walk;
}
```

Vertices are appended to the result only when they are **stuck**, which is what makes the splicing automatic: a vertex with edges left is pushed back onto and explored again before it is finally emitted, so the later cycle lands in the right place. The result is built backwards and reversed at the end.

The final length check is what catches disconnection, since the degree pre-check cannot see it. An Eulerian walk over $m$ edges visits $m+1$ vertices counting repeats, so anything shorter means edges were unreachable from the start.

One caveat on the cost. `unused.get(v).remove(u)` scans a deque and is $O(\deg(v))$, so this listing is $O(n + m \cdot \Delta)$ rather than the $O(n+m)$ claimed for the algorithm. Reaching the stated bound means storing edges with an identifier and a used flag shared between both endpoints, rather than searching for the twin.
