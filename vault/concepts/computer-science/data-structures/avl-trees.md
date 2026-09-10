---
title: AVL Trees
type: concept
created: 2026-09-10
updated: 2026-09-10
tags: [theory, math]
status: draft
sources: ["src:48a6e756e1"]
---

# AVL Trees

A [[binary-search-trees|binary search tree]] does everything in $O(h)$, and leaves $h$ to chance. Sorted input produces a chain of height $n-1$ and every operation degrades to $O(n)$. An **AVL tree** is a search tree that repairs its own shape as it goes, keeping $h \in O(\log n)$ and the guarantee with it.

## Why not just keep it perfectly balanced

The obvious fix is to demand the [[trees|complete]] shape outright: every level full except the last, filled from the left. That does give $h = \lfloor\log_2 n\rfloor$.

It is also unaffordable. Combined with the search-tree property, that shape leaves **exactly one** valid tree for any given set of keys, so a single insertion can force a rebuild of the whole structure, at $O(n)$ per operation. The requirement is too rigid to maintain.

![The unique binary search tree that is both perfectly shaped and correctly ordered for a given key set.](../../../assets/avl-trees/unique-perfect-tree.png)

## The AVL property

Adelson-Velsky and Landis found a condition loose enough to maintain cheaply and tight enough to bound the height:

> **AVL property.** For every node $x$, the heights of $x$'s left and right subtrees differ by at most $1$.

Write $h_l(v)$ and $h_r(v)$ for those heights, counted so that a missing subtree has height $0$ and a subtree contributes one more than its own height. The **balance factor** is their difference:

$$
\mathrm{bal}(v) = h_l(v) - h_r(v)
$$

and the property is simply $|\mathrm{bal}(v)| \leq 1$ everywhere.

![A node with the heights of its left and right subtrees marked, and their difference as the balance factor.](../../../assets/avl-trees/subtree-heights.png)

![Two search trees on the same keys, one satisfying the AVL condition at every node and one violating it.](../../../assets/avl-trees/balanced-vs-unbalanced.png)

Note how much weaker this is than perfection: it constrains each node **locally**, comparing only its own two subtrees, and says nothing globally. That locality is exactly what makes it repairable by local surgery.

## The height really is logarithmic

The condition is local, so it is not obvious that it bounds the global height. It does, and the Fibonacci numbers are why.

Let $N(h)$ be the **fewest** nodes an AVL tree of height $h$ can have. A minimal tree of height $h$ has a root, one subtree of height $h-1$, and, to be as sparse as the property allows, another of height $h-2$:

$$
N(h) = N(h-1) + N(h-2) + 1, \qquad N(0) = 1, \quad N(1) = 2
$$

That is the Fibonacci [[recurrence-relations|recurrence]] shifted by one, and its closed form is

$$
N(h) = \mathrm{Fib}(h+3) - 1
$$

checked against $N(0) = \mathrm{Fib}(3) - 1 = 1$, $N(1) = \mathrm{Fib}(4) - 1 = 2$ and $N(2) = \mathrm{Fib}(5) - 1 = 4$.

Since $\mathrm{Fib}$ grows like $\varphi^h$ for the golden ratio $\varphi \approx 1.618$, the sparsest AVL tree of height $h$ still has exponentially many nodes in $h$. Inverting, a tree with $n$ nodes has

$$
h \leq \log_\varphi n \approx 1.44 \log_2 n
$$

so the height is $O(\log n)$, at worst about $44\%$ taller than a perfect tree. That is the whole payoff: all three dictionary operations are $O(\log n)$ in the **worst** case.

:::info The source proves a weaker bound
The source states $N(h) \geq \mathrm{Fib}(h+1) - 1$ and proves it by strong induction. That is true, and slack: $\mathrm{Fib}(h+1) - 1$ is well below the actual minimum, since $N(0) = 1$ against $\mathrm{Fib}(1) - 1 = 0$ and $N(1) = 2$ against $\mathrm{Fib}(2) - 1 = 0$.

It is also perfectly sufficient. Any exponentially-growing lower bound on $N(h)$ inverts to a logarithmic upper bound on $h$, so the weaker statement establishes the same conclusion. The tighter constant above only sharpens how tall the tree can be.
:::

