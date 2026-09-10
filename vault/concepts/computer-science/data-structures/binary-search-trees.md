---
title: Binary Search Trees
type: concept
created: 2026-09-10
updated: 2026-09-10
tags: [theory, math]
status: draft
sources: ["src:0a0df639c1"]
---

# Binary Search Trees

The goal is a **dictionary**: a structure storing key-value pairs with unique keys, supporting three operations efficiently.

- **Search** for a value by its key.
- **Add** a pair, refusing a key that is already present.
- **Remove** a pair by its key.

The bottleneck is search, and not only for lookups: adding has to search first, to enforce uniqueness. So the whole problem reduces to making search fast. Existing structures all fail somewhere:

| Structure | Add | Search | Remove |
| --- | --- | --- | --- |
| Unsorted array | $O(n)$ | $O(n)$ | $O(n)$ |
| Sorted array | $O(n)$ | $O(\log n)$ | $O(n)$ |
| Linked list | $O(n)$ | $O(n)$ | $O(n)$ |
| Heap | $O(\log n)$ | $O(n)$ | $O(n)$ |

The sorted array can [[searching|binary search]] but pays $O(n)$ to shift elements on every change. The heap keeps changes cheap but its ordering is too weak to search: knowing the root is the largest says nothing about which subtree holds a given key, so removing by key still costs $O(n)$ to find it.

## The search-tree property

A **binary search tree** imposes an ordering strong enough to search on:

> For every node $x$, all keys in $x$'s left subtree are **less** than $x$'s key, and all keys in its right subtree are **greater**.

That is strictly stronger than the heap property. A heap relates a node to its children only, so a key could be in either subtree; a search tree relates a node to every descendant, so a comparison at $x$ eliminates a whole subtree.

![A small binary search tree, every left descendant smaller than its ancestor and every right descendant larger.](../../../assets/binary-search-trees/search-tree.png)

An [[trees|in-order traversal]] of a search tree emits the keys in ascending order, which is where the structure's name and half its usefulness come from.

## Searching

Compare, then descend. Equal means found; smaller means go left; larger means go right; running off the bottom means absent.

```java
public E search(K key, Node<K, E> node) {
    if (node == null) return null;                    // ran off the tree: not present
    int cmp = key.compareTo(node.key);
    if (cmp == 0) return node.value;
    return cmp < 0 ? search(key, node.left) : search(key, node.right);
}
```

![A search descending a binary search tree, taking the left or right child at each comparison until the key is found.](../../../assets/binary-search-trees/searching.png)

Each step descends one level, so the cost is $O(h)$ in the height of the tree.

:::warning `compareTo` returns an int, not a boolean
The natural-looking `if (key.compareTo(node.key))` does not compile, and the near-miss `if (key.compareTo(node.key) < 0)` used as an equality test silently searches the wrong subtree. `compareTo` returns a negative number, zero, or a positive number, and each of the three cases has to be handled explicitly. Calling it once and storing the result, as above, also avoids three comparisons where one suffices.
:::

## Adding

Adding is a search that runs off the bottom and puts the new node where the search stopped.

```java
public boolean add(K key, E value, Node<K, E> node) {
    int cmp = key.compareTo(node.key);
    if (cmp == 0) return false;                       // already present
    if (cmp < 0) {
        if (node.left == null) {
            node.left = new Node<>(key, value);
            return true;
        }
        return add(key, value, node.left);
    } else {
        if (node.right == null) {
            node.right = new Node<>(key, value);
            return true;
        }
        return add(key, value, node.right);
    }
}
```

![A new key being added to a binary search tree, descending until it reaches a missing child and attaching there.](../../../assets/binary-search-trees/adding.png)

Again $O(h)$. The caller must handle the empty tree separately, since this routine dereferences `node` immediately.

## Removing

Removal has three cases, in increasing difficulty.

**A leaf.** Detach it.

![A leaf being removed from a binary search tree, leaving the rest untouched.](../../../assets/binary-search-trees/remove-leaf.png)

**One child.** Replace the node by that child. The search-tree property survives, because everything in that subtree already sat on the correct side of the removed node's parent.

![A node with a single child being removed, the child taking its place.](../../../assets/binary-search-trees/remove-one-child.png)

**Two children.** Neither child can simply move up without displacing the other. Instead the node's **key and value** are overwritten by those of its **in-order successor**, the smallest key in its right subtree, which is the leftmost node there. That successor is the only key that can sit in this position without violating the ordering, being larger than everything on the left and smaller than everything remaining on the right. The successor has no left child by construction, so deleting it afterwards is one of the two easy cases.

![A node with two children being removed, its in-order successor from the right subtree copied into its place.](../../../assets/binary-search-trees/remove-two-children.png)

:::warning Reassigning the parameter does not modify the tree
The obvious implementation writes `node = null` for a leaf, or `node = node.right` for a one-child node. Neither does anything. Java passes the reference by value, so those assignments rebind the local variable and the parent's `left` or `right` field still points at the old node.

Removal has to change a field the **parent** owns. The standard fix is to have the routine return the new subtree root and let the caller store it:

```java
public Node<K, E> remove(K key, Node<K, E> node) {
    if (node == null) return null;
    int cmp = key.compareTo(node.key);
    if (cmp < 0)      node.left  = remove(key, node.left);
    else if (cmp > 0) node.right = remove(key, node.right);
    else {
        if (node.left == null)  return node.right;     // covers the leaf case too
        if (node.right == null) return node.left;
        Node<K, E> successor = leftmost(node.right);
        node.key = successor.key;
        node.value = successor.value;
        node.right = remove(successor.key, node.right);
    }
    return node;
}

private Node<K, E> leftmost(Node<K, E> node) {
    return node.left == null ? node : leftmost(node.left);
}
```

The two-children case reduces to the one-child case rather than repeating it, which is why `node.left == null` handles a leaf as well.
:::

## The catch

Every operation is $O(h)$, and nothing so far controls $h$. The shape of the tree depends entirely on the **order the keys arrive in**.

![The same set of keys inserted in two different orders, producing a bushy tree in one case and a chain in the other.](../../../assets/binary-search-trees/insertion-order.png)

Random insertion order gives $h \in O(\log n)$ and all three operations are fast. **Sorted** insertion order gives a tree where every node has only a right child: a linked list with extra pointers, of height $n-1$, on which every operation degrades to $O(n)$.

Sorted input is not a pathological case, it is one of the commonest ways data arrives. So the plain search tree does not deliver what it promised, and the fix is to actively maintain balance, which is what [[avl-trees|AVL trees]] do.
