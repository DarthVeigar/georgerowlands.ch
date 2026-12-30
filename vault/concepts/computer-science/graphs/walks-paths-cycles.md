---
title: Walks, Paths and Cycles
type: concept
created: 2026-09-10
updated: 2026-12-30
tags: [theory, math]
status: draft
sources: ["src:55a8adf2a5"]
---

# Walks, Paths and Cycles

[[graphs|Graphs]] have many different use cases but a common one is to represent a network for transportation. So if we imagine the vertices as houses and the edges as the streets between them, then the graph tells us how we can get from one house to another. This leads us to some important definitions in graph theory that are heavily used in algorithms.

## Walks

Let's go for a walk around town, quite literally, starting at our house, i.e. our vertex. We define a **walk** as a sequence of vertices where there is an edge between each pair of consecutive vertices. So if we think of the streets between the houses, then a walk would be a sequence of houses that we can visit by following the streets. More formally:

:::definition Walk
A sequence of vertices $(v_1, v_2, \ldots, v_k)$ with $v_i \in V$ for all $i$ is a walk if there is an edge $\{v_i, v_{i+1}\} \in E$ for all $1 \leq i < k$.
:::

:::example A walk around town
Let's say our town has five houses and we live in house $A$. We go from $A$ over $C$ to $D$, notice that we forgot something in house $C$, go back there and from there on to $E$. This is the walk $(A, C, D, C, E)$, because there is a street for each of the four steps: $\{A, C\}$, $\{C, D\}$, $\{D, C\}$ and $\{C, E\}$.

![On the left a walk around town, with the steps in the order in which we take them. On the right a sequence of houses that is not a walk.|620](../../../assets/walks-paths-cycles/first-walk.webp)

However, $(A, D, E)$ is not a walk. There is a street between $D$ and $E$, but there is none between $A$ and $D$, so we can't take the first step.
:::

This also leads us to being able to say that a vertex is **reachable** from another vertex if there is a walk between them, which is what [[connected-components|connected components]] are about.

The **length** of a walk is the number of edges in the walk. So if the walk is $(v_1, v_2, \ldots, v_k)$ then the length of the walk is $k-1$. The walk in the example has five vertices but only a length of $4$, because we count the steps and not the houses. This also means that a single vertex is already a walk. Its length is $0$, because we don't go anywhere.

If we started our walk at our own house in the morning and then returned to our house in the evening, then the first and last vertex would be the same. This is called a **closed walk**. More formally:

:::definition Closed walk
A walk $(v_1, v_2, \ldots, v_k)$ is a closed walk if $3 \leq k$ and $v_1 = v_k$.
:::

We say that a closed walk needs to have at least 3 vertices, as otherwise we would just stay at our house, which isn't exactly a good walk for our health.

Notice also that on a walk or a closed walk we can visit the same vertex multiple times. So we can go from our house to the park and back to our house, and then to the shop and back to our house.

:::warning What is even about a closed walk
On a closed walk we leave every vertex as often as we enter it. So if we count how many times the walk uses an edge at a vertex, then this number is always even. This makes sense, as each time we visit the vertex we need to enter it and exit it again. It is also true for the vertex where we start, because we exit it in the beginning and enter it again at the end.

However, this does not mean that the vertices of a closed walk have an even degree. If we take a triangle and add one more edge to one of its vertices, then this vertex has degree $3$, but we can still do a closed walk around the triangle. The degrees only have to be even if the closed walk uses every edge of the graph exactly once, which is what [[eulerian-graphs|Eulerian graphs]] are about.
:::

## Paths and cycles

So on a walk we can visit the same vertex as often as we want. This changes when we look at a path. A **path** is a walk where we do not visit the same vertex twice. More formally:

:::definition Path
A walk $(v_1, v_2, \ldots, v_k)$ is a path if $v_i \neq v_j$ for all $i \neq j$.
:::

This also means that we never use the same edge twice, as if we did we would have to visit the same vertex twice.

If we want to get from one house to another, then we usually don't want to come past the same house twice. But what if we only know that there is some walk between the two houses? Is there then also always a path?

