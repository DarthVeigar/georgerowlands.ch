---
title: Heaps
type: concept
created: 2026-09-10
updated: 2026-09-10
tags: [theory, math]
status: draft
sources: ["src:da58808437", "src:859b484303"]
---

# Heaps

[[elementary-sorts|Selection sort]] spends its whole budget finding the largest remaining element, $O(n)$ per search repeated $n$ times, giving $O(n^2)$. The wasteful part is that each scan throws away everything it learned about the order. A **heap** keeps that information, and finds the extreme element in $O(\log n)$ instead.

A heap is a [[trees|binary tree]] with two invariants.

- **Completeness.** Every level is full except possibly the last, which fills from the left. This is the standard sense of complete, allowing a partly filled last level; a perfect tree would restrict the heap to sizes $2^k - 1$.
- **Heap property.** Every node's key is at least as large as both of its children's, for a **max-heap**, or at most as large, for a **min-heap**.

![A min-heap and a max-heap on the same keys, one with the smallest key at the root and one with the largest.](../../../assets/heaps/min-and-max-heap.png)

The heap property is deliberately weak. It relates a node only to its **children**, not to all its descendants, which is what distinguishes it from the [[binary-search-trees|search-tree property]]. That weakness is why the extreme element is at the root but any *other* key could be anywhere, so searching a heap for a given key is still $O(n)$.

Three operations follow: **construct** a heap from an array, **add** an element, and **remove the root**.

## Storing a heap in an array

A completely filled shape can be stored without pointers at all. Numbering the nodes level by level, left to right, starting the root at index $1$:

| | Index |
| --- | --- |
| Left child of $i$ | $2i$ |
| Right child of $i$ | $2i+1$ |
| Parent of $i$ | $\lfloor i/2 \rfloor$ |

