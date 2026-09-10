---
title: Abstract Data Types
type: concept
created: 2026-09-10
updated: 2026-09-10
tags: [theory, reference]
status: draft
sources: ["src:d1908d6823", "src:4a0ec1bed4", "src:f33a463c0f", "src:24a6bab311", "src:fb5657e848"]
---

# Abstract Data Types

A **collection** is any container holding elements of one type. The useful distinction is between the **abstract data type**, which is the contract of what operations exist and what they mean, and the **data structure**, which is one way of meeting that contract.

The separation is what lets the same operations have wildly different costs. A set is a set whether it is an array, a [[binary-search-trees|search tree]] or a [[hash-tables|hash table]] underneath; only the cost table changes, and choosing well is the whole skill.

![The Java Collections Framework, with the List, Set, Queue and Map interfaces above their array, linked, tree and hash implementations.](../../../assets/abstract-data-types/java-collections.png)

## Bags

A **bag**, or multiset, holds elements and permits duplicates. Order is not part of the contract, so an implementation may or may not preserve insertion order. The operations are add, remove and search.

Implemented on an array, the costs depend on one decision: whether the array is kept **sorted**.

| Operation | Unsorted | Sorted |
| --- | --- | --- |
| `add(e)` | $O(1)$, append | $O(n)$, binary search then shift right |
| `search(o)` | $O(n)$, linear scan | $O(\log n)$, binary search |
| `remove(o)` | $O(n)$, search then remove | $O(n)$, search then shift left |
| Suits | frequent adding | frequent searching |

The sorted version buys a fast search and pays for it on every modification, because the $O(\log n)$ search is dominated by the $O(n)$ shift. That trade is the whole reason [[binary-search-trees|search trees]] exist: they keep the fast search and drop the shift.

Java's `Arrays.binarySearch(a, from, to, key)` is useful here beyond plain lookup. On a miss it returns $-(\textit{insertion point}) - 1$, where the insertion point is the index of the first element greater than the key, so one call answers both "is it present" and "where would it go".

## Sets

A **set** holds **unique** elements, so membership is all-or-nothing, matching the mathematical [[sets|set]]. The operations are the same three.

| Operation | Unsorted | Sorted |
| --- | --- | --- |
| `add(e)` | $O(n)$, check then append | $O(n)$, find insertion point then shift right |
| `search(o)` | $O(n)$, linear scan | $O(\log n)$, binary search |
| `remove(o)` | $O(n)$, search then remove | $O(n)$, search then shift left |
| Suits | a set with little searching | a set with much searching |

The one difference from a bag is in `add`, and it is instructive: appending is no longer free, because uniqueness must be checked first, and checking is a search. That single requirement is what makes the dictionary problem hard and is exactly the bottleneck [[binary-search-trees]] and [[hash-tables]] are built to remove.

## Stacks

A **stack** is a pile of paper. Everything happens at the top, so it is **LIFO**, last in first out.

- `push(e)` puts an element on the top.
- `pop()` removes and returns the top element.
- `peek()` returns the top element without removing it.

![A stack with elements added to and removed from the same end, the most recently pushed element on top.](../../../assets/abstract-data-types/stack.png)

The discipline is what makes it useful. A call stack, expression evaluation, backtracking and the iterative form of [[depth-first-search|DFS]] all need exactly last-in-first-out and nothing more.

## Queues

A **queue** is a queue of people. Elements join at the rear and leave at the front, so it is **FIFO**, first in first out.

- `enqueue(e)` adds to the rear.
- `dequeue()` removes and returns the front element.
- `peek()` returns the front element without removing it.

![A queue with elements added at one end and removed from the other, the earliest arrival at the front.](../../../assets/abstract-data-types/queue.png)

FIFO is what gives [[breadth-first-search|BFS]] its level-by-level order, and swapping the queue for a stack is precisely what turns it into DFS.

Both are usually built on a [[linked-lists|linked list]], which makes every operation $O(1)$ at the relevant end. Each can also be built from two of the other: a stack from two queues, or a queue from two stacks. Neither is practical, and both are worth thinking through once, because the exercise forces the question of **which** operation absorbs the cost. One of push or pop must become $O(n)$, and choosing which is the only design decision available.

A [[heaps|priority queue]] is a third discipline, serving the highest-priority element rather than the oldest or newest.

:::note Not written up
The source leaves every implementation of these five types as a todo, with empty `UnsortedBag`, `SortedBag`, `UnsortedSet`, `SortedSet`, `MyStack` and `MyQueue` listings. The cost tables above are the substance it does give. It also asks, under bags, what a bag of words is and how it is used in natural language processing. All are left open here.
:::