:::theorem From a walk to a path
If there is a walk from $a$ to $b$, then there is also a path from $a$ to $b$.
:::

:::proof
If the walk doesn't visit any vertex twice, then it already is a path. Otherwise there is a vertex $c$ that we visit at least twice. Everything that we do between the first and the last time we are at $c$ is a detour, because in the end we are just back at $c$. So we can leave out the detour and still have a walk from $a$ to $b$, but now we only visit $c$ once.

![On the walk from a to b we make a detour from c to d, and at d we make another detour. If we leave out everything between the first and the last time we are at c, then both detours are gone. A wavy line is a part of the walk where the vertices in between are not shown.|740](../../../assets/walks-paths-cycles/detours.webp)

More formally, let $(v_1, v_2, \ldots, v_k)$ be the walk with $v_1 = a$ and $v_k = b$. Let $i$ be the first and $j$ the last position where we are at $c$, so $v_i = v_j = c$ and $i < j$. If we leave out everything after $v_i$ up to and including $v_j$, then we get the sequence:

$$
(v_1, \ldots, v_i, v_{j+1}, \ldots, v_k)
$$

This is still a walk, because the only new step is the one from $v_i$ to $v_{j+1}$. Since $v_i = v_j$, this step uses the edge $\{v_i, v_{j+1}\} = \{v_j, v_{j+1}\} \in E$, which was already part of the original walk. The walk also still goes from $a$ to $b$. If the detour is right at the start, so $i = 1$, then we still start at $v_1 = a$. If it is right at the end, so $j = k$, then there is no $v_{j+1}$ and we end at $v_i = v_k = b$.

The new walk is shorter than the original one by $j - i$ edges. If there is still a vertex that we visit twice, then we do the same again. The length gets smaller every time but it can't be less than $0$, so at some point there are no detours left. Then all the vertices are different and we have a path.

So for example the walk $(A, C, D, E, C, B)$ in our town comes past $C$ at the positions $i = 2$ and $j = 5$. If we leave out $D$, $E$ and the second $C$, then we get the path $(A, C, B)$.

![The walk from A to B comes past C twice. If we leave out the orange detour in between, then we get a path.|620](../../../assets/walks-paths-cycles/walk-to-path.webp)
:::

So to find out if a vertex is reachable it doesn't matter if we look for a walk or for a path. A path also can't be arbitrarily long. It visits every vertex at most once, so in a graph with $|V|$ vertices it has at most $|V| - 1$ edges. If the graph is weighted, for example with the distances between cities, then we usually add up the weights instead of counting the edges. Finding the path where this sum is the smallest is the [[shortest-path|shortest path problem]].

We can then also apply the same logic of a closed walk to a path to make a "closed path", which we call a **cycle**. More formally:

:::definition Cycle
A walk $(v_1, v_2, \ldots, v_k)$ is a cycle if $4 \leq k$, $v_1 = v_k$, and $v_i \neq v_j$ for all $1 \leq i < j \leq k-1$.
:::

So all the vertices have to be different except for the first and the last one, which are the same because the walk is closed. We also need $4 \leq k$, because with $k = 3$ we would just go to a neighbour and then back again over the same edge. The shortest possible cycle is therefore a triangle $(v_1, v_2, v_3, v_1)$.

### Trails and circuits

There is also something in between, where the same vertex can be visited multiple times but the same edge can only be used once. This is called a **trail**, and if it ends where it started it is called a **circuit**. More formally:

:::definition Trail and circuit
A walk $(v_1, v_2, \ldots, v_k)$ is a trail if all of its edges are different, so if $\{v_i, v_{i+1}\} \neq \{v_j, v_{j+1}\}$ for all $1 \leq i < j < k$. A trail is a circuit if it is also a closed walk.
:::

So in total we get six different types, depending on what can be repeated and whether we return to where we started:

| | Repeated vertices | Repeated edges | Open or closed |
| --- | --- | --- | --- |
| **Walk** | allowed | allowed | both |
| **Closed walk** | allowed | allowed | closed |
| **Trail** | allowed | not allowed | both |
| **Circuit** | allowed | not allowed | closed |
| **Path** | not allowed | not allowed | open |
| **Cycle** | only the start | not allowed | closed |

