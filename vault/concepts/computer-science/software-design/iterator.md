---
title: Iterator
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [theory, reference]
status: draft
sources: ["src:43da544e1c"]
---

# Iterator

> Walk a collection without knowing what it is made of.

The **iterator** pattern encapsulates traversal of a [[abstract-data-types|collection]] without exposing how the collection is represented. In Java it is what the enhanced `for` loop is built on: the for-each loop obtains an iterator and steps it, which is why it works only on types implementing [`Iterable<T>`](https://docs.oracle.com/javase/8/docs/api/java/lang/Iterable.html).

Two things make it worth having.

**One interface, many traversals.** A [[trees|binary tree]] can be walked in several orders, and a linked list in one, but the calling code should look identical. The traversal strategy moves into the iterator, where it can be chosen.

![A tree collection offering getDepthIterator and getBreadthIterator, each returning an iterator class with currentElement, getNext and hasMore, with the two traversal orders drawn over the same tree below.](../../../assets/iterator/tree-traversal-orders.png)

**Several traversals at once.** Because the iterator holds the position rather than the collection holding it, independent iterators can walk the same collection simultaneously. That holds as long as none of them modifies it; once one does, the others need either coordination via [[locking|locks]] or the detection scheme below.

## Structure

`Iterable<T>` declares one method, `Iterator<T> iterator()`, which creates and returns an [`Iterator<T>`](https://docs.oracle.com/javase/8/docs/api/java/util/Iterator.html) over elements of type `T`.

```plantuml
@startuml
interface "Iterable<T>" as Iterable {
    Iterator<T> iterator()
}

interface "Iterator<T>" as Iterator {
    T next()
    boolean hasNext()
}
class "ConcreteIterator<T>" as ConcreteIterator {
    T next()
    boolean hasNext()
}
class "Collection<T>" as Collection {
    Iterator<T> iterator()
}

Collection --|> Iterable
ConcreteIterator --|> Iterator
Collection --> ConcreteIterator
Iterable --> Iterator
@enduml
```

- **`T next()`** returns the element the iterator is positioned at and advances past it.
- **`boolean hasNext()`** is false once the end is reached, true otherwise.

The iterator's position is best thought of as sitting **between** elements, pointing at the one `next()` will return. There is no "current element" to ask for, which is a design choice and the reason `remove()` below is specified relative to the *last returned* element.

:::note An implementation tip from the source, worth keeping
Implement the iterator as a **private final inner class** of the collection. It then has access to the collection's internals without any of them becoming public, which is the whole reason the pattern does not leak the representation.
:::

## `ListIterator`

Java's [`ListIterator<T>`](https://docs.oracle.com/javase/8/docs/api/java/util/ListIterator.html) extends `Iterator<T>` for ordered collections, adding `T previous()` and `boolean hasPrevious()` alongside `next` and `hasNext`.

Here the between-elements reading becomes the official one: a `ListIterator` has **no** current element, and its position is always between what `previous()` would return and what `next()` would return. Because a list is indexed, it also tracks and exposes the index of that position.

## Removing elements

`Iterator` declares an optional `void remove()`, which removes the element most recently returned by `next()`.

![A linked list of four nodes with an iterator whose next pointer has advanced to the third node, and a remove arrow pointing at the second, the one most recently returned.](../../../assets/iterator/remove.png)

Removing while other iterators are traversing the same collection causes two problems: the collection can be left in an inconsistent state, and another iterator's pointers can be cut off from the rest of the list.

The standard defence is a **modification counter**. The collection increments `modCount` on every structural change. An iterator copies it at construction and compares on every operation; a mismatch means somebody else has modified the collection, and it throws `ConcurrentModificationException`.

:::note What that guarantee actually is
It is **fail-fast**, not a correctness guarantee. The counter is read and written without synchronization, so it detects interference on a best-effort basis and can miss it entirely under concurrency. Its real job is catching the single-threaded version of the bug, removing from a collection inside a for-each loop over it, which it catches reliably and immediately. [This answer](https://stackoverflow.com/a/5847949/10994912) covers how the different Java collections implement it.
:::

## Implementation

An iterator over a [[linked-lists|linked list]], with removal and the counter:

```java
class SomeCollection<T> implements Iterable<T> {

    // other operations and internal state

    @Override
    public Iterator<T> iterator() {
        return new MyIterator();
    }

    private final class MyIterator implements Iterator<T> {
        // p and pp track the previous two nodes, so remove can relink
        private Node<T> next = first, p = null, pp = null;
        private int myModCount = modCount;   // copy the collection's counter
        private boolean mayRemove = false;

        @Override
        public boolean hasNext() {
            return next != null;
        }

        @Override
        public T next() {
            if (modCount != myModCount)
                throw new ConcurrentModificationException();
            if (next == null)
                throw new NoSuchElementException();
            T elem = next.elem;
            if (p != null) pp = p;
            p = next;
            next = next.next;
            mayRemove = true;
            return elem;
        }

        @Override
        public void remove() {
            if (modCount != myModCount)
                throw new ConcurrentModificationException();
            if (!mayRemove)
                throw new IllegalStateException();
            if (pp != null) pp.next = next;
            else first = next;
            if (next == null) last = pp;
            p = pp;
            mayRemove = false;
            size--;
            modCount++;
            myModCount = modCount;
        }
    }
}
```

Three details carry the weight.

**Two trailing pointers.** A singly linked list cannot delete a node given only that node, so `p` holds the last returned node and `pp` the one before it, which is the node whose `next` must be relinked.

**`mayRemove`.** Removal is legal only immediately after a `next()`, which is what makes `IllegalStateException` the right response to two removes in a row: after the first, `pp` no longer identifies the predecessor of `p`, so a second would corrupt the list.

**`myModCount = modCount` at the end of `remove`.** The iterator has just made a structural change itself and must not then accuse itself of concurrent modification.

:::note Not written up
The source ends with an empty `## Spliterator` heading. Java 8's `Spliterator` is the parallel-friendly successor, able to `trySplit()` a traversal into two halves and report characteristics such as `SIZED` and `ORDERED`, and it is what `Stream.parallel()` runs on. Left open here.

Its structure diagram also carries a `!theme` directive fetching a stylesheet from the author's own site, which is dropped, as is a marker asking for an animation of an iterator moving through a linked list.
:::

:::note One sentence that contradicts itself
The source says "an iterator always holds the value of the next element, apart from at the beginning of an iteration, where it holds a reference to the first element". At the beginning the next element **is** the first element, so there is no exception being described. The between-elements framing above is the one that actually distinguishes the cases.
:::
