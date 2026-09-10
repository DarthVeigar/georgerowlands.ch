---
title: Linked Lists
type: concept
created: 2026-09-10
updated: 2026-09-10
tags: [theory, reference]
status: draft
sources: ["src:5b3bad3093"]
---

# Linked Lists

An array has a fixed size, and building a growable [[abstract-data-types|collection]] on one means deciding what to do when it fills. Growing by one element per insertion means copying everything on every add. Growing by a larger factor amortizes that, at the cost of holding memory that is not being used; Java's `ArrayList` grows by $50\%$ each time.

A **linked list** sidesteps the question. Rather than one contiguous block, it is a chain of **nodes**, each holding a value and a reference to the next. The list itself holds only a reference to the first node, the **head**, and follows the references from there. Nothing is contiguous, so nothing has a capacity, and the collection grows until memory runs out.

```java
public class Node<E> {
    E value;
    Node<E> next;
}

public class LinkedList<E> {
    int size;
    Node<E> head;
}
```

![An array as one contiguous block of memory beside a linked list as separate nodes scattered in memory, each pointing to the next.](../../../assets/linked-lists/versus-arrays.png)

The references are not free. Storing $1000$ integers in an array costs $1000 \times 4 = 4000$ bytes; as a linked list each node carries a value **and** a reference, so with a $4$-byte reference the cost roughly doubles to $8000$ bytes. The real figure is worse still, since every node is a separate heap object with its own header, which in a typical JVM is another $16$ bytes each.

The scattering costs something the byte count does not show. An array walk reads consecutive addresses, which the cache and the prefetcher handle perfectly; a linked list walk follows pointers to unrelated addresses and misses the cache repeatedly. That is why arrays often win in practice even where the asymptotic table says they should not.

## Varieties

**Singly linked.** The basic form above. The last node, the **tail**, references null. Traversal goes one way only.

![A singly linked list, each node holding a value and a reference to the next, with the last referencing null.](../../../assets/linked-lists/singly-linked.png)

**Double-ended.** A singly linked list that also keeps a reference to the tail. That one extra field turns appending from $O(n)$ into $O(1)$, which is why a [[abstract-data-types|queue]] is built on one.

**Doubly linked.** Each node references its **previous** node as well as its next. Traversal goes both ways, and, more usefully, a node can be removed given only a reference to it, with no need to walk from the head to find its predecessor.

![A doubly linked list, each node referencing both its successor and its predecessor.](../../../assets/linked-lists/doubly-linked.png)

A doubly linked list is essentially always kept double-ended too, so "double-ended doubly linked list" is not a separate thing.

**Circular.** The tail references the head instead of null, so the chain closes into a ring. Applied to either the singly or doubly linked form.

![A circular linked list, the last node referencing the head to close the chain into a ring.](../../../assets/linked-lists/circular.png)

Its uses are narrower but real: a round-robin scheduler cycling through processes, a circular buffer, or a turn order in a game, all of which want "the next one, forever" with no end to special-case.

## Costs

| | Append | Insert at index | Insert after a node | Remove at index | Remove a node | Get at index | Search |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Array | $O(1)$ | $O(n)$ | $O(n)$ | $O(n)$ | $O(n)$ | $O(1)$ | $O(n)$, or $O(\log n)$ sorted |
| Singly linked | $O(n)$ | $O(n)$ | $O(1)$ | $O(n)$ | $O(n)$ | $O(n)$ | $O(n)$ |
| Double-ended | $O(1)$ | $O(n)$ | $O(1)$ | $O(n)$ | $O(n)$ | $O(n)$ | $O(n)$ |
| Doubly linked | $O(1)$ | $O(n)$ | $O(1)$ | $O(n)$ | $O(1)$ | $O(n)$ | $O(n)$ |

Two columns deserve reading carefully, because they are where linked lists win and where the table flatters them.

**Insert after a node** is $O(1)$ for every linked variety and $O(n)$ for an array. This is the linked list's genuine advantage: given a node, splicing in a successor is two assignments, where an array would have to shift everything after the position.

```java
public void addAfter(Node<E> after, E e) {
    Node<E> node = new Node<>(e);
    node.next = after.next;
    after.next = node;
    size++;
}
```

**Remove a node** at $O(1)$ for the doubly linked list means something narrower than it appears: it assumes a reference to the node is already in hand. **Finding** the node first is a search, at $O(n)$, and no linked list improves on that. The $O(1)$ is the splice, not the lookup.

That is the pattern throughout. Anything positional is $O(n)$, because reaching index $i$ means following $i$ references, and there is no arithmetic shortcut as there is in an array. Anything local, given a node, is $O(1)$.

## Removing

Removal is the chain analogy taken literally: break the chain and reconnect it around the removed link.

![A node being removed from a linked list, its predecessor's reference redirected past it to its successor.](../../../assets/linked-lists/removing.png)

In a singly linked list this needs the **predecessor**, which the node itself cannot supply, so the traversal has to carry it along:

```java
public void remove(int index) {
    if (index < 0 || index >= size) throw new IndexOutOfBoundsException();
    if (index == 0) {
        head = head.next;                 // removing the head is its own case
    } else {
        Node<E> prev = head;
        for (int i = 0; i < index - 1; i++) prev = prev.next;
        prev.next = prev.next.next;       // skip past the removed node
    }
    size--;
}
```

Keeping a `tail` reference means it has to be updated when the last node goes, which is the sort of bookkeeping that makes the doubly linked form worth its extra field: with a `previous` reference the predecessor is already at hand and no traversal is needed at all.

:::note Not written up
The source opens with a note that the material should be split into abstract data types, data structures and implementations. The split is done here, with the contracts on [[abstract-data-types]] and this page holding one structure that implements several of them; the full set of implementations is left open.
:::
