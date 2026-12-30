---
title: Depth First Search
type: concept
created: 2026-09-10
updated: 2026-12-30
tags: [theory, math]
status: draft
sources: ["src:4d5d19bf70"]
---

# Depth First Search

The **depth first search** (DFS) algorithm is, along with [[breadth-first-search|breadth first search]] (BFS), one of the most widely used algorithms on graphs. Both of these algorithms are used to traverse a [[graphs|graph]], so starting at a given vertex, they visit all the vertices that can be reached from it. The difference between the two algorithms is the order in which they visit the vertices.

Whilst BFS visits all the vertices at the present level before moving on to the next level, so it goes as wide as possible before going one level deeper, hence the name breadth first search, DFS explores the graph by following a path as deep as it can go and then **backtracking** to a vertex with unexplored neighbours, hence the name depth first search.

![Comparison of graph traversal using DFS and BFS. The numbers show the order in which the vertices are visited, and the orange vertex is the one that is visited in the current step.|700](../../../assets/depth-first-search/traversal-comparison.webp)

## The algorithm

DFS is easiest to implement using recursion. The idea is to start at a vertex, mark it as visited and then recursively call the DFS function on all of its neighbours that have not been visited yet. Once we reach a vertex that has no unvisited neighbours, the function returns. So we backtrack to the previous vertex and continue the process there.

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

