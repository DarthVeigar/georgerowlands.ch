---
title: Graph Coloring
type: concept
created: 2026-09-10
updated: 2026-09-10
tags: [theory, math, optimization]
status: draft
sources: ["src:6268d8d96f"]
---

# Graph Coloring

A **colouring** of a [[graphs|graph]] assigns a colour to every vertex so that no two adjacent vertices share one. The **chromatic number** $\chi(G)$ is the fewest colours any valid colouring needs.

The applications are all scheduling in disguise: exams that share a student cannot run at the same time, lessons that share a teacher cannot share a slot, registers that hold simultaneously-live values cannot be the same register. Each becomes a graph where an edge means "these two conflict" and a colour means "this time slot".

Colouring and [[matchings|matching]] pull in opposite directions on the same structure. A matching picks edges no two of which touch; a colour class picks vertices no two of which are adjacent, an **independent set**. A colouring is a partition of the vertices into as few independent sets as possible.

The easy bound comes straight from the definition. If a graph is $k$-partite, its $k$ parts are already independent sets and colouring each one uniformly works, so $\chi(G) \leq k$. In particular a [[bipartite-graphs|bipartite graph]] has $\chi(G) \leq 2$.

## Why it is hard

Deciding whether $\chi(G) \leq 2$ is easy, being exactly the test for bipartiteness, which [[breadth-first-search|BFS]] settles in $O(n+m)$.

Deciding whether $\chi(G) \leq 3$ is **NP-complete**, and that jump from two to three is where the problem becomes intractable. Even approximating the chromatic number is out of reach: no polynomial algorithm can come within a factor of $n^{1-\varepsilon}$ unless P = NP.

Exactly computing $\chi(G)$ is possible in exponential time by inclusion-exclusion over subsets, and the source records a bound of $O(2.3^n)$.

The deeper reason for the difficulty is that colouring is a **global** property rather than a local one. Local sparseness does not bound it: for any $k$ and $r$ there exist graphs with no cycle shorter than $k$ and chromatic number greater than $r$. Such a graph looks locally like a tree, which would need two colours, and yet needs many, so no amount of inspecting neighbourhoods can settle the question.

:::note Open questions from the source
The source asks how $r$ relates to $k$ in that last statement and leaves it open, and it is left open here. It also asks whether the bottom-up approach on a DFS tree is what gives the $\Delta(G)$ bound in the third Brooks case below, and notes the block-colouring argument as "can internally swap colors of the blocks?" without settling it.
:::

## Greedy colouring

The obvious algorithm takes the vertices in some order and gives each one the first colour not already used by its neighbours. It runs in $O(n + m)$, since it has to inspect each vertex's neighbourhood.

It is not optimal, but it is never terrible: when colouring $v$, at most $\deg(v)$ colours are blocked, so some colour among the first $\deg(v) + 1$ is free. Hence greedy never uses more than

$$
\Delta(G) + 1
$$

colours, where $\Delta(G)$ is the maximum degree.

How well it does depends entirely on the **order**. Some ordering always achieves $\chi(G)$ exactly, since an optimal colouring can be read back as an order. Bad orders are genuinely bad: on the crown graph, a complete bipartite graph with a perfect matching removed, an adversarial order makes greedy use $|V|/2$ colours on a graph that needs $2$.

### Choosing the order

A better order comes from a simple observation. If each vertex $v_i$ has at most $k$ neighbours among the vertices placed before it, greedy needs at most $k+1$ colours, because at most $k$ colours are ever blocked.

So the goal is an order in which every vertex has few earlier neighbours. Repeatedly removing a vertex of **minimum degree** and placing it last produces exactly that, and the resulting order is the **degeneracy** or **smallest-last** ordering. If every subgraph has a vertex of degree at most $k$, the graph is $k$-**degenerate** and this order colours it with $k+1$ colours.

:::warning This is degeneracy ordering, not DSATUR
The source names this procedure DSATUR. They are different algorithms. DSATUR, due to Brélaz, picks at each step the **uncoloured** vertex with the highest *saturation degree*, the number of distinct colours already among its neighbours, and colours it immediately. The procedure described here instead computes an ordering in advance by peeling minimum-degree vertices, and is due to Matula, Marble and Isaacson. Both beat naive greedy and neither is optimal.
:::

Two families fall out immediately:

- **Trees** always have a vertex of degree $1$, so they are $1$-degenerate and $2$-colourable.
- **Planar graphs** always have a vertex of degree at most $5$, so they are $5$-degenerate and $6$-colourable in linear time.

The planar bound is far from tight. The **four colour theorem** says every planar graph satisfies $\chi(G) \leq 4$, though that is a much deeper result and does not come with a comparably simple algorithm.

:::note Open questions from the source
The source records that a $3$-colourable graph can be coloured with at most $\sqrt{|V|}$ colours in $O(|V| + |E|)$, says it does not follow why, and asks for the algorithm's name. Both are left open here. The result is Wigderson's, and the naming question the source raises, between degeneracy ordering, Welsh-Powell, and the Matula-Marble-Isaacson method, is left with it.
:::

## Brooks' theorem

Greedy's $\Delta(G) + 1$ can almost always be improved by one, and the exceptions are precisely characterized.

> **Brooks' theorem.** If a connected graph is neither a complete graph nor an odd cycle, then $\chi(G) \leq \Delta(G)$.

The two exceptions are real: $K_n$ needs $n = \Delta + 1$ colours because every vertex is adjacent to every other, and an odd cycle needs $3 = \Delta + 1$ because two colours cannot alternate all the way round an odd number of vertices.

A colouring achieving the bound can be found in $O(|E|)$, and the argument splits by cases:

1. **$\Delta(G) \leq 2$.** A connected graph with maximum degree at most $2$ is a path or a cycle. Excluding odd cycles leaves paths and even cycles, both $2$-colourable.
2. **Some vertex has degree below $\Delta(G)$.** Order the vertices so that this one comes last and greedy has a free colour when it arrives, which is the degeneracy argument above.
3. **The graph has an articulation point.** Colour each [[connectivity#blocks|block]] separately, where each block has maximum degree below $\Delta(G)$, and reconcile the colourings at the shared vertex.

:::note Not fully worked through
The source's fourth case is recorded only as "a bit confusing" and is left open here, as is its related claim that a graph whose every block is $k$-colourable is itself $k$-colourable.
:::
