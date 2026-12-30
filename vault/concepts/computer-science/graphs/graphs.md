---
title: Graphs
type: concept
created: 2026-09-10
updated: 2026-12-30
tags: [theory, math]
status: draft
sources: ["src:55a8adf2a5", "src:b82962e1a8"]
---

# Graphs

A graph is one of the most fundamental but also most diverse data structures in computer science. Graphs are used to represent relationships between various entities or elements. The entities are called the **vertices**, and if two of them are related we connect them with an **edge**. More formally:

:::definition Graph
A graph is a pair $G = (V, E)$ where $V$ is a set of vertices and $E$ is a set of edges. Each edge is an unordered pair $\{a, b\}$ of two vertices $a, b \in V$.
:::

So an edge is simply written as the two vertices that it connects. There are also some words that we will use all the time when talking about vertices and edges. Let's say there is an edge $e = \{a, b\} \in E$. Then we say that $a$ and $b$ are **adjacent**, connected or neighbours, and that the edge $e$ is **incident** to $a$ and $b$.

In some graphs there can be **[[multirelational-graphs|multiple edges]]** between the same two vertices, or an edge $\{a, a\}$ that connects a vertex to itself, which is called a **self-loop**. For simplicity in the beginning, we will not allow either of them.

:::example A social network
A graph can be used to represent a social network where the vertices are people and the edges represent whether they are friends with each other or not, i.e. if two people are friends, there is an edge between them and if they are not friends, there is no edge between them. In the graph below we have $G = (V, E)$ where:

- $V = \{\text{Bob}, \text{Alice}, \text{Michael}, \text{Urs}, \text{Karen}, \text{John}\}$
- $E = \{\{\text{Bob}, \text{Alice}\},\allowbreak \{\text{Bob}, \text{Michael}\},\allowbreak \{\text{Alice}, \text{Urs}\},\allowbreak \{\text{Alice}, \text{Karen}\}\}$

![Six people as dots joined by four edges: Bob to Alice and to Michael, Alice to Urs and to Karen, with John standing apart, joined to nobody.](../../../assets/graphs/friendship-graph.webp)

So for example Bob and Alice are adjacent because they are friends, but Bob and Urs are not.

