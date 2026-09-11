---
title: Centrality
type: concept
created: 2026-09-10
updated: 2026-09-10
tags: [theory, math, linear-algebra]
status: draft
sources: ["src:ba4eb408bd"]
---

# Centrality

Which vertices of a [[graphs|network]] matter most? **Centrality** measures answer that, and there are many of them because "matters most" means different things: the best-connected vertex, the one nearest everything, the one every route passes through, and the one whose neighbours are themselves important are four different vertices in general.

In a communication network these are also called **actor centrality** measures, since a central actor can steer the flow of information. In infrastructure they identify the components whose failure takes everything down.

## Degree centrality

The simplest measure is the [[graphs|degree]] itself: how many neighbours a vertex has. On a directed graph, in-degree and out-degree measure different things and the choice depends on the question.

It is a **local** measure, computed from a vertex's immediate surroundings, which makes it cheap and also blind. Normalizing by the largest possible degree, $n-1$, puts it on $[0,1]$, though in practice the raw count is usually more informative.

Degree misses the vertex that matters most in one very common situation:

![Two dense clusters joined by a single vertex, which has low degree but is the only route between them, so degree centrality ranks it below the cluster hubs.](../../../assets/centrality/degree-misses-the-broker.png)

The two hubs have the highest degree, and yet the low-degree vertex between them is the one that would sever the network if removed. It occupies a **brokerage** position, and is called a broker or gatekeeper.

## Closeness centrality

Closeness asks how near a vertex is to everything else, making it a **global** measure and correspondingly more expensive: it needs all shortest-path distances.

> A vertex is central if it is **close** to all other vertices.

The version used here sums the reciprocals of the distances:

$$
C_{\text{closeness}}(v) = \sum_{u \in V \setminus \{v\}} \frac{1}{d(v,u)}
$$

where $d(v,u)$ is the [[shortest-path|shortest-path]] length. Dividing by $n-1$ normalizes it.

Because closeness is global, a vertex with a single edge can still score well, provided that edge lands somewhere well positioned. Degree cannot see this at all.

:::info This is harmonic centrality, and the distinction matters
The formula above is not the one Wikipedia and networkx call closeness centrality. Theirs inverts the **sum** rather than summing the **inverses**:

$$
C_{\text{closeness}}(v) = \frac{1}{\sum_{u} d(v,u)},
\qquad
\text{normalized: } \frac{n-1}{\sum_{u} d(v,u)}
$$

They are genuinely different measures, and the one used here has a name of its own: **harmonic centrality**.

The reason to prefer it is disconnection. If any vertex is unreachable from $v$ then $d(v,u) = \infty$, the sum diverges, and the standard closeness of $v$ collapses to $0$ no matter how well placed $v$ is among the vertices it can reach. Harmonic centrality handles this without special cases, because $1/\infty = 0$ simply contributes nothing to the sum. On a disconnected graph, harmonic centrality is the one that still says something.
:::

:::example Working one out
For a vertex at distance $1$ from one other vertex, distance $2$ from two of them and distance $3$ from four, in a graph of $8$ vertices:

$$
1 + \tfrac{1}{2} + \tfrac{1}{2} + \tfrac{1}{3} + \tfrac{1}{3} + \tfrac{1}{3} + \tfrac{1}{3} = \tfrac{10}{3}
$$

and normalizing by $n - 1 = 7$,

$$
\tfrac{10}{3} \cdot \tfrac{1}{7} = \tfrac{10}{21} \approx 0.476
$$
:::

## Betweenness centrality

Betweenness is built for exactly the broker the degree measure missed.

> A vertex is central if many shortest paths run **through** it.

$$
C_{\text{betweenness}}(v) = \sum_{u \neq v \neq w} \frac{\sigma_{uw}(v)}{\sigma_{uw}}
$$

where $\sigma_{uw}$ counts the shortest paths from $u$ to $w$ and $\sigma_{uw}(v)$ counts those among them passing through $v$. The fraction rather than a raw count matters: where several shortest paths tie, each carries only its share of the credit, so a vertex on one of three equally short routes gets $\tfrac13$.

