---
title: Depth First Search
type: concept
created: 2026-09-10
updated: 2026-09-10
tags: [theory, math]
status: draft
sources: ["src:4d5d19bf70"]
---

# Depth First Search

**Depth first search** (DFS) traverses a [[graphs|graph]] by following one route as far as it will go, then backtracking to the most recent vertex that still has an unexplored neighbour and trying again. Where [[breadth-first-search|breadth first search]] fans out level by level, DFS commits to a direction and only reconsiders when it runs out of graph.

That single difference in order is worth more than it sounds. Backtracking imposes a tree structure and a pair of timestamps on the traversal, and most of the classical directed-graph algorithms, cycle detection, topological ordering, strongly connected components and bridge finding, are read off that structure rather than computed separately.

## The algorithm

Recursion expresses DFS most directly, because the call stack already *is* the backtracking mechanism. Mark the current vertex visited, then recurse into each unvisited neighbour in turn; when none remain the call returns, which is the backtrack.

```java
public void dfs(boolean[][] graph, int start) {
    boolean[] visited = new boolean[graph.length];
    dfs(graph, start, visited);
}

private void dfs(boolean[][] graph, int node, boolean[] visited) {
    visited[node] = true;
    System.out.println(node);
    for (int i = 0; i < graph.length; i++) {
        if (graph[node][i] && !visited[i]) {
            dfs(graph, i, visited);
        }
    }
}
```

