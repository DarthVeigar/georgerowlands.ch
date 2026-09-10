---
title: Trees
type: concept
created: 2026-09-10
updated: 2026-09-10
tags: [theory, math]
status: draft
sources: ["src:1b2cbdb807"]
---

# Trees

A **tree** represents hierarchy. It is built from **nodes**, each holding a value called its **key**, joined by edges, with one node singled out as the **root**.

Structurally a tree is a [[walks-paths-cycles|connected acyclic graph]], and the computer science version adds one thing the graph-theoretic one does not have: a distinguished root, which is why it is more precisely a **rooted tree**. Every node except the root has exactly one **parent**, and the root has none. Drawings put the root at the top and grow downwards, which is upside down and universal.

Two facts follow immediately from acyclicity and connectedness, and both get used constantly:

- there is **exactly one path** between any two nodes, since a second path would close a cycle;
- a tree with $n$ nodes has exactly $n-1$ edges. Adding any edge creates a cycle; removing any edge disconnects it.

A tree with two or more nodes always has at least two leaves, and removing a leaf leaves a tree.

![A tree with its root, an inner node, a leaf, a subtree and the ancestor and descendant relationships marked.](../../../assets/trees/anatomy.png)

## Vocabulary

- **Root**: the single node with no parent.
- **Parent and children**: a node directly above and the nodes directly below it.
- **Ancestors**: everything on the path from a node up to the root.
- **Descendants**: everything reachable by following children downwards.
- **Siblings**: nodes sharing a parent.
- **Subtree**: a node together with all of its descendants.
- **Leaf**: a node with no children.
- **Inner node**: any node that is not a leaf.

And the measurements:

- **Order**: the maximum number of children any node may have.
- **Height**: the number of edges on the longest root-to-leaf path.
- **Depth** of a node: the number of edges from the root to it, written $\mathrm{depth}(v)$.
- **Level**: all the nodes at one depth. A tree of height $h$ has $h+1$ levels, since the root sits at depth $0$.

:::warning A forest has as many trees as $|V| - |E|$, a general graph does not
Every tree satisfies $|E| = |V| - 1$, so a **forest** of $k$ trees has $|E| = |V| - k$, and rearranging gives $k = |V| - |E|$ components. That counting only works because each component is acyclic. A general graph can pack any number of edges into one component, so $|V| - |E|$ says nothing about it and can even go negative.
:::

## Full, complete and perfect

Three names describe how densely a tree is filled, and they are **not** used consistently across sources, which causes real confusion.

- **Full**: every inner node has the maximum number of children allowed by the order. A node has either $0$ children or all of them.
- **Complete**: every level is filled except possibly the last, which is filled from the left.
- **Perfect**: every level, including the last, is completely filled.

![Two order-two trees side by side, the left one filled on every level and the right one full but with gaps in its last level.](../../../assets/trees/full-and-perfect.png)

Perfect implies both complete and full; neither of the others implies perfect.

:::warning The source uses "complete" for what is normally called "perfect"
This page's source defines complete as "each level has the maximum amount of nodes... no gaps", which is the definition of **perfect**. Its own [[heaps]] page then uses complete in the standard sense above, allowing a partly filled last level, and the heap depends on that looser reading: a heap accepts any number of elements, and requiring a perfect tree would restrict it to sizes $2^k - 1$.

Both readings appear in the literature. The distinction matters wherever the shape is load-bearing, which is [[heaps]] and the [[avl-trees|balance argument]] for search trees, so this page uses the three-way split above throughout.
:::

## Binary trees

A **binary tree** has order $2$: every node has at most a left child and a right child, and the two are distinguishable even when only one is present.

![A binary tree, each node having at most a left and a right child.](../../../assets/trees/binary-tree.png)

A presentational trick makes some algorithms easier to state. Adding **empty leaves**, drawn as squares, so that every original node ends up with exactly two children, turns any binary tree into a full one. First give every leaf two empty children, which makes those leaves inner nodes, then give every remaining one-child node a single empty child.

![The same binary tree with square empty leaves added, so that every original node has exactly two children.](../../../assets/trees/empty-leaves.png)

The benefit is that case analysis loses its null checks: an algorithm can recurse unconditionally and let the empty leaves terminate it.

## Traversal

Visiting every node of a binary tree means choosing an order, and the three standard ones differ only in **when the node itself is visited** relative to its two subtrees. Each is one line of recursion.

**Pre-order** (node, left, right) visits a node before either subtree.

1. Visit the current node.
2. Traverse the left subtree.
3. Traverse the right subtree.

![A binary tree annotated with the order pre-order traversal visits its nodes, the root first.](../../../assets/trees/pre-order.png)

**In-order** (left, node, right) visits a node between its subtrees.

1. Traverse the left subtree.
2. Visit the current node.
3. Traverse the right subtree.

![A binary tree annotated with the order in-order traversal visits its nodes, the leftmost first.](../../../assets/trees/in-order.png)

**Post-order** (left, right, node) visits a node after both subtrees.

1. Traverse the left subtree.
2. Traverse the right subtree.
3. Visit the current node.

![A binary tree annotated with the order post-order traversal visits its nodes, the root last.](../../../assets/trees/post-order.png)

Each has a use. In-order is the one that matters for [[binary-search-trees]], where it emits the keys in sorted order. Post-order visits a node only after everything below it, which is what freeing a tree or evaluating an expression needs, and it is the ordering whose reverse gives a [[topological-ordering]] on a DAG. Pre-order is the natural serialization, since the root arrives first and rebuilding can proceed top-down.

All three are [[depth-first-search|depth first]]. Visiting level by level instead is [[breadth-first-search|breadth first]], and needs a queue rather than recursion.

:::note Not written up
The source leaves **Monte Carlo tree search** as an empty heading. It is left open here.
:::