## Restoring the property

Insertion and removal proceed exactly as in a plain search tree, and then the tree is repaired on the way back up.

Only the **ancestors** of the changed node can have their heights altered, since every other node's subtrees are untouched. So the repair walks the path back to the root, updating heights and balance factors, and stops as soon as nothing more changes.

Consider inserting into the **left** subtree of a node $u$; the right-hand cases are mirror images with the signs and directions reversed. If the left subtree's height does not change, nothing anywhere changes and the walk stops. If it grows by one, three cases follow from what $h_r(u)$ was:

1. **The right subtree was taller.** The two are now equal, $\mathrm{bal}(u)$ goes from $-1$ to $0$, and $u$'s own height is unchanged. Nothing to do, and no ancestor is affected either.
2. **They were equal.** Now the left is taller, $\mathrm{bal}(u)$ goes from $0$ to $1$, which is still legal. But $u$ **has** grown, so the walk continues upward and an ancestor may yet break.
3. **The left subtree was already taller.** $\mathrm{bal}(u)$ goes from $1$ to $2$, and the property is violated. A **rotation** is needed.

### Rotations

A rotation rearranges three nodes and their subtrees to reduce the height difference, and it is designed so that the search-tree ordering survives untouched.

**Single rotation**, when the new node went into the **outer** subtree, meaning the left child's left subtree. A right rotation on $u$ pulls the left child up and pushes $u$ down to become its right child.

![A right rotation lifting the left child above u and reattaching the middle subtree so the ordering is preserved.](../../../assets/avl-trees/right-rotation.png)

The mirror case, an insertion into the right child's right subtree, takes a left rotation.

![A left rotation lifting the right child above u.](../../../assets/avl-trees/left-rotation.png)

**Double rotation**, when the new node went into the **inner** subtree, meaning the left child's right subtree. A single rotation does not help here; it merely moves the imbalance to the other side. Rotating the **child** first converts the inner case into the outer one, after which the single rotation works.

![A left rotation on the left child followed by a right rotation on u, the first turning the inner case into the outer one.](../../../assets/avl-trees/left-right-rotation.png)

![The mirror-image right-left double rotation.](../../../assets/avl-trees/right-left-rotation.png)

The four cases are picked apart by two balance factors, the node's and the relevant child's, with matching signs meaning outer and opposite signs meaning inner:

| Rotation | Condition | Signs |
| --- | --- | --- |
| Right | $\mathrm{bal}(v) > 1$ and $\mathrm{bal}(v.\text{left}) \geq 0$ | same |
| Left-right | $\mathrm{bal}(v) > 1$ and $\mathrm{bal}(v.\text{left}) < 0$ | opposite |
| Left | $\mathrm{bal}(v) < -1$ and $\mathrm{bal}(v.\text{right}) \leq 0$ | same |
| Right-left | $\mathrm{bal}(v) < -1$ and $\mathrm{bal}(v.\text{right}) > 0$ | opposite |

Each rotation is $O(1)$, touching a fixed number of pointers.

**Insertion and removal differ in how far the repair travels.** After an insertion, one rotation restores the subtree to the height it had before, so nothing above it changed and the walk stops. After a **removal**, a rotation can leave the subtree one shorter than before, which may unbalance an ancestor, so the walk must continue to the root. Either way the path is $O(\log n)$ long and each step is $O(1)$, so both operations stay $O(\log n)$.

## What else an AVL tree is good for

An AVL tree is a dictionary, but the ordering makes it more.

It can serve as a **priority queue**. The minimum is the leftmost node and the maximum the rightmost, each reachable in $O(\log n)$. A [[heaps|heap]] does that with less memory and a smaller constant, but a heap is a min-heap **or** a max-heap, while an AVL tree is effectively both at once and can search as well.

Storing at each node the **size** of its subtree turns the tree into an order statistic tree, answering "what is the $k$-th smallest key" in $O(\log n)$ by comparing $k$ against the left subtree's size and descending. The $k$-th largest is the $(n-k)$-th smallest, so one mechanism covers both.

:::note Not written up
The source marks the $k$-th smallest search as a todo and does not implement it. It is left open here.
:::