The cost analysis matches BFS exactly, and for the same reason. The recursive routine runs once per vertex, and with an [[graphs#storing-a-graph|adjacency matrix]] each call scans all $n$ possible neighbours, giving $O(n^2)$. With adjacency lists a call on $v$ costs $1 + \deg(v)$, and summing over all vertices gives $O(n + m)$.

```java
public void dfs(List<List<Integer>> graph, int start) {
    boolean[] visited = new boolean[graph.size()];
    dfs(graph, start, visited);
}

private void dfs(List<List<Integer>> graph, int node, boolean[] visited) {
    visited[node] = true;
    System.out.println(node);
    for (int neighbor : graph.get(node)) {
        if (!visited[neighbor]) {
            dfs(graph, neighbor, visited);
        }
    }
}
```

On a large graph the recursion depth can reach $n$ and overflow the call stack, so an explicit stack is the safer choice. The structure mirrors BFS with the queue replaced by a stack.

```java
public void dfs(List<List<Integer>> graph, int start) {
    boolean[] visited = new boolean[graph.size()];
    Deque<Integer> stack = new ArrayDeque<>();
    stack.push(start);
    while (!stack.isEmpty()) {
        int node = stack.pop();
        if (visited[node]) continue;
        visited[node] = true;
        System.out.println(node);
        for (int neighbor : graph.get(node)) {
            if (!visited[neighbor]) {
                stack.push(neighbor);
            }
        }
    }
}
```

:::warning The iterative version marks visited on pop, not on push
Swapping the queue for a stack in the BFS code, and keeping BFS's habit of marking each neighbour visited as it is *pushed*, gives a correct traversal that reaches every reachable vertex, but its visiting order is not the order recursive DFS produces.

The reason is that marking on push commits to a vertex while it is still buried under later pushes. Recursive DFS decides where to go at the moment it goes there, which corresponds to marking on **pop**. That is why the loop above tests `visited` after popping and skips duplicates: a vertex may legitimately sit on the stack several times, and the first pop is the one that counts.

The cost is unchanged at $O(n + m)$, since a vertex is pushed at most once per incoming edge and each pop after the first exits immediately.
:::

## The DFS tree

The edges DFS actually follows to discover new vertices form a tree, rooted at the start: the **DFS tree**. Its parent-child links are the recursive calls, and its shape records the order the traversal chose.

![A graph beside the tree formed by the edges depth first search used to discover each vertex, rooted at the starting vertex.](../../../assets/depth-first-search/dfs-tree.png)

If the graph is disconnected, or directed with unreachable parts, restarting from each unvisited vertex produces several trees, a **DFS forest**.

## Pre and post orderings

Recording *when* each vertex is entered and left turns the traversal into data. Two counters per vertex suffice: the **pre** number when the vertex is first reached, and the **post** number when its call finishes.

:::warning The counter cannot be a plain int parameter
Passing `int time` into the recursive call and incrementing it there does not work in Java, because arguments are passed by value: the increment updates the callee's copy and is lost on return, leaving pre and post numbers that repeat and overlap. The counter has to be shared state, either a field as below, an `int[1]`, or a value returned and rethreaded through every call.
:::

```java
private int time;

public void dfs(List<List<Integer>> graph, int start) {
    boolean[] visited = new boolean[graph.size()];
    int[] pre = new int[graph.size()];
    int[] post = new int[graph.size()];
    time = 0;
    dfs(graph, start, visited, pre, post);
}

private void dfs(List<List<Integer>> graph, int node, boolean[] visited, int[] pre, int[] post) {
    visited[node] = true;
    pre[node] = time++;
    for (int neighbor : graph.get(node)) {
        if (!visited[neighbor]) {
            dfs(graph, neighbor, visited, pre, post);
        }
    }
    post[node] = time++;
}
```

Three orderings come out of this:

- **Pre-order**, sorted by pre number: the order of discovery, and the most intuitive reading of "the order DFS visited things".
- **Post-order**, sorted by post number: the order of finishing. Reversing it gives a [[topological-ordering|topological ordering]] whenever the graph is a DAG, which is the cheapest correct way to compute one.
- **In-order**, interleaving a vertex between its subtrees. Unlike the other two this is not defined for graphs in general, nor even for arbitrary trees: it needs each vertex to have a distinguished left and right subtree, so it is a **binary tree** notion.

![The three traversal orders of a binary tree drawn as a curve wrapped around the tree, with the output taken as the curve passes each node on its left, underneath, or on its right.](../../../assets/depth-first-search/orderings.png)

## Classifying the edges

Every edge the DFS tree does not use still connects two vertices whose intervals it has already timed, and comparing those intervals classifies it. Write $I_v = [\,\text{pre}[v],\ \text{post}[v]\,]$ for the interval during which $v$'s call was open.

Because calls nest, these intervals nest too. For any two vertices, $I_u$ and $I_v$ are either **disjoint** or one **contains** the other. They can never partially overlap, since that would mean one call returned while the other was still open inside it. That single fact does all the work:

| Edge $(u,v)$ | Interval relation | Meaning |
| --- | --- | --- |
| **Tree** | $I_v \subset I_u$ | the edge DFS used to discover $v$ |
| **Forward** | $I_v \subset I_u$ | $v$ is a descendant of $u$, reached some other way |
| **Back** | $I_u \subset I_v$ | $v$ is an ancestor of $u$ |
| **Cross** | disjoint, $I_v$ before $I_u$ | neither is an ancestor of the other |

A **back edge** is the one with an immediate consequence: it runs from a vertex up to one of its own ancestors, and combining it with the tree path down gives a cycle. So a directed graph has a cycle **if and only if** a DFS finds a back edge, which is the standard cycle test.

A **forward edge** points from $u$ down to an already-discovered descendant, so it is a shortcut past the tree path that already led there. A **cross edge** joins two branches with no ancestry between them, and only exists because DFS finished one branch before starting the other.

![The author's worked notes deriving pre and post numbers on an eight-vertex graph, the nesting of the resulting intervals, the DFS tree, and the interval patterns that identify tree, back, forward and cross edges, including the overlapping patterns that cannot occur.](../../../assets/depth-first-search/edge-types.png)

Undirected graphs are simpler: they have only tree edges and back edges. A would-be forward edge is just a back edge seen from the other end, and a cross edge cannot arise, because the edge would have been followed from whichever endpoint DFS reached first.

## What DFS is used for

- **Cycle detection**, via back edges as above.
- **[[topological-ordering|Topological ordering]]**, as the reverse post-order of a DAG.
- **Strongly connected components**, where Tarjan's and Kosaraju's algorithms both extract the [[connected-components|strong components]] from DFS finishing times in $O(n+m)$.
- **Bridges**, where a bridge is an edge whose removal increases the number of [[connected-components|connected components]], also called a critical or cut edge. Tarjan's bridge-finding algorithm locates them from the DFS tree, exploiting the same back-edge and forward-edge structure as above.

:::note Not yet written up
The mechanics of Tarjan's bridge-finding algorithm, and of the strongly-connected-components algorithms named above, are left open here rather than filled in, matching the notes this page was built from.
:::