The most famous social network of this kind is probably Facebook. I recommend watching the movie *The Social Network* from 2010 ([trailer](https://www.youtube.com/watch?v=lB95KLmpLR4)) to learn more about how it was founded and all its "interesting" history.
:::

## Graphs versus networks

You might have noticed that we called this example a social network and not a social graph. The two terms graph and network are commonly used interchangeably, so what is a network and what is the difference between a network and a graph? Turns out it's not much. The only real difference is the terminology. A **network** is a graph with a real-world context. So the example above is a network, because its vertices are people and its edges are friendships. If we remove the names and only look at the dots and the lines between them, then it is just a graph. When talking about a network we also tend to talk about nodes and links instead of vertices and edges:

| Graphs | Networks |
| --- | --- |
| Vertices | Nodes |
| Edges | Links |

There is also [an article](https://bence.ferdinandy.com/2018/05/27/whats-the-difference-between-a-graph-and-a-network/) that goes into more detail about the differences between the two. The questions we ask are often different as well. For graphs we are mostly interested in algorithms and proofs, whereas for networks we are often interested in the statistics of large networks that were observed in the real world, for example their [[connected-components#giant-components|giant components]] or their [[communities]].

:::info Graphs of functions
When starting to learn about graphs, you might have thought about a different type of graph. You most likely visualized a Cartesian plane with x and y axes and a line or curve representing a function, so the **graph of a function**. This is very different from the graphs we have been talking about so far.

The graph of a [[functions|function]] is a visual representation of the relationship between the input values and their corresponding output values. Formally, for a function $f$ with the domain $D$ it is the set of ordered pairs

$$
G(f) = \{(x, y) \mid x \in D,\ y = f(x)\}
$$

So for example for $f(x) = 2x + 1$ the pairs $(-1, -1)$, $(0, 1)$ and $(1, 3)$ are all part of the graph. Each pair is a point on the Cartesian plane, and if we draw all of them we get a line.

![The graph of the function f(x) = 2x + 1 with three of its points.|460](../../../assets/graphs/graph-of-a-function.webp)
:::

## Order and degree

Let's go back to our social network. The first things we might want to know are how many people there are, how many friends each of them has, and if there is somebody without any friends. All of these have a name, so we can analyze its graph and define some properties of it:

- The **order** of a graph is the number of vertices in the graph, so $|V|$. In the social network the order of the graph is $6$, so it could also be called an order-6 graph.
- The **degree of a vertex** is the number of edges connected to that vertex. We denote the degree of a vertex $v$ as $\deg(v)$. In the social network Alice has the most friends with a degree of $3$, so $\deg(\text{Alice}) = 3$.
- A vertex with degree $0$ is not connected to any other vertex and is therefore called an **isolated vertex**. In the social network John is an isolated vertex, because $\deg(\text{John}) = 0$. Poor John.

:::warning Adjacency is not an equivalence relation
It is easy to think that two vertices being adjacent is an [[equivalence-relations|equivalence relation]]. As a reminder, an equivalence relation has to be reflexive, symmetric and transitive. If we write $a \sim b$ for "$a$ is adjacent to $b$", so for $\{a, b\} \in E$, then the following would have to be true for all vertices $a, b, c \in V$:

- **Reflexive:** $a \sim a$, so every vertex is related to itself. This does not hold, because every vertex $a$ would need to have a self-loop $\{a, a\} \in E$. This isn't often the case, especially as usually for simplicity self-loops are not allowed.
- **Symmetric:** $a \sim b \implies b \sim a$, so the relation always goes both ways. This holds, because $\{a, b\}$ and $\{b, a\}$ are the same edge.
- **Transitive:** $a \sim b \land b \sim c \implies a \sim c$, so the friends of my friends would always have to be my friends as well. This does not hold. In our social network Bob is friends with Alice and Alice is friends with Urs, but Bob and Urs are not friends.

However, if we build the relation of connectivity, i.e. say that two vertices are related if there is a [[walks-paths-cycles|path]] between them, then we do get an equivalence relation. Now all three conditions hold for the following reasons:

- **Reflexive:** To get from $a$ to $a$ we don't have to go anywhere, so there is always a path without any edges.
- **Symmetric:** If there is a path from $a$ to $b$, then we can walk the same path backwards to get from $b$ to $a$.
- **Transitive:** If there is a path from $a$ to $b$ and a path from $b$ to $c$, then we can first go to $b$ and from there on to $c$. If we come past the same vertex twice, then we can just leave out the detour in between.

Its equivalence classes are the [[connected-components|connected components]] of the graph. In our social network there are two of them, one with only John and one with the other five people.
:::

## The handshaking lemma

The handshaking lemma is a simple but important theorem in graph theory that is also rather intuitive. It says that the sum of the degrees of all the vertices in a graph is equal to twice the number of edges in the graph. More formally:

:::theorem Handshaking lemma
For every graph $G = (V, E)$ it holds that
$$
\sum_{v \in V} \deg(v) = 2|E|
$$
:::

The intuition behind this is that each edge connects two vertices, so it contributes $1$ to the degree of both of them. You can also imagine it as a handshake, hence the name. Each vertex is a person, and an edge is that person stretching out their arm to the middle and the other person doing the same, so that they can shake hands. So for each handshake (edge) two people need to stretch out their arm (degree).

![The friendship graph with every edge drawn as two arms that meet in the middle. The number in each vertex is its degree, so the number of its arms. There are 4 handshakes and therefore 8 arms.|660](../../../assets/graphs/handshakes.webp)

### Average degree

With the handshaking lemma we know the sum of all the degrees without having to look at each vertex, because we only need the number of edges. This means that we also know how many neighbours a vertex has on average. We just have to divide the sum by the number of vertices:

$$
\frac{1}{|V|} \sum_{v \in V} \deg(v) = \frac{2|E|}{|V|}
$$

So the average degree of a graph is always $2|E|/|V|$. For example in the friendship graph the average degree is $8/6 \approx 1.33$.

This also means that there are always vertices $a, b \in V$ such that

$$
\deg(a) \geq \frac{2|E|}{|V|} \qquad \text{and} \qquad \deg(b) \leq \frac{2|E|}{|V|}
$$

because it is not possible that all the vertices are below the average or that all of them are above it. We can think of it as sharing the $8$ arms fairly between the $6$ people, so that everyone gets $1.33$ arms. If Alice has more than this fair share, then somebody else must have less, because there are only $8$ arms in total. And if everyone had less than $1.33$ arms, then there would be fewer than $8$ arms together. The only way that nobody is above or below the average is if everyone has exactly the same degree, which is why we need $\geq$ and $\leq$ here.

![The degrees of the six people as stacks of arms. Bob and Alice are above the average, so the others have to be below it.|620](../../../assets/graphs/average-degree.webp)

### Number of odd degrees

The handshaking lemma also tells us something about the vertices with an odd degree:

:::theorem Number of odd degrees
In every graph the number of vertices with an odd degree is even.
:::

To see why, let's first look at what happens if we add up even and odd numbers. A number is even if it is a multiple of $2$, so if we can write it as $2x$ for some integer $x$. If we add two even numbers we get $2x + 2y = 2(x + y)$, which is again a multiple of $2$. So no matter how many even numbers we add up, the result is always even.

An odd number is always one more than an even number, so we can write it as $2x + 1$. If we add two odd numbers, then the two ones that are left over also give us a $2$:

$$
(2x + 1) + (2y + 1) = 2(x + y + 1)
$$

So two odd numbers together are even. If we add a third one, then there is again a one left over and the sum is odd. This means that adding up odd numbers only gives an even number if there is an even number of them.

Now we split the sum of the degrees into the vertices with an even degree $V_{\text{even}}$ and the vertices with an odd degree $V_{\text{odd}}$:

$$
\sum_{v \in V} \deg(v) = \sum_{v \in V_{\text{even}}} \deg(v) + \sum_{v \in V_{\text{odd}}} \deg(v) = 2|E|
$$

We know that the whole sum is equal to $2|E|$, hence a multiple of $2$ and therefore even. The sum over $V_{\text{even}}$ is also even, because we only add up even numbers. So the sum over $V_{\text{odd}}$ must be even as well, because otherwise the whole sum would be odd. However, adding up odd numbers only gives an even number if there is an even number of them, so $|V_{\text{odd}}|$ is even. In the friendship graph there are four of them: Alice with degree $3$, and Michael, Urs and Karen with degree $1$.

### k-regular graphs

A **$k$-regular graph** is a graph where each vertex has the same degree $k$. So all vertices have the same number of edges connected to them.

![Regular graphs with six vertices, for every possible k. The last one contains all possible edges.|740](../../../assets/graphs/regular-graphs.webp)

These all look very similar, because the vertices are always on a circle. However, being regular only says something about the degrees and not about the shape of the graph. For example, two triangles are 2-regular and have six vertices just like the ring above, but they are not even connected to each other.

![Regular graphs can look very different. The cube and the Petersen graph are both 3-regular, and the icosahedron is a die with 20 sides, where 5 edges meet in every corner.|740](../../../assets/graphs/more-regular-graphs.webp)

:::example The Petersen graph
The **Petersen graph** is named after the Danish mathematician Julius Petersen and is probably the most famous 3-regular graph. The easiest way to draw it is with a ring of five vertices on the outside and a star of five vertices on the inside, where each vertex of the ring is connected to one point of the star. But what does it represent?

Imagine five friends who want to play tennis in teams of two. If we number the friends from $1$ to $5$, then there are $10$ possible teams, and these are our vertices. Two teams can only play against each other if nobody is in both teams, so in this case we connect them with an edge.

![The Petersen graph as teams of two out of five friends. The purple team of 1 and 2 can play against the three orange teams.|440](../../../assets/graphs/petersen-graph.webp)

So for example the team of $1$ and $2$ can play against the teams that we can make with $3$, $4$ and $5$. There are three of them: $3$ and $4$, $3$ and $5$, and $4$ and $5$. This is the same for every team, because there are always three friends left over. This is why every vertex has degree $3$.

The Petersen graph is also often used as a counterexample. The cube and the icosahedron in the figure above are drawn so that no two edges cross each other. If this is possible, then we call the graph a **planar graph**. For the Petersen graph it is not possible, no matter where we put the vertices. Planar graphs are for example important for [[graph-coloring|graph colouring]], where two connected vertices are not allowed to have the same colour. If the graph is planar, then four colours are always enough.
:::

When we draw a graph we can put the vertices wherever we want. This doesn't change the graph, because the only thing that matters is which vertices are connected. So does every regular graph have such a nice pattern, and we just have to move the vertices to the right place? Often this is the case. The graph on the left below looks like a mess, but if we move its vertices we get the Petersen graph.

![Moving the vertices of the graph on the left gives us the Petersen graph. The Frucht graph on the right is also 3-regular, but it has no symmetry at all.|740](../../../assets/graphs/moving-vertices.webp)

However, this doesn't always work. If a drawing has a nice pattern, then we can turn it or flip it over and it still looks the same. The vertices have then swapped places, but the edges still connect the same places as before. In the Frucht graph on the right every vertex also has degree $3$, but there is no way to swap any of its vertices without changing the edges. So no matter how we move them, we never get a drawing that is symmetric.

In a $k$-regular graph every vertex adds exactly $k$ to the sum of the degrees, so the sum is just $k|V|$. If we put this into the handshaking lemma we get

$$
k|V| = 2|E| \qquad \text{and therefore} \qquad |E| = \frac{k|V|}{2}
$$

So we don't have to count the edges of the Petersen graph. It has $10$ vertices with degree $3$, so there must be $\frac{3 \cdot 10}{2} = 15$ of them.

But is there a $k$-regular graph for every $k$ and every number of vertices? The answer is no, but there is a simple rule that tells us when there is one:

:::theorem Existence of regular graphs
There is a $k$-regular graph with $|V| \geq 1$ vertices if and only if $k < |V|$ and $k|V|$ is even.
:::

The first condition is needed because we don't allow multiple edges or self-loops. A vertex can then have at most one edge to each of the other $|V| - 1$ vertices, so its degree is always smaller than $|V|$.

The second condition follows from the formula above. The right side of $k|V| = 2|E|$ is a multiple of $2$, so $k|V|$ has to be even. But when is the product of two numbers even? Let's write the numbers in the same way as before. If one of them is even, so $2x$, and we multiply it by any other number $y$, then we get

$$
2x \cdot y = 2(xy)
$$

which is again a multiple of $2$. So the result is even as soon as one of the two numbers is even. If both of them are odd, then we get

$$
(2x + 1)(2y + 1) = 4xy + 2x + 2y + 1 = 2(2xy + x + y) + 1
$$

which is one more than an even number and therefore odd. This means that $k$ and $|V|$ can not both be odd:

- If $k$ is odd, then the number of vertices has to be even. We also know this from the section before, because in this case all the vertices have an odd degree. So for example there is no 3-regular graph with $5$ vertices, because it would need $\frac{3 \cdot 5}{2} = 7.5$ edges.
- If $k$ is even, then the number of vertices can be even or odd. So for example a ring is always 2-regular, no matter how many vertices it has.

Now we know that both conditions are needed, but are they also enough? If at least one of the two is even and $k < |V|$, then there is always such a graph, because we can just build it. We put the vertices on a circle and connect each one to its $k/2$ nearest vertices on each side. If $k$ is odd, then we connect it to the $(k-1)/2$ nearest vertices on each side and also to the vertex directly opposite, which always exists because $|V|$ is then even. This is exactly how the graphs in the first figure were made.

## Directed graphs

So far an edge between two people meant that they are friends. For friendships we would hope that if person $A$ thinks of person $B$ as a friend then person $B$ feels the same way. So it doesn't matter if we say that $A$ is friends with $B$ or that $B$ is friends with $A$, as it is the same friendship and therefore the same edge. We can read the edge from both sides, so it does not have a direction. This is called an **undirected graph**.

However, this is not the case for every relationship. Let's say we keep the same people, but now we want to know who liked whose posts. If person $A$ liked a post of person $B$, then person $B$ has not necessarily liked a post of person $A$. If we just drew a line between the two, then we would no longer know which of them liked the other one's post. So here we need edges that have a direction, which we draw as an arrow from $A$ to $B$. More formally:

:::definition Directed graph
A directed graph is a pair $G = (V, E)$ where $V$ is again a set of vertices and $E$ is a set of ordered pairs $(a, b)$ of vertices, called arcs, arrows or directed edges.
:::

[[sets#cartesian-product|Ordered pairs]] are used here because, unlike for undirected graphs, the direction of an edge is important. So $(a, b)$ is not the same edge as $(b, a)$, whereas for an undirected graph $\{a, b\}$ and $\{b, a\}$ are the same edge. This matches the common mathematical definition of tuples and sets, because the order matters in a tuple but not in a set.

:::example Likes in a social network
Let us imagine a directed graph where the vertices are the same as in the previous example but the edges signify if a person has liked another person's post on social media. We then get:

- $E = \{(\text{Bob},\text{Alice}),\allowbreak (\text{Bob},\text{Michael}),\allowbreak (\text{Alice},\text{Urs}),\allowbreak (\text{Alice},\text{Karen}),\allowbreak (\text{Karen},\text{Alice})\}$

![The same six people with directed arcs: Bob to Alice and to Michael, Alice to Urs, and a two-headed arc between Alice and Karen where each has liked the other.](../../../assets/graphs/directed-likes.webp)

Notice that Alice and Karen have both liked a post of the other one. These are two different edges, $(\text{Alice}, \text{Karen})$ and $(\text{Karen}, \text{Alice})$, even if we draw them as one line with two arrowheads.
:::

Because the two vertices of a directed edge $(a, b)$ have different roles, they also have different names. The first vertex $a$, so where the edge starts, is called the **tail**, initial vertex or direct predecessor of $b$. The second vertex $b$, so where the arrowhead is, is called the **head**, terminal vertex or direct successor of $a$. The words **predecessor** and **successor** are easy to remember if we think of a family.

:::example An ancestor tree
In an ancestor tree the vertices are a person and their ancestors, and there is an edge from each parent to their child. Here the direction is important as well, because if Maria is the mother of Alice, then Alice can not be the mother of Maria.

![The ancestor tree of Alice with the parents Maria and Peter and the four grandparents. For the purple edge e, Maria is the tail and Alice is the head.|640](../../../assets/graphs/ancestor-tree.webp)

Maria came before Alice, so Maria is a direct predecessor of Alice and Alice is the direct successor of Maria. Rosa also came before Alice, but is not a direct predecessor because there is no edge between the two. We first have to go over Maria.

As the name already says, this graph is also a [[walks-paths-cycles#trees-and-forests|tree]], which is a special type of graph that we will come back to.
:::

Another well-known directed graph is the web. The vertices are the web pages, and there is an edge from one page to another if it links to it. This is the graph that made Google famous. Its founders Larry Page and Sergey Brin came up with [[pagerank|PageRank]], which uses the links to find out which pages are important. The idea is that a page is important if other important pages link to it. An important page is then shown higher up in the search results.

:::warning Connectivity in directed graphs is not an equivalence relation
For undirected graphs we have seen that we get an equivalence relation if we say that two vertices are related if there is a path between them. Is this still true if the edges have a direction? A path then has to follow the direction of the edges. So let's write $a \sim b$ for "there is a path from $a$ to $b$" and go through the three conditions again:

- **Reflexive:** $a \sim a$ holds for the same reason as before, because to get from $a$ to $a$ we don't have to go anywhere.
- **Symmetric:** $a \sim b \implies b \sim a$ does not hold anymore, because we can't walk the same path backwards. In the example with the likes there is a path from Bob over Alice to Karen, but there is no path from Karen to Bob, because nobody has liked a post of Bob.
- **Transitive:** $a \sim b \land b \sim c \implies a \sim c$ still holds, because we can first go from $a$ to $b$ and from there on to $c$. All the edges are then still followed in the right direction.

So the only thing that is missing is the symmetry. We can fix this by asking for both directions, i.e. two vertices are related if there is a path from $a$ to $b$ and also a path from $b$ to $a$. Now all three conditions hold again:

- **Reflexive:** The path without any edges works for both directions.
- **Symmetric:** If we swap $a$ and $b$, then we are still asking for the same two paths.
- **Transitive:** If we can get from $a$ to $b$ and from $b$ to $c$, then we can get from $a$ to $c$. For the way back we go from $c$ to $b$ and then from $b$ to $a$.

The equivalence classes are now called the [[connected-components#strongly-connected-components|strongly connected components]]. In the example with the likes only Alice and Karen can reach each other in both directions, so everyone else is on their own.

The other option is to just ignore the directions. Then we are back to an undirected graph, where we already know that it is an equivalence relation. In this case the equivalence classes are called the [[connected-components#weakly-connected-components|weakly connected components]].

![The equivalence classes for the likes. If we need a path in both directions there are five of them, and if we ignore the directions there are only two.|740](../../../assets/graphs/likes-components.webp)
:::

### In-degree and out-degree

In an undirected graph the degree was just the number of edges at a vertex. In a directed graph some of these edges are coming into the vertex and others are going out of it. So when talking about degrees in a directed graph, we distinguish between the in-degree and the out-degree of a vertex:

- The **in-degree** of a vertex is the number of edges that are pointing to that vertex, so the edges coming into it, denoted as $\deg_{\text{in}}(v)$. In the example with the likes $\deg_{\text{in}}(\text{Alice}) = 2$, because Bob and Karen liked a post of Alice.
- The **out-degree** of a vertex is the number of edges that are pointing away from that vertex, so the edges going out of it, denoted as $\deg_{\text{out}}(v)$. In the same example $\deg_{\text{out}}(\text{Alice}) = 2$, because Alice liked a post of Urs and of Karen.

These two new definitions also lead us to some new types of vertices. Just like we had isolated vertices in the undirected graph, in the directed graph we have sources and sinks. The names come from water. We can imagine that the edges are pipes and that the water can only flow in the direction of the arrows. The water has to come from somewhere, for example from the source of a river, and in the end it disappears somewhere, for example in the sink in your kitchen:

- A **source** is a vertex with an in-degree of $0$, so edges are only "flowing" out of it. In the example with the likes Bob is a source.
- A **sink** is a vertex with an out-degree of $0$, so edges are only "flowing" into it. In the same example Michael and Urs are sinks.

![Water flows through a directed graph. It can only leave the source a and only arrive at the sink f. All the other vertices have edges coming in and going out.|620](../../../assets/graphs/source-and-sink.webp)

In the ancestor tree the four grandparents are the sources, because we don't know their parents, and Alice is the only sink. John has no edges in either direction and is therefore still an isolated vertex. The same idea of water is also used for flow networks, where we want to know how much water can get from a source to a sink.

### The handshaking lemma for directed graphs

What happens to the handshaking lemma if the edges have a direction? In an undirected graph each edge is counted twice in the sum of the degrees, once at each of its two vertices. In a directed graph an edge $(a, b)$ still has two ends, but now we can tell them apart. At $a$ it is going out, so it is counted by the out-degree of $a$, and at $b$ it is coming in, so it is counted by the in-degree of $b$. If we add up all the in-degrees and all the out-degrees, then we still count every edge twice:

$$
\sum_{v \in V} \deg_{\text{in}}(v) + \sum_{v \in V} \deg_{\text{out}}(v) = 2|E|
$$

However, each of the two sums on its own only counts one end of every edge. So each edge is counted exactly once by the in-degrees and exactly once by the out-degrees:

:::theorem Handshaking lemma for directed graphs
For every directed graph $G = (V, E)$ it holds that
$$
\sum_{v \in V} \deg_{\text{in}}(v) = \sum_{v \in V} \deg_{\text{out}}(v) = |E|
$$
:::

So in the example with the likes, if we go through the people in the same order as before, the in-degrees are $0 + 2 + 1 + 1 + 1 + 0 = 5$ and the out-degrees are $2 + 2 + 0 + 0 + 1 + 0 = 5$, and there are $5$ edges.

## Weighted graphs

Often it is not enough to know that two vertices are connected. We might also want to add some sort of value or additional information to an edge/connection. For example, if the vertices represent cities, we might want to know how far apart two vertices are or how much connecting them would cost. For this we can give each edge a **weight**, i.e. a number associated with it.

:::definition Weighted graph
A weighted graph is a triple $G = (V, E, w)$ where $V$ and $E$ are the vertices and the edges of a directed or undirected graph, and $w: E \to \mathbb{R}$ is a function that maps each edge to its weight.
:::

:::example Flights between cities
Let's leave our social network for a moment and look at an airline. Each city is a vertex and each edge is a flight between two cities. The weight is the distance in kilometres between them, so for example $w(\{\text{London}, \text{Paris}\}) = 343$.

![Six cities and the flights between them. Each edge is labelled by the distance between its two cities in kilometres.|620](../../../assets/graphs/weighted-cities.webp)

This is a completely different network, but we can find everything we have seen so far in it again:

- The graph is undirected, because the airline flies in both directions and the distance is the same both ways.
- The order of the graph is $6$ and there are $8$ edges. Paris has the highest degree with $\deg(\text{Paris}) = 4$, and there are no isolated vertices.
- The sum of the degrees is $2 + 4 + 3 + 3 + 2 + 2 = 16$ for London, Paris, Berlin, Zurich, Madrid and Rome. This is twice the number of edges, just like the handshaking lemma says.
- Berlin and Zurich are the only cities with an odd degree, so the number of them is even.

If we used the price of a ticket as the weight instead, then flying from London to Paris could cost more than flying back. We would then need a directed graph.
:::

The previous graphs were unweighted graphs, but we can easily think of them as being a weighted graph where all the weights are $1$.

## Complete graphs and density

What happens if everyone in our social network is friends with everyone else? Then there is no edge left that we could add. A **complete graph** is a graph where each vertex is connected to every other vertex. In other words, a complete graph contains all possible edges, which is why it is also commonly called a fully connected graph. A complete graph with $n$ vertices is denoted as $K_n$. For example, the graph below is a complete graph with $5$ vertices, $K_5$.

![The complete graph on five vertices, with all ten possible edges drawn, labelled K five.](../../../assets/graphs/complete-graph.webp)

You might be wondering if a graph that contains all possible edges shouldn't also have a self-loop at every vertex. This is not the case, because we said in the beginning that we don't allow self-loops, so they are not one of the possible edges. This is also why we said that each vertex is connected to every *other* vertex. If we did allow self-loops, then there would be one additional edge for each vertex, so $K_5$ would have $5$ more edges.

If we just say complete graph, then we mean an undirected and unweighted graph like this one. However, the idea also works for the other types of graphs. In a complete directed graph there is an edge in both directions between any two vertices. A complete graph can also have weights, for example if we want to store the distance between any two cities. This is the graph that we have in the [[traveling-salesman|traveling salesman problem]].

Complete graphs are important because they are an extreme case. Every other graph with $n$ vertices is just $K_n$ with some of the edges removed. So if we want to know how slow an algorithm can get when there are a lot of edges, or if a graph has many or few edges, then we compare it to the complete graph.

But how many edges does a complete graph have? The idea is that we start at one vertex and connect it to all the other $n-1$ vertices. Then we move to the next vertex and connect it to all the other remaining $n-2$ vertices, and so on until we have connected all the vertices:

$$
(n-1) + (n-2) + \cdots + 1 = \sum_{i=1}^{n-1} i = \frac{n(n-1)}{2} = \frac{|V|(|V|-1)}{2}
$$

So for $K_5$ we get $4 + 3 + 2 + 1 = 10$ edges. This sum is called the [[series#arithmetic-series|Gaussian sum]]. It is named after Carl Friedrich Gauss, who is said to have found the formula as a child when the class had to add up all the numbers from $1$ to $100$. The trick is to add the first and the last number, then the second and the second to last, and so on. Each of these pairs gives $101$ and there are $50$ of them, so the result is $50 \cdot 101 = 5050$. The same sum appears in many other places, for example when we count the comparisons of [[elementary-sorts|bubble sort]].

Another way to see this is that for each edge we choose $2$ of the $n$ vertices, so there are $\binom{n}{2}$ possible edges, which is a [[binomial-coefficient|binomial coefficient]].

### Graph density

The number of edges in a complete graph is also the maximum number of edges that any graph with $n$ vertices can have. We can see this with the handshaking lemma. Because we don't allow multiple edges or self-loops, a vertex can have at most $|V| - 1$ neighbours, one for each of the other vertices. So the sum of all the degrees is at most $|V|(|V| - 1)$, and we know that this sum is twice the number of edges:

$$
\begin{aligned}
2|E| = \sum_{v \in V} \deg(v) &\leq |V|(|V|-1) \\
\implies |E| &\leq \frac{|V|(|V|-1)}{2}
\end{aligned}
$$

This is true for any graph, but only in the complete graph does every vertex really have $|V| - 1$ neighbours.

Now that we know the maximum number of edges a graph can have, we can define the **density** of a graph. The density is the ratio of the number of edges to the number of possible edges. So in other words, how densely connected the graph is or how close it is to being a complete graph. As the density is a ratio, it is always between $0$ and $1$.

In an undirected graph we have seen that there are $\frac{|V|(|V|-1)}{2}$ possible edges. So the density of an undirected graph is defined as:

$$
D = \frac{|E|}{\frac{|V|(|V|-1)}{2}} = \frac{2|E|}{|V|(|V|-1)}
$$

In a directed graph there are $|V|(|V|-1)$ possible edges, because each vertex can have an edge to every other vertex except itself. So the density of a directed graph is:

$$
D = \frac{|E|}{|V|(|V|-1)}
$$

![The effect of adding edges to a graph on its density. The purple edges are the ones that are new in each step.|720](../../../assets/graphs/density.webp)

Notice that $\frac{2|E|}{|V|}$ in the formula for the undirected graph is the average degree. So the density is also the average degree divided by $|V| - 1$, which is the highest possible degree. For our social network this gives $1.33 / 5 \approx 0.27$, so on average everyone is friends with $27\%$ of the others.

### Sparse and dense graphs

If a graph only has a few of the possible edges, so a density close to $0$, then we call it a **sparse** graph. If it has most of the possible edges, so a density close to $1$, then we call it a **dense** graph. There is no exact value where a graph stops being sparse and starts being dense. It is more about what happens when the graph gets bigger. In a sparse graph the number of edges grows about as fast as the number of vertices, so $|E| \in O(|V|)$, whereas in a dense graph it grows as fast as in the complete graph, so $|E| \in \Theta(|V|^2)$.

Most graphs in the real world are sparse. For example in a social network with millions of people, each person is only friends with a few hundred of them. If there are a million people with $200$ friends on average, then the density is only $200 / 999999 \approx 0.0002$. If another million people join, then everyone still has about $200$ friends, so the density gets even smaller. An example of a dense graph is a football league. By the end of the season every team has played against every other team, so if the edges are the games we even get a complete graph.

This is an important property to know, because it can help us choose the right data structure to store the graph and the right algorithms to process it.

## Grids, chessboards and hypercubes

Some graphs have such a regular structure that we can say a lot about them with just the things we have seen so far. They also appear in places where we wouldn't necessarily expect a graph.

### Grid graphs

Imagine a sheet of squared paper. In a **grid graph** each square is a vertex, and it is connected to the squares directly above, below, to the left and to the right of it. So a vertex in the middle has degree $4$, a vertex at the border has degree $3$ and a vertex in a corner has degree $2$. This means that no matter how big the grid gets, no vertex ever has more than $4$ neighbours, so grid graphs are sparse.

We can also count the edges. If the grid has $m$ rows and $n$ columns, then each row has $n - 1$ edges from left to right and each column has $m - 1$ edges from top to bottom. In total these are $m(n-1) + n(m-1)$ edges.

A maze or the map of a video game is often stored as a grid graph where the walls are missing. To find the way out we can then use a [[breadth-first-search|breadth first search]] (BFS). If we already know where the exit is, then the A\* algorithm (pronounced "A star") is usually faster, because it searches towards the exit instead of equally in all directions.

:::example An image is also a graph
An image is a grid of pixels, so we can also think of it as a grid graph where each pixel is connected to its neighbouring pixels. But why would we want to do this? If we only keep the edges between pixels that have the same colour, then the image falls apart into its different areas.

![An image of a heart, its pixels as a grid graph, and the same graph with only the edges between pixels of the same colour. The heart and the background are then no longer connected.|740](../../../assets/graphs/image-as-graph.webp)

This is what the paint bucket in a drawing program does. We click on a pixel and the program follows the edges to colour everything that it can reach. However, in a photo two neighbouring pixels almost never have exactly the same colour, so there it is a bit more difficult to separate an object from the background.
:::

:::example The moves of a knight
The squares of a chessboard are also a grid, but the edges don't have to be between neighbouring squares. Instead we can connect two squares if a knight can move from one to the other. A knight always moves two squares in one direction and then one square to the side.

![All the moves of a knight as a graph, and the degree of each square. From the purple square the knight has 8 moves, but from the orange corner only 2.|700](../../../assets/graphs/knight-moves.webp)

The degree of a square is the number of moves that the knight has from there. This is why it is better to have a knight in the middle of the board than in a corner. But how many edges does this graph have? Counting all the lines would take a while, but adding up the degrees is easy. There are $4$ squares with degree $2$, $8$ with degree $3$, $20$ with degree $4$, $16$ with degree $6$ and $16$ with degree $8$:

$$
4 \cdot 2 + 8 \cdot 3 + 20 \cdot 4 + 16 \cdot 6 + 16 \cdot 8 = 336
$$

With the handshaking lemma there must then be $336 / 2 = 168$ edges.

We can also notice that a knight always lands on a square of the other colour. So it always needs an even number of moves to get back to where it started. A graph where we can split the vertices into two groups, so that every edge goes from one group to the other, is called a [[bipartite-graphs|bipartite graph]]. Another famous question is whether the knight can visit every square exactly once. This is indeed possible, and in graph theory it is called a [[hamiltonian-graphs|Hamiltonian path]].
:::

### Hypercubes

Let's start with a single vertex. If we make a copy of it and connect the two, we get a line. If we make a copy of the line and connect each vertex with its copy, we get a square. If we do the same with the square, we get a cube. But what happens if we do it once more? We would get a cube with four dimensions, which is rather hard to imagine. As a graph however this isn't a problem, because it is still just vertices and edges. These graphs are called **hypercubes**.

![The first four hypercubes. Each one is two copies of the one before, and the purple edges connect each vertex with its copy.|740](../../../assets/graphs/hypercubes.webp)

The cube with four dimensions is also called a **tesseract**, and there is another famous way of drawing it. Instead of putting the copy next to the cube, we make it smaller and put it inside of the cube. The purple edges then go from each corner of the outer cube to the same corner of the inner cube. This is still the same graph, because we have only moved the vertices.

![Two drawings of the four-dimensional hypercube. The orange cube is the copy of the grey one, and the purple edges connect each vertex with its copy.|700](../../../assets/graphs/tesseract.webp)

In four dimensions both cubes have the same size. The inner one only looks smaller because it is further away. We have already seen the same thing with the cube in the section on regular graphs, where the back of the cube is the small square inside of the front.

There is also a nice way of naming the vertices. Each time we make a copy, we write a $0$ in front of the old names and a $1$ in front of the names of the copies. A vertex and its copy then only differ in this one bit. More formally:

:::definition Hypercube
The $d$-dimensional hypercube $Q_d$ is the graph with the vertices $V = \{0, 1\}^d$, so all the binary strings of length $d$, where two vertices are connected by an edge if they differ in exactly one bit.
:::

The number of vertices doubles in each step, so $Q_d$ has $2^d$ vertices. Each vertex has $d$ bits and we get to a neighbour by flipping one of them, so every vertex has degree $d$. This means that $Q_d$ is a $d$-regular graph, and we already know how many edges these have:

$$
|E| = \frac{d \cdot 2^d}{2} = d \cdot 2^{d-1}
$$

So the cube has $3 \cdot 2^2 = 12$ edges and the four-dimensional one has $4 \cdot 2^3 = 32$ edges.

What makes hypercubes interesting is that they are very sparse, but everything is still close together. To get from one vertex to another we just flip the bits that are different, one after the other. This never takes more than $d$ steps. So for example $Q_{20}$ has more than a million vertices, and even though each of them only has $20$ neighbours, we can get from any vertex to any other in at most $20$ steps.

:::example Flipping bits
In the cube $Q_3$ every vertex has three bits, so there are three ways of flipping one of them. If we start at $010$ and flip the first bit we get $110$, if we flip the second bit we get $000$, and if we flip the third bit we get $011$. These are exactly the three neighbours of $010$.

![The three neighbours of a vertex of the cube, and a path between two opposite corners. The bit that was flipped in each step is orange.|700](../../../assets/graphs/flipping-bits.webp)

To get from $001$ to $110$ we have to flip all three bits, so we need three steps. In more dimensions this works in exactly the same way. For example, let's say we want to get from $0110$ to $1011$ in $Q_4$. If we compare the two, then the first, the second and the fourth bit are different, so we flip these three one after the other:

$$
0110 \to 1110 \to 1010 \to 1011
$$

The third bit is already correct, so we don't touch it. There is no shorter way, because every step only changes one bit. So the length of a shortest path between two vertices is always the number of bits that are different, which is also called the **Hamming distance**. The order in which we flip the bits doesn't matter, so here there are $3 \cdot 2 \cdot 1 = 6$ different shortest paths.
:::

## Storing a graph

Because I am a computer scientist I don't just care about using graphs but also about how to store them. There are multiple ways of storing graphs. Depending on the type of graph and what we want to do with it, a certain storage method might be preferred, as it might be more efficient in terms of memory or time. What makes a big difference here is the density from before. In a dense graph most of the possible edges exist, so we could just as well reserve some memory for every possible edge. In a sparse graph this would be a waste, because most of the possible edges do not exist.

In the following we define for readability purposes $n = |V|$ as the number of vertices and $m = |E|$ as the number of edges.

### Adjacency matrix

An **adjacency matrix** is the most simple way of storing graphs. If we have a graph with $n$ vertices, we number the vertices from $1$ to $n$ and create a matrix $\mathbf{A}$ with dimensions of $n \times n$. So every vertex has its own row and its own column. As the name suggests this matrix stores the adjacency of the vertices, i.e. whether there is an edge between vertices. We write $A_{ij}$ for the element in row $i$ and column $j$. In an unweighted graph we store a $1$ if there is an edge between the two vertices $i$ and $j$ and a $0$ if there isn't:

$$
A_{ij} = \begin{cases} 1 & \text{if } \{i, j\} \in E \\ 0 & \text{otherwise} \end{cases}
$$

![An undirected graph and its adjacency matrix. The purple edge between 2 and 4 is stored in row 2 and in row 4.|660](../../../assets/graphs/adjacency-matrix.webp)

So in the example above $A_{24} = 1$ because there is an edge between the vertices $2$ and $4$, and $A_{14} = 0$ because there is no edge between $1$ and $4$. There are also a few other things that we can see in the matrix:

- Row $i$ shows us all the neighbours of the vertex $i$. If we add up the row, then we get its degree, so $\sum_{j=1}^{n} A_{ij} = \deg(i)$. For example, row $2$ contains three ones, so $\deg(2) = 3$.
- On the diagonal are the elements $A_{ii}$, which say if there is an edge from a vertex to itself, i.e. a self-loop. Because we don't allow self-loops, the diagonal is always $0$.
- If the graph is undirected, then the matrix is symmetric along the diagonal. The edge $\{i, j\}$ is the same as the edge $\{j, i\}$, so $A_{ij} = A_{ji}$ for all $i$ and $j$. In other words, the matrix is equal to its [[matrices#the-transpose|transpose]], $\mathbf{A} = \mathbf{A}^\top$.

Because of this symmetry each edge is stored twice. We could therefore get away with only storing the upper or lower triangle of the matrix, which would halve the memory usage. However, this would make the code more complicated so it's usually not worth it.

If the graph is directed, then the row is the vertex where the edge starts and the column is the vertex where it ends. So for an edge $(i, j)$ we only set $A_{ij}$ and not $A_{ji}$, and $\mathbf{A} = \mathbf{A}^\top$ is no longer guaranteed. Adding up row $i$ now gives us the out-degree of $i$, and adding up column $i$ gives us the in-degree.

If the graph is weighted, then we can store the weights in the matrix instead of just a $1$. In the example below there is an edge from $5$ to $4$ with the weight $10$, so $A_{54} = 10$. There is no edge back from $4$ to $5$, so $A_{45} = 0$.

![A weighted directed graph and its adjacency matrix. The purple edge from 5 to 4 with the weight 10 is stored in row 5 and column 4.|720](../../../assets/graphs/adjacency-matrix-weighted.webp)

In code this is just a 2D array. The only thing we need to watch out for is that an array starts at index $0$, so we number the vertices from $0$ to $n-1$ instead. If the weights are integer values, then it looks like this:

```java
int[][] A = new int[n][n];

// a directed edge from i to j
A[i][j] = weight;

// for an undirected graph also the other direction
A[j][i] = weight;
```

If the graph is unweighted, we could also use a 2D boolean array, because we only need to know if there is an edge or not. In Java an int uses 32 bits, whereas each value in a boolean array only takes up 8 bits. This means that a boolean array uses 4 times less space than an int array. You might be wondering why it isn't just a single bit, as this would be enough for true or false. The reason is that the smallest piece of memory that a computer can read or write is a byte, so 8 bits. This is the same in other languages, for example for a `char` or a `bool` in C.

If there is no edge between two vertices, we still have to store something in the matrix. A special value that can't be confused with a real weight is called a **sentinel value**. There are multiple options for this:

- The simplest way is to set the value to $0$, which it already is at initialization. However, this only works if an edge can not have the weight $0$.
- Another common approach is to set the value to `Integer.MAX_VALUE`, so we think of the two vertices as being infinitely far apart. This is useful when we look for shortest paths, because an edge that doesn't exist is then never the shortest option. If we are looking for the largest weight instead, then for the same reason we use negative infinity, so `Integer.MIN_VALUE`. With both of them we need to be careful, because adding something to these values can cause an overflow, and the longest possible distance then suddenly becomes a negative one.
- The last possibility is to use a `null` value. This is only possible with an object array, so `Integer[][]` instead of `int[][]`, which uses a lot more memory.

The biggest problem with storing graphs with an adjacency matrix is that it always uses $O(n^2)$ memory, no matter how many edges there are. What makes this worse is that a lot of the space is wasted, as in most cases the graph is sparse. Let's take the social network from before with a million people and $200$ friends each. The matrix has $10^{12}$ entries, but only $200$ million of them are a $1$. The other $99.98\%$ are just there to tell us that two people are not friends. With an int array this would use $4$ terabytes of memory, whereas the numbers of all the friends would fit into less than one gigabyte. And the more people join the network, the emptier the matrix gets:

![The adjacency matrices of three networks where everyone has 4 friends on average. Only the purple entries are a 1. If there are 3 times as many people, then 3 times as many entries are used, but the matrix is 9 times as big.|720](../../../assets/graphs/sparse-matrices.webp)

So an adjacency matrix is a good choice for a small or a dense graph. However, very rarely do we need to store a complete graph.

:::info Using only a single bit per entry
We said that a single bit would be enough to store whether there is an edge. We can't have an array of bits, but we can put $64$ entries of a row into one `long`. The entry for column `j` is then in the `long` with the index `j / 64`, and there it is the bit at position `j % 64`. With `1L << (j % 64)` we shift a $1$ to this position, so that we get a number where only this bit is set. With `|` we can then set the bit and with `&` we can check it:

```java
long[][] A = new long[n][(n + 63) / 64];

void addEdge(int i, int j) {
    A[i][j / 64] |= 1L << (j % 64);
    A[j][i / 64] |= 1L << (i % 64);
}

boolean hasEdge(int i, int j) {
    return (A[i][j / 64] & (1L << (j % 64))) != 0;
}
```

This uses 8 times less memory than the boolean array and 32 times less than the int array. It can also be a lot faster, because we can now work with $64$ entries at once. For example, if we want to know how many friends two people have in common, then we combine their two rows with `&`. Only the bits that are set in both rows are left, and we just need to count them:

```java
int commonNeighbours(int i, int j) {
    int count = 0;
    for (int k = 0; k < A[i].length; k++) {
        count += Long.bitCount(A[i][k] & A[j][k]);
    }
    return count;
}
```

However, the memory still grows with $O(n^2)$. For the million people we would still need $125$ gigabytes, so this doesn't solve the problem with sparse graphs.
:::

### Edge list

If most of the possible edges don't exist, then why not just store the ones that do? This is another simple but less common way of storing graphs, where we just store a list of the edges. The edges could have the following structure:

```java
class Edge {
    int from, to, weight;
}
```

If it is an unweighted graph the weight can just be omitted, and if it is an undirected graph you can either have two entries for each edge or handle `from` and `to` the same way when processing the edges.

The advantage of this solution is that it only uses $O(m)$ memory. The disadvantage is that the edges are not sorted by their vertices in any way. So if we want to know something about a single vertex, then we have to go through the entire list. For example, to get the degree of a vertex we need to look at all $m$ edges and count the ones that are incident to it:

```java
int degree(List<Edge> edges, int v) {
    int degree = 0;
    for (Edge edge : edges) {
        if (edge.from == v || edge.to == v) degree++;
    }
    return degree;
}
```

In the social network with a million people we would have to look at $100$ million friendships, just to find the $200$ friends of one person. The same is true if we want to find the neighbours of a vertex or check if there is an edge between two vertices. This makes an edge list a bad choice for algorithms that move through the graph from neighbour to neighbour.

Another problem is that the list only contains the vertices that have an edge. If we stored our small friendship graph like this, then John would not appear anywhere and we would think that there are only five people. This can be solved by just adding another list containing all the vertices. This solution is then very similar to the formal definition of a graph $G = (V, E)$, and we have a memory usage of $O(n + m)$.

An edge list is a good choice if an algorithm just goes through all the edges and doesn't need to know the neighbours of a vertex. An example of this is [[minimum-spanning-trees#kruskals-algorithm|Kruskal's algorithm]] for finding a minimum spanning tree.

### Adjacency lists

With **adjacency lists** we store for each vertex a list of its neighbours. So we have an array with one entry for each vertex, and each entry is a list, because not every vertex has the same number of neighbours. If the graph is undirected, then each edge is stored in the lists of both of its vertices. If the graph is weighted, we also store the weight next to the neighbour.

![The same graph stored as an edge list and as adjacency lists. The purple edge is stored once in the edge list, but in the adjacency lists of both of its vertices.|740](../../../assets/graphs/edge-list-and-adjacency-lists.webp)

This structure uses, just like the edge list with the additional list of vertices, $O(n + m)$ memory. The big advantage however is that we can go through all the neighbours of a vertex $v$ in $O(\deg(v))$, because the list only contains the actual neighbours. With an adjacency matrix we have to check the entire row, so $O(n)$. This is why BFS and [[depth-first-search|DFS]] have a time complexity of $O(n + m)$ with adjacency lists but $O(n^2)$ with an adjacency matrix.

For a sparse graph this makes a big difference, because $m$ is a lot smaller than $n^2$. For a dense graph however $m$ is about as big as $n^2$, so there the adjacency lists don't save us anything.

The one thing that the adjacency matrix is better at is checking whether there is an edge between two vertices $a$ and $b$. In the matrix we can look this up in $O(1)$, whereas with adjacency lists we have to go through the neighbours of $a$. In summary:

| | Adjacency matrix | Edge list | Adjacency list |
| --- | --- | --- | --- |
| Space | $O(n^2)$ | $O(n + m)$ | $O(n + m)$ |
| Is $\{a,b\}$ an edge? | $O(1)$ | $O(m)$ | $O(\deg(a))$ |
| Iterate neighbours of $a$ | $O(n)$ | $O(m)$ | $O(\deg(a))$ |
| Iterate all edges | $O(n^2)$ | $O(m)$ | $O(n + m)$ |
| Add an edge | $O(1)$ | $O(1)$ | $O(1)$ |

There is one thing to watch out for when implementing adjacency lists. When adding an edge we might want to first check with `contains` whether the neighbour is already in the list, so that we don't add the same edge twice. However, `contains` goes through the entire list, so adding an edge to $v$ then takes $O(\deg(v))$ instead of $O(1)$. For a vertex with a lot of neighbours this becomes very slow. Instead we can use a set for the neighbours of each vertex, or allow duplicates and remove them at the end of an operation.
