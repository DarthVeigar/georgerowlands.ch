---
title: B-Trees
type: concept
created: 2026-09-10
updated: 2026-09-10
tags: [theory, math]
status: draft
sources: ["src:05e7ad3f3a"]
---

# B-Trees

[[avl-trees|AVL trees]] solve the balance problem for data held in memory. **B-trees** solve a different problem: data too large to hold in memory at all.

When a tree lives on disk, the cost model changes completely. A comparison is free by comparison with a **disk read**, which is several orders of magnitude slower, so the quantity to minimize is not comparisons but the number of nodes visited, which is the tree's **height**. A binary tree of a billion keys is about $30$ levels deep, meaning $30$ disk reads per lookup.

The fix is to make each node much larger, holding many keys and many children, sized to whatever one disk read fetches. Higher fan-out means a shallower tree: with $100$ children per node, a billion keys fit in five levels.

## The structure

**Order** means something different here than for ordinary [[trees|trees]], where it is the maximum number of children. For a B-tree of order $n$:

1. every node holds at most $2n$ keys;
2. every node except the root holds at least $n$ keys;
3. every non-leaf node with $m$ keys has exactly $m+1$ children;
4. **all leaves are at the same level**;
5. each node's keys are sorted ascending, and its $m+1$ child references interleave with them.

![A B-tree of order two, each node holding between two and four keys, with all leaves on the same level.](../../../assets/b-trees/order-two.png)

Conditions 2 and 4 are what enforce balance, and they do it very differently from an AVL tree. There is no balance factor and no rotation to repair a violation; instead the shape is maintained by keeping every node at least half full and growing the tree **from the root** rather than the leaves, which keeps the leaves level automatically.

The $m+1$ children interleave with the $m$ keys: the first child holds keys below the first key, the second holds keys between the first and second, and so on. Searching a node therefore locates a **gap**, and the gap names the child to descend into.

## Searching

Scan the node's keys until one matches or one exceeds the target. A match returns the data; otherwise, at a leaf the key is absent, and at an inner node the scan's stopping position is the child to read next.

```java
E find(Node<K> node, K key) {
    int i = 0;
    while (i < node.m && key.compareTo(node.keys[i]) > 0) i++;
    if (i < node.m && key.equals(node.keys[i])) return dataBlock(node.data[i]);
    if (node.isLeaf()) return null;
    Node<K> child = diskRead(node.successor[i]);      // the only expensive line
    return find(child, key);
}
```

The linear scan within a node is deliberate. It is a scan of memory already fetched, and replacing it with a binary search changes nothing measurable next to the `diskRead`.

## Inserting

Insertions always land in a **leaf**, and three cases follow.

**The leaf has room.** Insert in sorted position and stop.

![A key inserted into a leaf that is not yet full, the other keys shifting to keep the order.](../../../assets/b-trees/insert-case1.png)

**The leaf is full: split.** Take the node's middle key and push it **up** into the parent, leaving the keys below it in the original node and those above it in a new sibling. The parent gains one key and one child, which is exactly what condition 3 requires.

![A full leaf being split, its middle key moving up into the parent.](../../../assets/b-trees/insert-case2a1.png)

![The resulting two half-full leaves beneath the parent that received the middle key.](../../../assets/b-trees/insert-case2a2.png)

**The parent is full too: split upward.** The split repeats at the parent, and can propagate all the way to the root. When the **root** splits, its middle key becomes a new root with two children, and this is the only way a B-tree grows taller. That is why all leaves stay on one level: the tree grows at the top, so every leaf gains a level at once.

![A split propagating from a leaf up through a full parent, eventually creating a new root.](../../../assets/b-trees/insert-case2b.png)

## Removing

Removing from an **inner** node reduces to the leaf case exactly as in a [[binary-search-trees|binary search tree]]: replace the key with its in-order successor and delete that successor from its leaf.

Removing from a **leaf** either leaves it with $m \geq n$ keys, in which case nothing more is needed,

![A key removed from a leaf that still holds enough keys afterwards.](../../../assets/b-trees/remove-leaf1.png)

or drops it below the minimum, breaking condition 2.

![A key removed from a leaf that now holds too few keys, violating the minimum.](../../../assets/b-trees/remove-leaf2.png)

There are two repairs, and which applies depends on whether a neighbour has anything to spare.

**Borrow**, when a sibling holds more than $n$ keys. Move the separating key down from the parent into the deficient node, and move the sibling's adjacent key up to replace it. The structure of the move is a rotation, and the ordering survives because the key that moves up is exactly the one that separates the two nodes.

![A key rotating from a full sibling through the parent into the deficient node.](../../../assets/b-trees/remove-borrow.png)

A variant is worth the trouble: since the sibling has been read from disk anyway, level the two nodes rather than moving a single key. Both end up comfortably above the minimum, which postpones the next repair.

![Two sibling nodes rebalanced to hold equal numbers of keys, rather than moving just one across.](../../../assets/b-trees/remove-borrow-variant.png)

**Combine**, when no sibling can spare a key, so every neighbour sits at exactly $n$. Merge the deficient node with a sibling and pull the separating key down from the parent into the merged node. The parent loses a key, which may push **it** below the minimum, so the repair can propagate upward exactly as splitting does downward.

![Two nodes merged into one, the separating key pulled down from the parent.](../../../assets/b-trees/remove-combine.png)

Its variant merges three nodes into two, leaving both more than half full and buying more headroom before the next repair.

![Three nodes redistributed into two, each more than half full.](../../../assets/b-trees/remove-combine-variant.png)

## Cost

Every operation walks one root-to-leaf path, so the cost is the **height**. With at least $n$ keys per node, a B-tree of order $n$ holding $N$ keys has height

$$
h = O\!\left(\log_n N\right)
$$

which is the whole point: raising the order lowers the height by the same logarithmic factor.

Counting **disk reads**, which is the quantity that matters, search, insertion and removal are each $O(\log_n N)$. Counting **comparisons**, each node visited costs up to $2n$ of them, giving $O(n \log_n N)$, and that term is deliberately traded away.

Insertions and removals do $O(1)$ work per level beyond the descent, since a split or a merge touches a fixed number of nodes, so neither changes the asymptotic cost even when the repair propagates to the root.

:::warning The source's complexities are mis-stated
The source gives all three operations as $O(\log(n) \cdot N)$, with $n$ the order and $N$ the number of elements. Read literally that is $O(N \log n)$, which grows **linearly** in the size of the data and would make the structure useless.

The intended quantity is $\log_n N$, the number of levels, which **shrinks** as the order grows. The difference is between a base and a factor, and it is the entire argument for using a B-tree.
:::