![A min-heap drawn as a tree beside the array holding it, with the root at index one and children at twice their parent's index.](../../../assets/heaps/array-layout.png)

Completeness is what makes this work: with no gaps, the level-order numbering is contiguous, so the array has no holes. Starting at index $1$ rather than $0$ is what keeps the arithmetic clean.

The array costs nothing in pointers and one thing in **locality**. A parent and its children sit at indices $i$, $2i$ and $2i+1$, which drift far apart as $i$ grows, so a sink or swim operation jumps across memory and defeats the cache. That is the main reason heap sort loses to [[quicksort]] in practice despite matching it asymptotically.

## Removing the root

The root is the answer, but removing it leaves a hole that breaks completeness. Completeness is repaired first, by moving the **last** element in the array into the root, which is the only move that keeps the shape valid.

That almost certainly breaks the heap property, and the repair is to let the misplaced element **sink**: repeatedly swap it with its larger child until both children are smaller or it reaches a leaf. Swapping with the *larger* child is what matters, since promoting the smaller one would leave it below its own sibling.

![The last element moved into the root and then sinking down the tree, swapping with the larger child at each step.](../../../assets/heaps/sink-down.png)

```java
public class MaxHeap {
    private int[] heap;      // the root lives at index 1
    private int size;

    public int removeRoot() {
        int root = heap[1];
        heap[1] = heap[size];
        size--;
        sinkDown(1);
        return root;
    }

    private void sinkDown(int i) {
        while (2 * i <= size) {                            // while i has a child
            int j = 2 * i;
            if (j < size && heap[j] < heap[j + 1]) j++;    // take the larger child
            if (heap[i] >= heap[j]) break;                 // heap property holds
            swap(i, j);
            i = j;
        }
    }
}
```

The element sinks at most the height of the tree, which completeness pins at $\lfloor\log_2 n\rfloor$, so removal is $O(\log n)$.

## Adding

Adding mirrors removal. Completeness dictates where the element goes, namely the next free slot at the end of the array, and then the heap property is repaired by letting it **swim** up: swap with the parent until the parent is larger or the root is reached.

![A new element appended at the end of the heap and then swimming up, swapping with its parent at each step.](../../../assets/heaps/swim-up.png)

```java
public void add(int element) {
    size++;
    heap[size] = element;
    swimUp(size);
}

private void swimUp(int i) {
    while (i > 1) {                       // while i has a parent
        int j = i / 2;
        if (heap[j] >= heap[i]) break;    // heap property holds
        swap(i, j);
        i = j;
    }
}
```

Again at most one swap per level, so $O(\log n)$.

## Building a heap

Given an array, the naive construction adds the elements one at a time.

```java
public MaxHeap(int[] elements) {
    heap = new int[elements.length + 1];
    for (int element : elements) add(element);
}
```

That is $n$ additions at $O(\log n)$ each. It is tempting to think the early additions are cheaper, since the heap is small and there is nowhere to swim to, and summing shows that hope is misplaced:

$$
T(n) = \sum_{i=1}^{n} \log i = \log(1 \cdot 2 \cdots n) = \log(n!) = \Theta(n \log n)
$$

### Floyd's construction

There is a better way, and it comes from working **bottom-up** rather than top-down.

Drop all $n$ elements into the array in any order, which satisfies completeness immediately and says nothing about the heap property. Then sink every node, starting from the **last inner node** and walking backwards to the root. When a node is sunk, both of its subtrees are already heaps, so one sink is all it takes.

```java
public MaxHeap(int[] elements) {
    heap = new int[elements.length + 1];
    size = elements.length;
    for (int i = 0; i < elements.length; i++) heap[i + 1] = elements[i];

    for (int i = size / 2; i >= 1; i--) sinkDown(i);    // size/2 is the last node with a child
}
```

The invariant is exactly that, and induction on the reverse index proves the construction correct:

> After processing node $i$, the subtree rooted at $i$ satisfies the heap property.

Floyd's construction runs in $\Theta(n)$, not $\Theta(n\log n)$. The reason is that the bound $\log n$ per sink is wildly pessimistic for most nodes: half of them are leaves and sink zero levels, a quarter sink at most one, an eighth at most two, and only the root can sink the full height. Summing $\sum_h \frac{n}{2^{h+1}} \cdot h$ converges to a constant multiple of $n$.

That reverses the cost of the two phases. Building is linear, and the $\log n$ factor only enters when elements are removed one by one.

:::note Not written up
The source states the linear bound, calls its analysis complex, and links a video rather than giving the argument. The summation sketched above is the shape of it; the full derivation is left open.
:::

## Heap sort

The heap now delivers what selection sort wanted. Build a max-heap, then repeatedly remove the root and place it at the end of the array.

The removals fill the array from the back with progressively smaller elements, which is exactly ascending order, and the space freed at the end is precisely the space the shrinking heap gives up. So heap sort is **in place**, unlike [[merge-sort]].

```java
public void heapSort(int[] arr) {
    buildMaxHeap(arr);                    // Floyd's construction, O(n)
    for (int i = arr.length - 1; i > 0; i--) {
        swap(arr, 0, i);                  // largest remaining element to its final position
        sinkDown(arr, 0, i);              // restore the heap over the first i elements
    }
}
```

Construction is $O(n)$ and the $n$ removals are $O(\log n)$ each, so heap sort is $\Theta(n\log n)$ in the **worst** case, which is a guarantee neither quicksort nor plain insertion sort offers.

![An array being sorted by repeatedly swapping the heap's root to the end and re-sinking, growing a sorted suffix.](../../../assets/heaps/heap-sort.png)

Despite the guarantee and the in-place operation, heap sort loses to quicksort in practice, for the locality reason above: quicksort scans memory sequentially while heap sort jumps between $i$ and $2i$. It is not [[elementary-sorts|stable]] either, since sinking swaps distant elements.

## Priority queues

A heap is the standard implementation of a **priority queue**, the abstract type that serves the highest-priority element rather than the oldest. [[shortest-path|Dijkstra's algorithm]] and [[minimum-spanning-trees|Prim's]] are both priority queues with graph bookkeeping attached.

One property an ordinary queue has and a heap does not is **stability**. Equal priorities come out in no particular order, since nothing in the heap property distinguishes them and sinking and swimming reorder them freely. Where insertion order among equal priorities matters, the standard fix is to make the keys unique by pairing each priority with a monotonically increasing sequence number and breaking ties on it.

:::note An open question from the source
The source asks whether the instability can be demonstrated concretely, and suggests the timestamp fix without working it through. The demonstration is left open here.
:::