The conditions get stricter from top to bottom. So every path is also a trail and every trail is also a walk, but not the other way around. In the same way every cycle is also a circuit and every circuit is also a closed walk.

![An example of each type on the same graph, always starting at A. The numbers show the order in which the edges are used, and everything that is visited or used more than once is orange, apart from returning to the start.|740](../../../assets/walks-paths-cycles/walk-types.webp)

Notice that the circuit in the figure uses every street of the town exactly once. This is the kind of walk that a postman would like to have, and it is what Eulerian graphs are about. We could also ask for a cycle that visits every house exactly once, which is what [[hamiltonian-graphs|Hamiltonian graphs]] are about. In our town there is no such cycle, because we always have to come past $C$ twice.

### Walks in directed graphs

The same definitions can be applied to directed graphs, but now to be able to go from one vertex to another we need to follow the direction of the edges. If there is no edge with the correct direction, then we cannot go from one vertex to the other. So in the definition of a walk we now need the edge $(v_i, v_{i+1}) \in E$ instead of $\{v_i, v_{i+1}\} \in E$.

The only other difference is that in a directed graph two vertices can already form a cycle, if there is an edge in both directions. In an undirected graph we would have to go back over the same edge, but here these are two different edges. So for a cycle in a directed graph $3 \leq k$ is enough.

:::example Walking along the likes
Let's look at the [[graphs#directed-graphs|directed graph]] again where an edge means that a person has liked a post of another person. Bob liked a post of Alice and Alice liked a post of Karen, so $(\text{Bob}, \text{Alice}, \text{Karen})$ is a path. However, there is no way of getting from Karen to Bob, because nobody has liked a post of Bob.

