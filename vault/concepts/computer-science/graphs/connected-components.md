---
title: Connected Components
type: concept
created: 2026-09-10
updated: 2026-12-30
tags: [theory, math]
status: draft
sources: ["src:55a8adf2a5"]
---

# Connected Components

In a [[graphs|graph]] it is not always possible to get from every vertex to every other vertex. A **connected component** is a special [[walks-paths-cycles#subgraphs|subgraph]] where all the vertices are connected to each other. These can quite easily be seen by eye, but the definition can become more complex when we look at directed graphs.

If a graph has only one connected component, so itself, then we say that it is **connected**. If it has more than one connected component, then it is **disconnected**.

## Undirected graphs

In an undirected graph, a connected component is a subset of the vertices such that there is a path between every pair of vertices in the subset. We also want the connected components to be as large as possible, so if a vertex can be reached then it also belongs to the connected component. More formally:

:::definition Connected component
Let $G = (V, E)$ be an undirected graph. A connected component of $G$ is a non-empty set of vertices $C \subseteq V$ such that there is a path between every two vertices in $C$ and no edge between a vertex in $C$ and a vertex outside of $C$.
:::

If we think of a communication network, then a connected component would be a group of people that can communicate with each other, possibly by passing a message on through other people. If there are multiple connected components, then there are groups of people that cannot communicate with each other.

![An example of a graph with 2 connected components.|700](../../../assets/connected-components/connected-components.webp)

So for example in the figure $\{A, B, C\}$ is not a connected component, even though there is a path between all three of them. This is because the edge $\{A, D\}$ leads out of the set. So $D$ also belongs to the connected component, and so does everything that we can reach from $D$. In total we get the two connected components $\{A, B, C, D, E, F, G, H, I\}$ and $\{J, K, L\}$.

Notice that the definition only talks about the vertices. If we also want the edges, then we take the [[walks-paths-cycles#subgraphs|induced subgraph]] $G[C]$, so all the edges between the vertices in $C$.

Another way to look at this is with an [[equivalence-relations|equivalence relation]]. We have already seen that two vertices being [[graphs#order-and-degree|adjacent]] is not an equivalence relation. However, if we build the relation of connectivity, i.e. say that two vertices are related if there is a path between them, then we do get an equivalence relation. Now all three conditions hold for the following reasons:

- **Reflexive:** To get from $a$ to $a$ we don't have to go anywhere, so there is always a path without any edges.
- **Symmetric:** If there is a path from $a$ to $b$, then we can walk the same path backwards to get from $b$ to $a$.
- **Transitive:** If there is a path from $a$ to $b$ and a path from $b$ to $c$, then we can first go to $b$ and from there on to $c$. If we come past the same vertex twice, then we can just [[walks-paths-cycles#paths-and-cycles|leave out the detour in between]].

![The path from a to b is purple and the path from b to c is orange. Both of them visit d, so if we follow one after the other we can leave out the way from d to b and back.|680](../../../assets/connected-components/joining-paths.webp)

The equivalence classes are then exactly the connected components:

:::theorem Connected components as equivalence classes
Let $G = (V, E)$ be an undirected graph. The relation "there is a path from $a$ to $b$" is an equivalence relation on $V$, and its equivalence classes are the connected components of $G$.
:::

:::proof
We have already seen the idea for the three conditions. More formally, we write $a \sim b$ if there is a path from $a$ to $b$:

- **Reflexive:** $(a)$ is a path of length $0$ from $a$ to $a$, so $a \sim a$.
- **Symmetric:** If $(v_1, v_2, \ldots, v_k)$ is a path from $a$ to $b$, then $(v_k, \ldots, v_2, v_1)$ is a path from $b$ to $a$. It uses the same edges, because $\{v_i, v_{i+1}\} = \{v_{i+1}, v_i\}$.
- **Transitive:** Let $(v_1, \ldots, v_k)$ be a path from $a$ to $b$ and $(w_1, \ldots, w_m)$ a path from $b$ to $c$. Because $v_k = w_1 = b$, we get the walk $(v_1, \ldots, v_k, w_2, \ldots, w_m)$ from $a$ to $c$. And if there is a walk from $a$ to $c$, then there is also a path from $a$ to $c$.

Now let $C = \{b \in V \mid a \sim b\}$ be the equivalence class of a vertex $a$. For any two vertices $b, c \in C$ we have $b \sim a$ and $a \sim c$, so there is a path between them. There is also no edge that leads out of $C$. If there were an edge $\{b, c\}$ with $b \in C$ and $c \notin C$, then $a \sim b$ and $b \sim c$. So we would also have $a \sim c$, and $c$ would be in $C$. This means that every equivalence class is a connected component.

For the other direction, let $C$ be a connected component and $a \in C$. There is a path from $a$ to every other vertex in $C$. There is also no path from $a$ to a vertex outside of $C$, because one of its edges would have to lead out of $C$. So $C$ is exactly the equivalence class of $a$.
:::

This means that every vertex is in exactly one connected component. For example in the [[graphs|social network]] with the six people there are two of them, one with only John and one with the other five people.

### The number of connected components

How many connected components can a graph have? Let's start with a graph that has no edges and then add the edges one after the other. In the beginning every vertex is a connected component on its own. If a new edge connects two different components, then they become a single one and there is one component less. If both of its vertices are already in the same component, then nothing changes.

![Adding edges to a graph with five vertices. The first three edges each connect two components. The orange edge is between two vertices that are already in the same component, so there are still two components.|740](../../../assets/connected-components/adding-edges.webp)

So each edge can reduce the number of components by at most one:

:::theorem Number of connected components
An undirected graph with $n$ vertices and $m$ edges has at least $n - m$ connected components.
:::

:::proof
We add the edges one after the other, like in the figure. More formally, let $E = \{e_1, e_2, \ldots, e_m\}$ be the edges. We write $G_i = (V, \{e_1, \ldots, e_i\})$ for the graph with only the first $i$ edges and $c_i$ for its number of connected components. The graph $G_0$ has no edges, so $c_0 = n$.

Now we add the edge $e_{i+1} = \{a, b\}$ to $G_i$. There are two cases:

- $a$ and $b$ are in the same component of $G_i$. Then there already is a path from $a$ to $b$, and wherever a path uses the new edge we could also use this path instead. So no new vertices are connected and $c_{i+1} = c_i$.
- $a$ is in a component $A$ and $b$ is in another component $B$. Then every vertex in $A$ can now reach every vertex in $B$ over the new edge, so $A \cup B$ is a single component. The other components stay the same, so $c_{i+1} = c_i - 1$.

In both cases we have $c_{i+1} \geq c_i - 1$. After all $m$ edges we therefore get $c_m \geq c_0 - m = n - m$.
:::

This also means that a connected graph with $n$ vertices needs at least $n - 1$ edges, because otherwise there would be more than one component. A [[walks-paths-cycles#the-number-of-edges|tree]] has exactly this many, so it connects its vertices with as few edges as possible. If we really want to keep track of the components while we add the edges, then we can use a [[union-find|union-find]] data structure.

### Finding the connected components

To find the connected components of an undirected graph, we can simply use either a [[breadth-first-search|breadth first search]] or a [[depth-first-search|depth first search]]. If we start at some vertex, then the search visits exactly the vertices in its connected component. We then look for a vertex that hasn't been visited yet and start again from there, until all the vertices have been visited. The number of times we had to start a search is then the number of connected components. The algorithm would then look something like this:

```java
public int numberOfConnectedComponents(List<List<Integer>> graph) {
    int n = graph.size();
    boolean[] visited = new boolean[n];
    int count = 0;
    for (int i = 0; i < n; i++) {
        if (!visited[i]) {
            dfs(graph, i, visited);
            count++;
        }
    }
    return count;
}
```

Even though we start multiple searches, the time complexity is still $O(|V| + |E|)$. This is because all the searches use the same `visited` array, so each vertex is only visited once in total and not once per search.

## Directed graphs

In a directed graph the directions of the edges matter. If we can get from $a$ to $b$, then this doesn't mean that we can also get back from $b$ to $a$. This gives us two types of connected components, weakly connected components and strongly connected components.

:::warning Connectivity in directed graphs is not an equivalence relation
For undirected graphs we have seen that we get an equivalence relation if we say that two vertices are related if there is a path between them. Is this still true if the edges have a direction? A path then has to follow the direction of the edges. So let's write $a \sim b$ for "there is a path from $a$ to $b$" and go through the three conditions again:

- **Reflexive:** $a \sim a$ holds for the same reason as before, because to get from $a$ to $a$ we don't have to go anywhere.
- **Symmetric:** $a \sim b \implies b \sim a$ does not hold anymore, because we can't walk the same path backwards. In the [[graphs#directed-graphs|example with the likes]] there is a path from Bob over Alice to Karen, but there is no path from Karen to Bob, because nobody has liked a post of Bob.
- **Transitive:** $a \sim b \land b \sim c \implies a \sim c$ still holds, because we can first go from $a$ to $b$ and from there on to $c$. All the edges are then still followed in the right direction.

So the only thing that is missing is the symmetry. We can fix this by asking for both directions, i.e. two vertices are related if there is a path from $a$ to $b$ and also a path from $b$ to $a$. Now all three conditions hold again:

- **Reflexive:** The path without any edges works for both directions.
- **Symmetric:** If we swap $a$ and $b$, then we are still asking for the same two paths.
- **Transitive:** If we can get from $a$ to $b$ and from $b$ to $c$, then we can get from $a$ to $c$. For the way back we go from $c$ to $b$ and then from $b$ to $a$.

The equivalence classes are now called the [[#strongly-connected-components|strongly connected components]]. In the example with the likes only Alice and Karen can reach each other in both directions, so everyone else is on their own.

The other option is to just ignore the directions. Then we are back to an undirected graph, where we already know that it is an equivalence relation. In this case the equivalence classes are called the [[#weakly-connected-components|weakly connected components]].

![The equivalence classes for the likes. If we need a path in both directions there are five of them, and if we ignore the directions there are only two.|740](../../../assets/connected-components/likes-components.webp)
:::

### Weakly connected components

**Weakly connected components** are the same as connected components in an undirected graph, so you just ignore the directions of the edges.

In other words, we look at the so-called **underlying graph** of the directed graph. The underlying graph is the undirected graph that is formed by ignoring the directions of the edges in the directed graph. So if there is a directed edge from $a$ to $b$, then there is an edge between $a$ and $b$ in the underlying graph. More formally:

:::definition Weakly connected component
Let $G = (V, E)$ be a directed graph. Its underlying graph is the undirected graph $G' = (V, E')$ with $E' = \{\{a, b\} \mid (a, b) \in E\}$. A weakly connected component of $G$ is a connected component of $G'$.
:::

This also means that we can find them by using the algorithm from above on the underlying graph.

![An example of a directed graph with 2 weakly connected components.|680](../../../assets/connected-components/weakly-connected.webp)

### Strongly connected components

**Strongly connected components** are a bit more complex. There must again be a path between every pair of vertices, but now the path must follow the direction of the edges. So in other words, after following the edges in the direction of the arrows, you must be able to get back to the original vertex. More formally:

:::definition Strongly connected component
Let $G = (V, E)$ be a directed graph. A strongly connected component of $G$ is a non-empty set of vertices $C \subseteq V$ such that for every two vertices $a, b \in C$ there is a directed path from $a$ to $b$ and a directed path from $b$ to $a$, and no further vertex can be added to $C$ without breaking this.
:::

![The same directed graph has 4 strongly connected components. The grey edges go from one component to another.|680](../../../assets/connected-components/strongly-connected.webp)

Notice that this is the same graph as before, but now we have four components instead of two. For example we can get from $E$ to $A$, but there is no way of getting back from $A$. So $A$ is a strongly connected component on its own. The same goes for $F$, because there is no edge that leads to $F$. The vertices $B$, $C$, $D$ and $E$ are in the same component because of the cycle $(B, C, D, E, B)$. If we follow it around, then we get from each of them to all the others.

We have already seen that the strongly connected components are the equivalence classes of a relation. So here every vertex is again in exactly one component.

:::example One-way streets
Let's go back to our [[walks-paths-cycles#walks|town]] with the five houses, but now all of its streets become one-way streets. We still want to be able to drive from every house to every other house. So the directed graph should only have one strongly connected component.

![The town with one-way streets. On the left we can get from every house to every other house. On the right only the street between C and E goes in the other direction, and there are already three strongly connected components.|680](../../../assets/connected-components/one-way-streets.webp)

On the left this works, because we can drive around both triangles and change from one to the other at $C$. On the right we have only turned around one street. We can still get from $C$ to $D$ and $E$, but now there is no way of getting back. So $D$ and $E$ are each a strongly connected component on their own.
:::

### Condensation

If we draw each strongly connected component as a single vertex and only keep the edges that go from one component to another, then we get the **condensation** of the graph. More formally:

:::definition Condensation
Let $G = (V, E)$ be a directed graph. The vertices of its condensation are the strongly connected components of $G$. There is an edge from a component $C$ to another component $D$ if there is an edge $(a, b) \in E$ with $a \in C$ and $b \in D$.
:::

![The condensation of the graph above. Only the edges from E to A and from F to H are left.|560](../../../assets/connected-components/condensation.webp)

In the figure there is no way of getting back to a component once we have left it. This is always the case:

:::theorem Condensation without cycles
The condensation of a directed graph is always a directed graph [[walks-paths-cycles#acyclic-graphs|without cycles]], so a DAG.
:::

:::proof
If there were a cycle, then we could get from each of the components on the cycle to all the others and back again. So they would have been a single strongly connected component to begin with.

More formally, let's assume that there is a cycle $(C_1, C_2, \ldots, C_k)$ of components with $C_1 = C_k$. We pick a vertex $a \in C_1$ and a vertex $b \in C_2$. Inside of a component we can get from every vertex to every other one, so we can always get to the vertex where the edge to the next component starts. This gives us two walks:

- From $a$ we go to the edge that leads from $C_1$ to $C_2$, follow it, and then go to $b$ inside of $C_2$.
- From $b$ we follow the rest of the cycle in the same way through $C_3, \ldots, C_{k-1}$ until we are back in $C_k = C_1$, and there we go to $a$.

So there is a path from $a$ to $b$ and a path from $b$ to $a$. This means that $a$ and $b$ are in the same strongly connected component, so $C_1 = C_2$. But the edges of the condensation only go between different components, so there can't be a cycle.
:::

This is very useful because many problems are a lot simpler on a graph without cycles. For example, we can find a [[topological-ordering|topological ordering]] of the components, even if the original graph doesn't have one. The strongly connected components can be found in $O(|V| + |E|)$ with Tarjan's or Kosaraju's algorithm, which are both based on a [[depth-first-search#finding-the-strongly-connected-components|depth first search]].

## Giant components

If a connected component includes a large portion of the graph, then it is commonly referred to as a **giant component**. There is no strict definition of what a giant component is, but it is commonly used to refer to connected components that include more than 50% of the vertices in the graph. Many large networks in the real world, such as social networks, have one giant component and lots of very small ones.

But why is there usually just one? We can get an idea of this by starting with a graph that has no edges and then adding random edges one after the other. In the beginning there are only small components. However, as soon as the average degree is larger than $1$, the largest component suddenly starts to grow. This is because the larger a component is, the more likely it is that the next random edge connects it to another one.

![The largest connected component of a random graph with 20,000 vertices while we add more and more edges. At an average degree of 1 it only contains 4% of the vertices, at an average degree of 2 it already contains 80%.|640](../../../assets/connected-components/giant-component.webp)

But why does this happen exactly at an average degree of $1$? Let's start at some vertex and look at its neighbours, then at the neighbours of these neighbours and so on, just like in a [[breadth-first-search|breadth first search]]. If each vertex leads us to less than one new vertex on average, then we find fewer and fewer vertices in each step and the search soon comes to an end. However, if each vertex leads us to more than one new vertex on average, then we can find more and more of them, until we have reached a large part of the graph.

To write this down more formally, we first need to say what we mean by a random graph:

:::definition Random graph
A random graph $G(n, p)$ has $n$ vertices, and for each pair of vertices there is an edge with probability $p$, [[independence|independently]] of all the other pairs.
:::

So for each possible edge we flip a coin that lands on heads with probability $p$. How many neighbours can we then expect a vertex $a$ to have? For each other vertex $b$ let $X_b$ be $1$ if there is an edge between $a$ and $b$, and $0$ if there is none. So $X_b$ has a [[bernoulli-distribution|Bernoulli distribution]], and its [[expectation|expected value]] is

$$
\mathbb{E}[X_b] = 1 \cdot p + 0 \cdot (1 - p) = p
$$

The degree of $a$ is the sum of these $n - 1$ random variables, so it has a [[binomial-distribution|binomial distribution]]. Because the expectation is [[expectation#linearity|linear]], we can just add up the expected values:

$$
\mathbb{E}[\deg(a)] = \sum_{b \neq a} \mathbb{E}[X_b] = (n - 1)p
$$

We write $c = (n - 1)p$ for this expected degree. If we want an expected degree of $c$, then we therefore have to choose $p = \frac{c}{n - 1}$.

But why is this also the average degree of the graph? An expected value tells us what we get on average if we repeat something many times, but here we only have a single graph. However, for this one graph we have already flipped $\frac{n(n-1)}{2}$ independent coins, one for each pair of vertices. This is the idea of the [[law-of-large-numbers|law of large numbers]]. With so many flips, the number of heads is almost always close to its expected value. So the graph has $m \approx \frac{n(n-1)}{2} p$ edges, and for the [[graphs#average-degree|average degree]] we get

$$
\frac{2m}{n} \approx \frac{2}{n} \cdot \frac{n(n-1)}{2} p = (n - 1)p = c
$$

So for example with $20{,}000$ vertices and $c = 2$ the average degree is almost always between $1.95$ and $2.05$. This is also why it makes almost no difference that we have added a fixed number of random edges in the figure. Now we can say more precisely what we see there:

:::theorem Giant component
Let $G(n, p)$ be a random graph with an expected degree of $c = (n - 1)p$. If $c$ stays the same and $n$ gets larger and larger, then the following holds with a probability that goes to $1$:

- If $c < 1$, then the largest connected component only has $O(\log n)$ vertices.
- If $c > 1$, then the largest connected component contains a constant fraction of all the vertices. This fraction gets closer and closer to the positive solution $S$ of the equation $S = 1 - e^{-cS}$. All the other components only have $O(\log n)$ vertices.
:::

This was first shown by the mathematicians Paul Erdős and Alfréd Rényi in 1960, which is why such a graph is also called an **Erdős-Rényi graph**. Let's look at the two cases one after the other.

### An average degree below 1

Let $c < 1$ and let's pick some vertex $a$. Like for the [[breadth-first-search#shortest-paths-in-unweighted-graphs|breadth first search]] we write $L_d$ for the set of all the vertices with distance $d$ from $a$, so $L_0 = \{a\}$. Each vertex in $L_d$ has at most $n - 1$ possible edges to vertices that we haven't seen yet, and each of these edges exists with probability $p$. So with the same sum as for the degree, we expect it to lead us to at most $(n - 1)p = c$ new vertices:

$$
\mathbb{E}\big[|L_{d+1}|\big] \leq c \cdot \mathbb{E}\big[|L_d|\big]
$$

We start with $|L_0| = 1$ and in each step we get at most another factor of $c$, so $\mathbb{E}\big[|L_d|\big] \leq c^d$. If we add up all the levels, then we get the expected number of vertices in the connected component $C$ of $a$. This is a [[convergent-series#three-series-worth-knowing|geometric series]], and because $c < 1$ its sum is finite:

$$
\mathbb{E}\big[|C|\big] = \sum_{d=0}^{\infty} \mathbb{E}\big[|L_d|\big] \leq \sum_{d=0}^{\infty} c^d = \frac{1}{1 - c}
$$

So for example for $c = 0.5$ we expect the component of a vertex to have at most $2$ vertices, and for $c = 0.9$ at most $10$. Notice that $n$ doesn't appear in this formula. So this is the case no matter how large the graph is.

However, this is only the expected value, so there could still be some components that are a lot larger. To show that they also only have $O(\log n)$ vertices, we need to look at how likely it is that a component is far above its expected size:

:::proof Largest component
The idea is that a component can only have more than $k$ vertices if the first $k$ vertices that we look at lead us to at least $k$ new ones. We only expect them to lead us to $ck$ new ones, so for a large $k$ this is very unlikely.

More formally, we can assume that $c \geq \frac{1}{2}$, because with a smaller $c$ there are only fewer edges and the components only get smaller. We start at a vertex $a$ and go through the vertices of its component $C$ one after the other. For each of them we flip the coins for all the possible edges to vertices that we haven't found yet. We never need the same coin twice, so for the first $k$ vertices we flip at most $k(n - 1)$ independent coins. If $|C| > k$, then we have found at least $k + 1$ vertices by then. Each of them except for $a$ was found with a coin that landed on heads, so there were at least $k$ heads.

Let $X$ be the number of heads if we flip exactly $k(n - 1)$ of these coins. Its expected value is $\mu = \mathbb{E}[X] = k(n - 1)p = ck$. If we choose $\varepsilon = \frac{1 - c}{c}$, then $\varepsilon \leq 1$ and $(1 + \varepsilon)\mu = k$. So the [[concentration-inequalities#chernoff-bounds|Chernoff bound]] gives us

$$
\begin{aligned}
\mathbb{P}\big(|C| > k\big) &\leq \mathbb{P}\big(X \geq (1 + \varepsilon)\mu\big) \\
&\leq e^{-\varepsilon^2 \mu / 3} \\
&= e^{-(1 - c)^2 k / (3c)} \\
&\leq e^{-(1 - c)^2 k / 3}
\end{aligned}
$$

If we choose $k = \frac{6 \ln n}{(1 - c)^2}$ and round it up, then this is at most $e^{-2 \ln n} = \frac{1}{n^2}$. There are $n$ vertices where we could have started. So by the [[probability-spaces#monotonicity-and-the-union-bound|union bound]] the probability that any of them is in a component with more than $k$ vertices is at most $n \cdot \frac{1}{n^2} = \frac{1}{n}$, which goes to $0$. Because $c$ stays the same, $k$ is in $O(\log n)$.
:::

### An average degree above 1

Now let $c > 1$ and let's say that there is a giant component that contains the fraction $S$ of all the vertices. How large is $S$? The idea is that a vertex is not in the giant component exactly if none of its edges leads into it.

Let $a$ be some vertex. For another vertex $b$ the edge $\{a, b\}$ exists with probability $p$, and $b$ is in the giant component with probability $S$. So $a$ is connected to the giant component over $b$ with probability $pS$, and it is not with probability $1 - pS$. If $a$ is not in the giant component, then this has to be the case for all the $n - 1$ other vertices:

$$
\begin{aligned}
1 - S &= (1 - pS)^{n-1} \\
&= \left(1 - \frac{cS}{n - 1}\right)^{n-1} \approx e^{-cS}
\end{aligned}
$$

In the last step we have used that $\left(1 - \frac{x}{n}\right)^n$ gets closer and closer to $e^{-x}$ if $n$ gets larger. This is the same step that leads us [[poisson-distribution#from-binomial-to-poisson|from the binomial to the Poisson distribution]]. So $S$ has to be a solution of the equation

$$
S = 1 - e^{-cS}
$$

Notice that this is not a complete proof, because we have treated the other vertices as if they were independent of each other. This is not quite true, but for a large graph the difference disappears.

We can't simply solve the equation for $S$, because it is on both sides. However, we can draw the line $S$ and the curve $1 - e^{-cS}$ and look for the points where they meet. One of these points is always $S = 0$, so no giant component at all. The question is whether there is another one:

![The two sides of the equation for three different average degrees. Only the curve for c = 2 is steeper than the line at the start, so it is the only one that meets the line again, at about 0.8.|480](../../../assets/connected-components/giant-component-equation.webp)

This depends on how steep the curve is at the start. Its [[derivative-rules|slope]] is $c e^{-cS}$, so at $S = 0$ the slope is exactly $c$. The line has a slope of $1$ everywhere, and this is where the $1$ comes from:

- If $c \leq 1$, then the curve is not steeper than the line at the start. After that it only gets flatter, so it stays below the line and $S = 0$ is the only solution.
- If $c > 1$, then the curve is steeper than the line at the start, so at first it is above the line. At $S = 1$ it is below the line, because $1 - e^{-c} < 1$. So they have to meet somewhere in between, and because the curve only gets flatter this only happens once. This is the size of the giant component.

So for example for $c = 2$ we get $S \approx 0.80$, because $1 - e^{-2 \cdot 0.80} \approx 0.80$. This matches the $80\%$ that we have seen in the random graph with 20,000 vertices.

We can also turn the question around and ask which average degree we need for a certain fraction $S$. For this we solve the equation for $c$:

$$
c = \frac{-\ln(1 - S)}{S}
$$

If we want $50\%$ of the vertices to be in the giant component, then we get $c = 2 \ln 2 \approx 1.39$. So if friendships were completely random, then it would already be enough if everyone had $1.39$ friends on average.

### Why there is only one

Now we can also come back to the question why there is usually just one giant component. Let's say that there are two large components that contain the fractions $S_1$ and $S_2$ of all the vertices. The next random edge connects them if one of its vertices is in the first component and the other one is in the second component. There are two ways for this to happen, so the probability is about $2 S_1 S_2$. The two components can only get larger, so the probability that they are still not connected after $m$ more edges is at most

$$
(1 - 2 S_1 S_2)^m
$$

So for example if both of them contain $10\%$ of the vertices, then each new edge connects them with a probability of $2\%$. After $1000$ more edges the probability that they are still not connected is only $0.98^{1000} \approx 0.000000002$. In the random graph with 20,000 vertices this only increases the average degree by $0.1$. So as soon as there are two large components, they become a single one almost immediately.