The DFS function is called at most once on each vertex, so $n$ times, and the for loop to check the neighbours runs $n$ times as well due to the [[graphs#storing-a-graph|adjacency matrix]] representation of the graph. Hence, the time complexity of DFS is $O(n^2)$.

However, if we use adjacency lists to represent the graph, then the work for a vertex $v$ only becomes $1 + \deg(v)$ instead of $n$, where the one operation is to mark the vertex as visited. If we sum this up over every vertex we can use the [[graphs#the-handshaking-lemma|handshaking lemma]], so we get $n + \sum_{v \in V} \deg(v) = n + 2m$. So just like for BFS the time complexity becomes $O(n + m)$.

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

:::example Walking through a maze
If we walk through a maze ourselves, then we can't go in all directions at the same time. Instead we follow one way, and if it doesn't lead any further we go back to the last junction where there is a way that we haven't tried yet. This is exactly what DFS does.

A well-known way to do this is the **right-hand rule**. The idea is that we put our right hand on the wall when we enter the maze and then never take it off while we walk. So at each junction we turn right if we can, otherwise we go straight on, and otherwise we turn left. If we get to a dead end, then the wall leads us around it and back again. In the maze below we enter from the left and follow this rule:

![The same maze as for BFS, with the order in which DFS visits the squares with the right-hand rule until it gets to the exit. The orange squares are the way that it finds. The purple ones are a dead end, so there it had to go back.|620](../../../assets/depth-first-search/maze-depth-first.webp)

At square $17$ there is a wall on our right, so we go straight on. This leads us to the dead end at $23$, so we have to go all the way back to $17$ and continue from there with $24$. The only difference to DFS is that with the right-hand rule we don't remember where we have already been. Here this is not a problem, but if we start with our hand on a wall that is not connected to the outer walls, then we just walk around it in circles.

DFS does find the exit, but it takes a way with $28$ steps. With a [[breadth-first-search#shortest-paths-in-unweighted-graphs|breadth first search]] we have found a way with only $20$ steps in the same maze. So DFS tells us whether we can reach a vertex, but the path that it finds is not always the shortest one.
:::

### Using a stack

To avoid the potential stack overflow when using recursion on large graphs, we can use an explicit stack to implement DFS iteratively. So rather than using the call stack to keep track of the vertices, we use our own stack. The idea is to push the starting vertex onto the stack. We then enter a loop where we pop a vertex from the stack. If the vertex has already been visited we skip it. Otherwise we mark it as visited and push all its unvisited neighbours onto the stack.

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

The time complexity of the iterative implementation is the same as for the recursive implementation, $O(n + m)$, because a vertex is pushed at most once for each of its edges. Notice that the neighbours of a vertex are visited from last to first, because the neighbour that is pushed last is popped first. If we want exactly the same order as in the recursive implementation, then we have to push the neighbours in reverse.

:::warning Mark a vertex when it is popped, not when it is pushed
In BFS we mark a vertex as visited when we add it to the queue. There the order is the same if we only mark it when we take it out, as we can see for the same graph in the figure for [[breadth-first-search#the-algorithm|breadth first search]]. If we do the same here and already mark a vertex when we push it onto the stack, then we still visit all the vertices that can be reached. However, the order is no longer the order of a depth first search.

We can see this in the figure below. We start at $1$, push its neighbours $2$, $3$ and $4$, and then pop $4$. A depth first search would now go deeper to $2$, because it is a neighbour of $4$. If $2$ was already marked when we pushed it for the first time, then we don't push it again and continue with $3$ instead. If we only mark the vertices when they are popped, then $2$ is pushed a second time and is now at the top of the stack.

This is why a vertex can be in the stack multiple times, and why we have to check whether it has already been visited after popping it.

![The stack before each step, where the orange vertex is popped next. If the vertices are marked when they are pushed, then 3 is visited before 2, even though 2 is a neighbour of 4.|740](../../../assets/depth-first-search/push-or-pop.webp)
:::

## The DFS tree

Because of the recursive nature of the DFS algorithm we can visualize the algorithm as a tree, the so-called **DFS tree**. The tree is rooted at the starting vertex, and the children of a vertex are the vertices that are visited from the recursive call on that vertex. So the edges in the tree are the edges of the original graph that are traversed by the DFS algorithm.

![A graph and its DFS tree when we start at 1. The purple edges are the ones that DFS uses. The dashed orange edges are not part of the tree, because they lead to a vertex that has already been visited.|640](../../../assets/depth-first-search/dfs-tree.webp)

If the graph is disconnected, or if it is directed and some vertices can not be reached from the start, then we have to start again from a vertex that hasn't been visited yet. We then get multiple trees, a **DFS forest**.

## Pre and post orderings

If we keep track of the time when a vertex is first visited and the time when we leave it again when backtracking, we can create different orderings of the vertices in the graph. For this we use a counter that goes up by one each time we visit or leave a vertex. The value of the counter when we first visit a vertex is called its **pre** number, and the value when we leave it is called its **post** number.

```java
private int time;

public void dfs(List<List<Integer>> graph, int start) {
    boolean[] visited = new boolean[graph.size()];
    int[] pre = new int[graph.size()];
    int[] post = new int[graph.size()];
    time = 1;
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

:::warning The counter can not be a parameter
We might want to pass the counter to the function as a parameter `int time` and increase it there. However, this does not work in Java because arguments are passed by value. So the recursive call only increases its own copy of the counter, and when it returns we continue with the old value and give out the same numbers again. Therefore the counter has to be shared between all the calls, for example by using a field like above.
:::

So in the example below we start at $A$, which gets the pre number $1$. It is also the last vertex that we leave, so it gets the post number $16$. When we get to $G$ there are no edges to follow, so we leave it again right away. This is why its two numbers $5$ and $6$ are directly after each other.

![DFS starting at A, where the neighbours are visited in alphabetical order. The purple edges are the ones that DFS uses, and the orange numbers are the pre and post number of each vertex. On the right, the same numbers are drawn as an interval for each vertex.|760](../../../assets/depth-first-search/pre-and-post-numbers.webp)

This results in three different orderings of the vertices:

- **Pre-order**: The order in which the vertices are first visited, so sorted by the pre number. This is the order in which the vertices are "discovered" and for me the most intuitive ordering.
- **Post-order**: The order in which we leave the vertices, so sorted by the post number. It turns out that if the graph is a directed acyclic graph (DAG), then the reverse of the post-order is a [[topological-ordering|topological ordering]] of the graph.
- **In-order**: The order where a vertex comes after everything in its left subtree and before everything in its right subtree. This only works if the graph is a **binary tree**, as otherwise there is no left and right subtree.

For a binary tree we can find all three orderings by drawing a route around the tree. The route passes each vertex on the left, from below and on the right. Depending on when we write the vertex down we get a different ordering.

![The three orderings of the same binary tree. The orange route goes around the tree, and a vertex is written down when the route gets to its purple dot.|740](../../../assets/depth-first-search/orderings.webp)

## Classifying the edges

When traversing a graph using DFS, we build up the DFS tree. The edges we take to traverse the graph are the ones that are in the DFS tree and are therefore called **tree edges**. But what about all the other edges? In a directed graph we can classify them into three categories by adding them to the DFS tree:

- An edge $(a, b)$ is a **back edge** if $b$ is an ancestor of $a$ in the DFS tree. So it goes back up the tree.
- An edge $(a, b)$ is a **forward edge** if $b$ is a descendant of $a$ in the DFS tree but $(a, b)$ is not a tree edge. This means that there is a more direct way from $a$ to $b$ than the path down the tree.
- An edge $(a, b)$ is a **cross edge** if $a$ and $b$ are not in each other's subtree. This means that the edge connects two different branches of the DFS tree.

![The DFS tree of the example from above, together with the edges that are not part of the tree. On the right is how the intervals of a and b look for each type of edge (a, b), and the two cases that are not possible.|760](../../../assets/depth-first-search/edge-types.webp)

We can also classify the edges without drawing the tree, by analysing the intervals that are spanned by the pre and post numbers. We write $I_v = [\,\text{pre}[v],\ \text{post}[v]\,]$ for the interval of a vertex $v$, so the time between visiting and leaving it.

:::theorem Intervals of two vertices
For any two vertices $a$ and $b$, the intervals $I_a$ and $I_b$ are either disjoint or one of them contains the other.
:::

:::proof
This is because of the recursion. If $b$ is visited while the call on $a$ is still running, then the call on $b$ also has to return before the call on $a$ can return. So $I_b$ is inside of $I_a$. If the call on $a$ has already returned when $b$ is visited, then the two intervals are disjoint. So it is not possible that the intervals only partially overlap.

More formally, let $a$ be the vertex that is visited first, so $\text{pre}[a] < \text{pre}[b]$. The counter goes up every time, so all the numbers are different and there are only two cases:

- If $\text{pre}[b] < \text{post}[a]$, then the call on $b$ starts while the call on $a$ is still running. So it was started by the call on $a$ or by one of the calls inside of it, and it has to return first. This gives us $\text{pre}[a] < \text{pre}[b] < \text{post}[b] < \text{post}[a]$, so $I_b \subset I_a$.
- If $\text{post}[a] < \text{pre}[b]$, then $\text{pre}[a] < \text{post}[a] < \text{pre}[b] < \text{post}[b]$, so the intervals are disjoint.
:::

In the first case the call on $b$ is somewhere inside of the call on $a$, so $b$ is below $a$ in the DFS tree. This means that $b$ is a descendant of $a$ exactly if $I_b \subset I_a$. For an edge $(a, b)$ this gives us the following cases:

| Edge $(a,b)$ | Intervals | Meaning |
| --- | --- | --- |
| **Tree** | $I_b \subset I_a$ | DFS used the edge to visit $b$ |
| **Forward** | $I_b \subset I_a$ | $b$ is a descendant of $a$ but was visited over another edge |
| **Back** | $I_a \subset I_b$ | $b$ is an ancestor of $a$ |
| **Cross** | disjoint, $I_b$ before $I_a$ | $a$ and $b$ are in different branches |

The intervals of a tree edge and a forward edge look the same, so to tell them apart we also need to know which edges DFS used. It is also not possible that the intervals are disjoint and $I_a$ comes before $I_b$. This is because if there is an edge from $a$ to $b$, then DFS would have visited $b$ before leaving $a$.

### Which vertices become descendants

With the intervals we can only say afterwards which vertices are the descendants of $a$. But can we already say this at the moment when DFS visits $a$? DFS doesn't leave $a$ before it has followed all the ways that lead on from there. The only thing that can stop it is a vertex that has already been visited. So the descendants of $a$ are all the vertices that we can still reach without going through such a vertex:

:::theorem White-path theorem
A vertex $b$ becomes a descendant of $a$ if and only if at the moment when DFS visits $a$ there is a path from $a$ to $b$ on which all the vertices after $a$ have not been visited yet.
:::

The name comes from drawing the vertices that haven't been visited yet in white.

:::proof
If $b$ is a descendant of $a$, then we can follow the DFS tree from $a$ down to $b$. All the vertices on this path are descendants of $a$ as well, so they are visited after $a$.

For the other direction, let $(v_1, v_2, \ldots, v_k)$ be such a path with $v_1 = a$ and $v_k = b$. We go along the path and show for one vertex after the other that it becomes a descendant of $a$. So let's assume that we already know this for $v_i$, or that $v_i$ is $a$ itself:

- Before DFS leaves $v_i$ it looks at the edge to $v_{i+1}$ and visits $v_{i+1}$, if this hasn't already happened. So $\text{pre}[v_{i+1}] < \text{post}[v_i] \leq \text{post}[a]$.
- When DFS visited $a$, the vertex $v_{i+1}$ had not been visited yet. So $\text{pre}[a] < \text{pre}[v_{i+1}]$.

This means that the interval of $v_{i+1}$ starts inside of $I_a$. Because intervals can't partially overlap, it is completely inside of $I_a$, so $v_{i+1}$ is also a descendant of $a$. At the end of the path we get this for $v_k = b$.
:::

In the beginning no vertex has been visited yet. So the theorem also tells us that DFS visits every vertex that can be reached from the start.

### Finding cycles

The back edges are especially useful, because they tell us whether the graph has a cycle. Unlike many other algorithms this one is not named after anybody, it is usually just called **cycle detection** with DFS:

:::theorem Back edges and cycles
A directed graph has a cycle if and only if there is a back edge when we visit all of its vertices with DFS.
:::

:::proof
If there is a back edge $(a, b)$, then $b$ is an ancestor of $a$. So there is a path down the tree from $b$ to $a$, and with the back edge we get back up from $a$ to $b$. Together this is a cycle.

For the other direction, let $b$ be the first vertex of the cycle that is visited by DFS and let $(a, b)$ be the edge of the cycle that leads back to $b$. When we visit $b$, none of the other vertices on the cycle have been visited. So by following the cycle from $b$ we can still reach all of them, and DFS will visit $a$ before it leaves $b$. This means that $a$ is a descendant of $b$, so $(a, b)$ is a back edge.

More formally, for the first direction let $(v_1, v_2, \ldots, v_k)$ be the path down the tree with $v_1 = b$ and $v_k = a$. All of its vertices are different, and the back edge goes from $v_k$ to $v_1$. So $(v_1, v_2, \ldots, v_k, v_1)$ is a cycle.

For the other direction let $(v_1, v_2, \ldots, v_k)$ be a cycle with $v_1 = v_k$, where we start counting at the vertex that DFS visits first. At the moment when DFS visits $v_1$, none of the vertices $v_2, \ldots, v_{k-1}$ have been visited. So $(v_1, \ldots, v_{k-1})$ is a path like in the white-path theorem, and $v_{k-1}$ becomes a descendant of $v_1$. The last edge of the cycle goes from $v_{k-1}$ to $v_k = v_1$, so it leads to an ancestor and is a back edge.
:::

So for example in the figure above, the back edge $(D, A)$ gives us the cycle $(A, C, D, A)$ and the back edge $(F, B)$ gives us the cycle $(B, E, F, B)$.

To notice a back edge of a directed graph while DFS is still running, we can use three colours instead of only marking a vertex as visited. A vertex is white if it hasn't been visited yet, grey while the call on it is still running, and black once we have left it. The grey vertices are exactly the current vertex and its ancestors, so if an edge leads to a grey vertex then it is a back edge.

Tarjan's algorithm, which we will come back to [[#finding-the-strongly-connected-components|below]], can also do this with a small change. It finds the strongly connected components, and because all the vertices on a cycle can reach each other, there is a cycle exactly if one of these components has more than one vertex. For an undirected graph it finds the [[connectivity#bridges-and-articulation-points|bridges]], and these are exactly the edges that are not on a cycle.

In an undirected graph there are only tree edges and back edges. A forward edge is just a back edge looked at from the other end. There are also no cross edges, because DFS would have followed the edge from whichever of the two vertices it visited first. More formally:

:::theorem Edges of an undirected graph
If we visit an undirected graph with DFS, then for every edge $\{a, b\}$ one of the two vertices is a descendant of the other.
:::

:::proof
Let $a$ be the vertex that is visited first. At this moment $b$ has not been visited yet, so $(a, b)$ is a path like in the white-path theorem. This means that $b$ becomes a descendant of $a$. Either DFS uses the edge to visit $b$, then it is a tree edge, or it is a back edge from $b$ to its ancestor $a$.
:::

So an undirected graph has a cycle exactly if there is an edge that DFS doesn't use for the tree.

## Finding the strongly connected components

To find the [[connected-components#finding-the-connected-components|connected components]] of an undirected graph, we can start DFS at any vertex and it visits exactly its connected component. But does this also work for the [[connected-components#strongly-connected-components|strongly connected components]] of a directed graph? If we start at $E$ in the graph below, then we also get to $A$. However, there is no way of getting back from $A$, so it is not in the same component. The problem is that there are edges that lead from one component to another.

So we would have to start in a component that no edge leads out of. Once we have found all the vertices in this component, we can ignore them and look for the next such component. This means that we have to look at the components in the correct order, and it turns out that the post numbers give us exactly this order. This is the idea of **Kosaraju's algorithm**:

1. We visit all the vertices with DFS and remember the order in which we leave them.
2. We reverse all the edges.
3. We go through the vertices in the reverse post-order, so we start with the vertex that we left last. If the vertex doesn't belong to a component yet, then we visit everything that we can reach from it in the reversed graph and that doesn't belong to a component yet. These vertices are a strongly connected component.

Reversing the edges doesn't change the strongly connected components. A path from $a$ to $b$ just becomes a path from $b$ to $a$, and we need both of them anyway.

![Kosaraju's algorithm. On the left are the post numbers from the first step. On the right are the reversed edges, and the components are numbered in the order in which they are found.|760](../../../assets/depth-first-search/kosaraju.webp)

So in the figure we left $F$ last. In the reversed graph no edge leads out of $F$, so it is a component on its own. The next vertex is $H$, from which we can reach $G$ and also $F$. But $F$ already belongs to a component, so the second component is $\{G, H\}$. Then we continue with $B$, which gives us $\{B, C, D, E\}$, and in the end only $A$ is left.

But why do the post numbers give us the correct order? The reason is that they tell us in which direction the edges between the components go:

:::theorem Post numbers of two components
Let $C$ and $D$ be two different strongly connected components with an edge from a vertex in $C$ to a vertex in $D$. Then the largest post number in $C$ is larger than all the post numbers in $D$.
:::

:::proof
If DFS gets to $C$ first, then it follows the edge to $D$ and visits everything there before it can leave $C$. If it gets to $D$ first, then there is no way of getting to $C$, so it only visits $C$ after it has left $D$. In both cases the last vertex that we leave is in $C$.

More formally, let $a$ be the vertex in $C \cup D$ that is visited first. At this moment no other vertex in $C \cup D$ has been visited.

- If $a \in C$, then there is a path from $a$ to every other vertex in $C \cup D$ that stays inside of $C \cup D$. With the white-path theorem all of them become descendants of $a$, so their intervals are inside of $I_a$. This means that $\text{post}[a]$ is the largest post number in $C \cup D$.
- If $a \in D$, then all the other vertices in $D$ become descendants of $a$, so $\text{post}[a]$ is the largest post number in $D$. A vertex $c \in C$ can't be reached from $a$, as otherwise $C$ and $D$ would be a single component. So $c$ is not a descendant of $a$, but it is visited after $a$. Its interval is therefore disjoint from $I_a$ and comes after it, so $\text{post}[c] > \text{post}[a]$.
:::

In the reversed graph the edge between the two components goes from $D$ to $C$. So if an edge leads out of a component in the reversed graph, then it goes to a component that contains a larger post number. In the third step we start with the largest post numbers, so we have already found this other component and ignore it. This is why each search only finds the vertices of a single component.

```java
public int[] stronglyConnectedComponents(List<List<Integer>> graph) {
    int n = graph.size();

    // 1. visit all the vertices and remember the order in which we leave them
    boolean[] visited = new boolean[n];
    Deque<Integer> order = new ArrayDeque<>();
    for (int i = 0; i < n; i++) {
        if (!visited[i]) {
            visit(graph, i, visited, order);
        }
    }

    // 2. reverse all the edges
    List<List<Integer>> reversed = new ArrayList<>();
    for (int i = 0; i < n; i++) {
        reversed.add(new ArrayList<>());
    }
    for (int i = 0; i < n; i++) {
        for (int neighbor : graph.get(i)) {
            reversed.get(neighbor).add(i);
        }
    }

    // 3. start with the vertex that we left last
    int[] component = new int[n];
    int count = 0;
    while (!order.isEmpty()) {
        int node = order.pop();
        if (component[node] == 0) {
            count++;
            assign(reversed, node, component, count);
        }
    }
    return component;
}

private void visit(List<List<Integer>> graph, int node, boolean[] visited,
                   Deque<Integer> order) {
    visited[node] = true;
    for (int neighbor : graph.get(node)) {
        if (!visited[neighbor]) {
            visit(graph, neighbor, visited, order);
        }
    }
    order.push(node);
}

private void assign(List<List<Integer>> reversed, int node, int[] component, int count) {
    component[node] = count;
    for (int neighbor : reversed.get(node)) {
        if (component[neighbor] == 0) {
            assign(reversed, neighbor, component, count);
        }
    }
}
```

We don't need the actual post numbers here. It is enough to push each vertex onto a stack when we leave it, because then the vertex that we left last is at the top. All three steps look at every vertex and every edge once, so the time complexity is $O(n + m)$.

**Tarjan's algorithm** has the same time complexity but only needs a single DFS. For each vertex it also keeps track of how far back up the tree we can get, which is the same idea that we use to find [[connectivity#bridges-and-articulation-points|bridges]].

## Applications

Applications of depth first search include:

- finding cycles with the back edges from above,
- [[topological-ordering#reverse-post-order-of-a-depth-first-search|topological sorting]] with the reverse of the post-order,
- finding the [[connected-components|connected components]] of an undirected graph,
- finding [[connectivity#bridges-and-articulation-points|bridges]]. A bridge is an edge that if removed would increase the number of connected components in the graph, hence it is also often called a critical or cut edge. Tarjan's algorithm finds them by checking whether there is a back edge that goes past the edge. The same idea also works for [[connectivity#bridges-and-articulation-points|articulation points]],
- finding the [[connected-components#strongly-connected-components|strongly connected components]] of a directed graph with Kosaraju's or Tarjan's algorithm in $O(n + m)$.