![A path and a cycle in the graph of the likes. The cycle only has two vertices, because Alice and Karen have liked each other's posts.|740](../../../assets/walks-paths-cycles/directed-walks.webp)

Karen has also liked a post of Alice. This means that $(\text{Alice}, \text{Karen}, \text{Alice})$ is a cycle with only two vertices.
:::

## Subgraphs

A path or a cycle only uses some of the vertices and edges of a graph. If we ignore all the others, then we are left with a smaller graph that is a part of the original one. Often we are only interested in such a part of a graph. A **subgraph** of a graph is a graph that is formed by taking a subset of the vertices and edges of the original graph. More formally:

:::definition Subgraph
A graph $H = (V', E')$ is a subgraph of the graph $G = (V, E)$ if $V' \subseteq V$ and $E' \subseteq E$.
:::

This means that a subgraph can be the original graph itself, or it can be the original graph with some vertices and edges removed. We just need to make sure that when we remove a vertex we also remove all of its edges, because an edge always needs both of its vertices.

An **induced subgraph** is a special subgraph where we only choose the vertices. We then have to keep all the edges of the original graph that are between these vertices. For example, if we have a social network and only want to look at the people in our class, then we also want to keep all the friendships between them. More formally:

:::definition Induced subgraph
Let $G = (V, E)$ be a graph and $S \subseteq V$ a subset of its vertices. The subgraph induced by $S$ is written as $G[S]$. Its vertices are $S$ and its edges are all the edges $\{a, b\} \in E$ with $a \in S$ and $b \in S$.
:::

![A graph, one of its subgraphs, and the subgraph induced by S = {1, 2, 3, 4}. Both use the same four vertices, but the induced subgraph keeps all the edges between them.|740](../../../assets/walks-paths-cycles/subgraphs.webp)

So there can be many different subgraphs with the same vertices, but only one of them is the induced subgraph. In the example above there are $5$ edges between the vertices in $S$. For a subgraph we can keep or remove each of them, so there are $2^5 = 32$ different subgraphs with these four vertices. The induced subgraph is the one where we keep all of them.

## Acyclic graphs

An **acyclic graph** is a graph that contains no cycles. So for example in the directed graph below, once we have left a vertex there is no way of getting back to it.

![A directed acyclic graph drawn in four levels, with vertex five as the only source at the top and every arc pointing downwards, so no route returns to where it started.](../../../assets/walks-paths-cycles/acyclic-graph.webp)

Acyclic graphs play a big role in computer science and many algorithms rely on the fact that the graph has no cycles. For example, a [[topological-ordering|topological ordering]] can only be done on a directed acyclic graph, short **DAG**. Common examples of DAGs are the tasks of a project or the packages of a program that depend on each other. If there were a cycle, then a task would have to be finished before it can be started. To check whether a graph has a cycle we can use a [[depth-first-search|depth first search]].

:::example Cooking pasta
Let's say we want to cook pasta. The tasks are the vertices, and there is an edge from one task to another if the first one has to be done before the second one. We first have to buy the food, then we can cook the pasta and make the sauce, and only when both of them are done can we eat.

![The tasks for cooking pasta form a DAG. If we added the orange edge there would be a cycle.|620](../../../assets/walks-paths-cycles/cooking-pasta.webp)

If we also said that we have to eat before we can buy the food, then we would get a cycle and could never start with any of the tasks.

Notice that there are two paths from buying the food to eating. If we ignored the directions of the edges, then these two paths would form a cycle. However, in a directed graph only the cycles that follow the directions count, so it is still a DAG.
:::

## Trees and forests

A **tree** combines the properties of a connected graph and an acyclic graph, so it is an acyclic graph that has only one [[connected-components|connected component]] and is therefore connected. More formally:

:::definition Tree
A tree is an undirected graph that is connected and acyclic.
:::

We have already seen a tree, the [[graphs#directed-graphs|ancestor tree]] of Alice. If we ignore the directions of its edges, then everyone is connected to Alice and there are no cycles. Both conditions together lead to the following fact:

:::theorem Paths in a tree
In a tree there is exactly one path between any two vertices.
:::

:::proof
There is at least one path, because a tree is connected. If there were two different paths between two vertices, then they would have to split up at some vertex and meet again at a later one. The two parts in between would form a cycle, but a tree has no cycles. So there can only be one path.

![Two different paths from a to b. They split up at c and meet again at d, and the two parts in between form a cycle.|620](../../../assets/walks-paths-cycles/two-paths.webp)

More formally, let's assume that there are two different paths $(p_1, p_2, \ldots, p_k)$ and $(q_1, q_2, \ldots, q_m)$ from $a$ to $b$, so $p_1 = q_1 = a$ and $p_k = q_m = b$. Let $c = p_i = q_i$ be the vertex where they split up. This means that the first $i$ vertices are the same, but $p_{i+1} \neq q_{i+1}$. There has to be such a vertex, because both paths only visit $b$ at their very end, so one path can't just be the beginning of the other.

Now we follow the first path from $c$ until we get to a vertex that is also in the set $\{q_{i+1}, \ldots, q_m\}$. This happens at $b$ at the latest. Let $d$ be this vertex, so $d = p_j = q_h$ for some $j, h > i$. If we go from $c$ to $d$ on the first path and then back to $c$ on the second path, then we get the walk:

$$
(c, p_{i+1}, \ldots, p_{j-1}, d, q_{h-1}, \ldots, q_{i+1}, c)
$$

This is a closed walk because it starts and ends at $c$. All the other vertices are different, because a path doesn't visit a vertex twice and $d$ is the first vertex where the two paths meet again. There are also at least three different vertices, because with only $c$ and $d$ we would have $p_{i+1} = d = q_{i+1}$. So the walk is a cycle, but a tree has no cycles. This means that there can't be two different paths.
:::

![The vertices 6 and 3 are connected by exactly one path. If we add a second path between them, here the orange edge, then we get a cycle and it is no longer a tree.|660](../../../assets/walks-paths-cycles/tree-vs-cycle.webp)

[[trees|Trees]] are used in many different algorithms and data structures, such as [[binary-search-trees|binary search trees]].

A **forest** is a collection of trees. So any acyclic graph is a forest, as each connected component is then a tree. More formally:

:::definition Forest
A forest is an undirected graph that is acyclic.
:::

![The same ten vertices as a graph, a tree and a forest with two trees.|740](../../../assets/walks-paths-cycles/graph-tree-forest.webp)

The tree and the forest in the figure are both subgraphs of the graph on the left. Because the tree connects all the vertices of the graph, we call it a spanning tree of the graph. If the edges have weights, then we can look for the [[minimum-spanning-trees|minimum spanning tree]], which connects all the vertices as cheaply as possible.

### The number of edges

How many edges do we need to connect all the vertices of a graph? For a tree the answer is always the same, no matter what it looks like:

:::theorem Number of edges in a tree
Every tree with $n \geq 1$ vertices has exactly $n - 1$ edges.
:::

:::proof
We start with a single vertex and no edges, and then build up the tree step by step. In each step we take an edge of the tree that goes from a vertex that we already have to a new one. Because the tree is connected, we get to every vertex like this at some point. Each step adds exactly one vertex and one edge, so after $n - 1$ steps we have all $n$ vertices and $n - 1$ edges.

![Building up a tree. Each step adds one new vertex and one new edge, which are purple.|740](../../../assets/walks-paths-cycles/growing-a-tree.webp)

There also can't be any other edges in the tree. Such an edge would connect two vertices that are already connected by a path, and together they would form a cycle.

More formally, let $T = (V, E)$ be the tree. We write $V_i$ for the set of vertices and $E_i$ for the set of edges that we have once there are $i$ vertices. So we start with $V_1 = \{v\}$ for some vertex $v \in V$ and $E_1 = \emptyset$. As long as $V_i \neq V$, there is an edge $\{a, b\} \in E$ with $a \in V_i$ and $b \notin V_i$, because otherwise the vertices in $V_i$ would not be connected to the rest of the tree. We add this edge and its new vertex:

$$
\begin{aligned}
V_{i+1} &= V_i \cup \{b\} \\
E_{i+1} &= E_i \cup \{\{a, b\}\}
\end{aligned}
$$

Because $b$ is not in $V_i$, both sets get exactly one new element. So we always have $|V_i| = i$ and $|E_i| = i - 1$, and at the end $V_n = V$ and $|E_n| = n - 1$.

We still need to show that $E_n = E$. Let's assume that there is another edge $\{c, d\} \in E \setminus E_n$. The edges in $E_n$ already connect all the vertices, so there is a path from $c$ to $d$ that only uses edges in $E_n$. This path has to visit at least one other vertex, because $\{c, d\}$ is not in $E_n$. So if we go back from $d$ to $c$ over the edge $\{c, d\}$, then we get the cycle $(c, \ldots, d, c)$. But a tree has no cycles, so there is no other edge and $|E| = n - 1$.
:::

So a tree has just enough edges to connect all of its vertices. If we remove one it is no longer connected, and if we add one we get a cycle.

A forest has one edge less for each additional tree. So a forest with $n$ vertices and $k$ trees has $n - k$ edges. In the figure with the ten vertices the tree has $9$ edges and the forest with its two trees has $8$.

We can also combine this with the [[graphs#the-handshaking-lemma|handshaking lemma]] to find out something about the degrees. A vertex of a tree with degree $1$ is called a **leaf**, because it is at the end of a branch.

:::theorem Leaves of a tree
Every tree with $n \geq 2$ vertices has at least two leaves.
:::

:::proof
The sum of all the degrees is twice the number of edges, so $2(n - 1) = 2n - 2$. Because the tree is connected, every vertex has at least degree $1$. If there were no leaves, then every vertex would have at least degree $2$ and the sum would be at least $2n$. This is $2$ too many, and each leaf only makes the sum smaller by $1$. So there must be at least two leaves.

More formally, let $L = \{v \in V \mid \deg(v) = 1\}$ be the set of leaves. The $n - |L|$ other vertices have at least degree $2$, so we get:

$$
\begin{aligned}
2n - 2 = \sum_{v \in V} \deg(v) &\geq |L| + 2(n - |L|) \\
&= 2n - |L|
\end{aligned}
$$

If we subtract $2n$ on both sides, then we get $-2 \geq -|L|$ and therefore $|L| \geq 2$.
:::