Computing it means running a [[breadth-first-search|BFS]] from every vertex, accumulating, for each pair, how many shortest paths there are and how many use each intermediate vertex. Normalization divides by the number of pairs the vertex could have sat between: $\frac{(n-1)(n-2)}{2}$ undirected, or $(n-1)(n-2)$ directed, where order matters.

![The same network scored by degree, closeness and betweenness, with the top-ranked vertex under each measure marked, showing that the three disagree.](../../../assets/centrality/measures-compared.png)

:::note Not yet written up
The source sketches the accumulation procedure informally, marking it with a note to make it algorithmic. The standard algorithm is Brandes'. It is left open here rather than filled in.
:::

## Eigenvector centrality

The three measures so far treat all neighbours alike. The last one does not.

> A vertex is important if its **neighbours** are important.

The definition is circular, and that is the point: it resolves into an eigenvector problem. Let $\mathbf{A}$ be the [[graphs|adjacency matrix]] and ask for a score vector proportional to the sum of its neighbours' scores, which is exactly

$$
\mathbf{A}\mathbf{v} = \lambda \mathbf{v}
$$

An **eigenvector** is a vector a matrix only rescales rather than redirects, and $\lambda$ is the factor. The **eigenvector centrality** is the eigenvector belonging to the largest, or dominant, eigenvalue, normalized to unit length.

![The adjacency matrix of a small undirected graph, symmetric about the diagonal.](../../../assets/centrality/eigen-adjacency.png)

![The starting vector for the iteration, holding each vertex's degree.](../../../assets/centrality/eigen-initial-vector.png)

### Power iteration

The dominant eigenvector is normally found by **power iteration** rather than by solving the characteristic equation. Start with any non-zero vector and repeatedly multiply by $\mathbf{A}$, renormalizing each time:

$$
\mathbf{b}_{i+1} = \frac{\mathbf{A}\mathbf{b}_i}{\lVert \mathbf{A}\mathbf{b}_i \rVert_2}
$$

Each multiplication replaces every score with the sum of its neighbours' scores, so importance propagates one edge further per step, and the components along smaller eigenvalues shrink relative to the dominant one until only it survives. Stop when consecutive vectors differ by less than a tolerance.

Starting from the degrees is natural, since degree is a first guess at importance, but the starting point does not matter: any non-zero vector converges to the same eigenvector. That independence is what justifies calling the result the network's underlying importance rather than an artefact of the seed.

Two variants of this same eigenvector idea carry the measure onto directed graphs. **Katz centrality** adds a damping factor over path lengths; **PageRank** normalizes each vertex's contribution by its out-degree, so that a vertex splits its importance among the vertices it points at rather than handing each a full copy.

:::note Not yet written up
The source leaves **Katz centrality** as an empty heading and marks **PageRank** with "do this". Katz is still left open. PageRank is now written up on [[pagerank]], from a different source.
:::

## Prestige

On a **directed** graph, incoming and outgoing edges mean different things, and **prestige** measures reputation specifically: a celebrity has many followers and follows few.

**Popularity** is the simplest, being just the in-degree.

**Proximity prestige** counts indirect routes too, discounting longer ones. Writing $I$ for the set of vertices that can reach $v$ at all:

$$
C_{\text{prox}}(v) = \frac{\;|I| / (n-1)\;}{\;\left(\sum_{i \in I} d(i,v)\right) / |I|\;}
$$

which is the fraction of the graph that can reach $v$, divided by the average distance from those that can. Both halves matter: being reachable by everyone is worth little if everyone is far away, and being very close to two vertices is worth little if the rest cannot reach you.

:::example Three vertices of one graph
![The input graph for the proximity prestige calculation, with its directed edges.](../../../assets/centrality/prestige-input.png)

$$
\begin{align*}
C_{\text{prox}}(2) &= \frac{1/7}{1/1} \approx 0.14 \\
C_{\text{prox}}(4) &= \frac{2/7}{2/2} \approx 0.29 \\
C_{\text{prox}}(6) &= \frac{7/7}{10/7} = 0.7
\end{align*}
$$

Vertex $6$ is reachable from all seven others at an average distance of $10/7$, which is why it scores highest; vertex $2$ is reachable from only one.

![The resulting proximity prestige of each vertex.](../../../assets/centrality/prestige-output.png)
:::

## Group centrality

The same questions can be asked of a **set** of vertices rather than one.

**Degree group centrality** is the fraction of the vertices outside the group that are adjacent to it. For a group of three in a graph of thirteen, with three of the ten outsiders attached, it is $\tfrac{3}{10} = 0.3$.

![A graph with three vertices marked as a group, three of the remaining ten being adjacent to it.](../../../assets/centrality/degree-group.png)

**Closeness group centrality** sums the inverse distance from each outside vertex to its **nearest** group member:

$$
1+1+1+\tfrac12+\tfrac12+\tfrac12+\tfrac12+\tfrac12+\tfrac12+\tfrac13 = 6.333
$$

and dividing by the ten outsiders normalizes it to $0.6333$.

**Betweenness group centrality** is the fraction of shortest paths between outside vertices that pass through the group.

:::example Counting paths through a group
![A seven-vertex graph with C and E marked as the group under inspection.](../../../assets/centrality/betweenness-group.png)

With the group $\{C, E\}$, the shortest paths between the remaining vertices are

- $A \to B$
- $A \to C \to D$, through $C$
- $A \to C \to D \to E \to G$, through $C$ and $E$
- $A \to C \to D \to E \to F$, through $C$ and $E$
- $B \to C \to D$, through $C$
- $B \to C \to D \to E \to F$, through $C$ and $E$
- $B \to C \to D \to E \to G$, through $C$ and $E$
- $D \to E \to G$, through $E$
- $D \to E \to F$, through $E$
- $F \to G$

Eight of the ten pass through the group, giving $\tfrac{8}{10} = 0.8$.
:::

## Network centralization

A last question is about the network as a whole: how **unequal** is it? A network where one vertex holds everything is structurally different from one where every vertex is alike, even at the same size and density.

Freeman's **centralization** measures that spread, comparing the observed inequality against the most unequal graph of the same size:

$$
C(G) = \frac{\sum_{v \in V} \big(C_{\max} - C(v)\big)}{\mathrm{Star}_n}
$$

where $C(\cdot)$ is any vertex centrality measure, $C_{\max} = \max_{v} C(v)$ is the largest value it takes, and $\mathrm{Star}_n$ is the same numerator evaluated on a star graph with $n$ vertices, the most centralized graph there is.

![A six-spoke star beside a six-vertex ring at the same scale, the star's hub accented, illustrating centralization one against centralization zero.](../../../assets/centrality/star-and-ring.webp)

The two extremes explain the scale. On a **star** the numerator equals the denominator by construction, giving $1$. On a **ring** every vertex has the same centrality, so every difference is $0$ and the whole numerator vanishes, giving $0$.

:::warning Definitions differ on whether the maximum is included
Some statements of the formula omit the maximum vertex from the sum, on the grounds that its own difference is $0$ and contributes nothing. That changes nothing in the numerator but can change the denominator, so two sources can report different centralizations for the same graph. Check which convention is in use before comparing numbers.
:::

Substituting a particular centrality measure gives a closed form for the denominator:

- **Degree**: on a star the hub has degree $n-1$ and each of the other $n-1$ vertices has degree $1$, so the sum of differences is $(n-1)(n-2)$. With normalized degree it simplifies to $n-2$.
- **Betweenness**: with normalized betweenness the denominator is $n-1$.
- **Closeness**: the source gives $\frac{n-2}{2}$ for normalized closeness without a derivation, remarking only that it is saving the reader the details. It is recorded here as the source states it and has not been checked.

:::note An open question from the source
The source asks whether the star graph really is the maximally centralized case for **every** centrality measure, and leaves it unanswered. It is left open here.
:::
