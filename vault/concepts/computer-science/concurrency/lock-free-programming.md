---
title: Lock-Free Programming
type: concept
created: 2026-09-11
updated: 2026-09-11
tags: [theory, reference]
status: draft
sources: ["src:cda576aa65"]
---

# Lock-Free Programming

> Ask forgiveness, not permission. Read the value, compute the new one, and swap it in only if nobody moved it.

## What is wrong with locks

[[locking|Locks]] work, and they have costs that are not always acceptable.

The obvious one is **overhead**: blocking and waking a thread means a context switch, which is not cheap.

The serious one is **contention**. A thread waiting for a lock can do nothing at all, so if the holder is delayed, descheduled, or deadlocked, every thread that needs that lock is stuck behind it. Progress becomes hostage to one thread's fate.

**Priority inversion** is the sharpest form of this: a high-priority thread waits on a lock held by a low-priority thread, and is effectively demoted to that thread's priority until it is released. Worse, a medium-priority thread can then preempt the low-priority holder, so the high-priority thread waits on work that is not even running.

Here is what can and cannot be removed with the tools so far:

```java
public final class Counter1 {
    private int value = 0;
    public synchronized int getValue() { return value; }
    public synchronized int increment() { return ++value; }
}
public final class Counter2 {
    private volatile int value = 0;
    public int getValue() { return value; }
    public synchronized int increment() { return ++value; }
}
```

The read's lock comes off, because `volatile` gives the [[java-memory-model|visibility guarantee]] a read needs. The increment's does not: `++value` is a read-modify-write, and volatile provides no atomicity across the three steps. So the lock survives on the write path, and the volatile has added its own per-access cost to the read path.

## Compare and swap

The hardware has an instruction the language does not expose directly:

$$
\mathrm{CAS}(\text{location},\; \text{expected},\; \text{new})
$$

It **atomically** compares the contents of a memory location against an expected value, writes the new value if they match, and returns whether the swap happened. One instruction, no lock, no blocking.

With it, the counter loses its last lock:

```java
public final class CASCounter {
    private volatile int value = 0;

    public int getValue() {
        return value;
    }
    public int increment() {
        while(true) {
            int current = getValue();
            int next = current + 1;
            if (compareAndSwap(current, next)) return next;
        }
    }

    // Wrapper for old sun microsystems implementation
    private static final Unsafe unsafe = Unsafe.getUnsafe();
    private static final int valueOffset;
    static {
        try {
            valueOffset = unsafe.objectFieldOffset(CASCounter.class.getDeclaredField("value"));
        } catch (Exception ex) { throw new Error(ex); }
    }
    private boolean compareAndSwap(int expectedVal, int newVal) {
        return unsafe.compareAndSwapInt(this, valueOffset, expectedVal, newVal);
    }
}
```

The shape here is the shape of every lock-free algorithm: **read, compute, attempt, retry**. This is **optimistic locking**, optimistic because it assumes nothing will interfere and simply detects it when something does.

The difference from a lock is not that contention disappears but that a failing thread is never *blocked*: it just goes round again. No thread can prevent the others from making progress by being slow, descheduled or dead, which is what "lock-free" means precisely.

:::note Not wait-free
Lock-free guarantees that *some* thread makes progress, not that every thread does. An unlucky thread can lose the race indefinitely. The stronger guarantee, where every thread finishes in a bounded number of steps, is **wait-free**, and it is much harder to achieve.
:::

## Atomics

Java wraps CAS in the `java.util.concurrent.atomic` classes, which support atomic arithmetic on `int` and `long`. For `float` and `double`, convert with `Double.doubleToRawLongBits()` and back with `Double.longBitsToDouble()`.

![A class diagram of java.util.concurrent.atomic under java.lang.Object: AtomicBoolean, the atomic arrays and field updaters, AtomicReference with its markable and stamped variants, and AtomicInteger, AtomicLong and the accumulators and adders under Number.](../../../assets/lock-free-programming/java-atomics.png)

```java
class AtomicInteger extends Number {
    AtomicInteger()
    AtomicInteger(int initialValue)
    boolean compareAndSet(int expect, int update)
    int incrementAndGet() int decrementAndGet()
    int getAndIncrement() int getAndDecrement()
    int addAndGet(int delta) int getAndAdd(int delta)
    int getAndSet(int newValue)
    int intValue() double doubleValue()
    long longValue() float floatValue()
    int get() void set(int newValue)
}
```

The counter, written by hand:

```java
public final class AtomicCounter {
    private final AtomicInteger value = new AtomicInteger(0);
    public int getValue() {
        return value.get();
    }
    public int increment() {
        while (true) {
            int oldValue = value.get();
            int newValue = oldValue + 1;
            if (value.compareAndSet(oldValue, newValue)) return newValue;
        }
    }
}
```

and the same thing, since the retry loop for this case is already provided:

```java
public final class AtomicCounter {
    private final AtomicInteger value = new AtomicInteger(0);
    public int getValue() {
        return value.get();
    }
    public int increment() {
        return value.incrementAndGet();
    }
}
```

### Atomic references

CAS works on one location, which is a real constraint as soon as an invariant spans two fields. A range with a lower and an upper bound, built from two atomics:

```java
public class NumberRange {
    private final AtomicInteger lower = new AtomicInteger(0);
    private final AtomicInteger upper = new AtomicInteger(0);

    public int getLower() { return lower.get(); }
    public void setLower(int newLower) {
        while (true) {
            int l = lower.get(), u = upper.get(); // get current values
            if (newLower > u) throw new IllegalArgumentException(); // check preconditions
            if (lower.compareAndSet(l, newLower)) return;
        }
    }
    // same for getUpper/setUpper
    public boolean contains(int x) {
        return lower.get() <= x && x <= upper.get();
    }
}
```

Each field is updated atomically and the class is still broken. From $(0, 10)$, let one thread call `setLower(5)` and another `setUpper(4)`. Both read the old state, both pass their precondition check against it, and both CAS successfully, leaving the range $(5, 4)$: an invariant violated with no individual operation having done anything wrong.

The fix is to make the invariant live in **one** location. Put both bounds in an immutable object and CAS the reference to it:

```java
public class NumberRange {
    private static class Pair {
        final int lower, upper; // lower <= upper
        Pair(int l, int u) { lower = l; upper = u; }
    }

    private final AtomicReference<Pair> values = new AtomicReference<>(new Pair(0,0));

    public int getLower(){ return values.get().lower; }
    public void setLower(int newLower){
        while(true) {
            Pair oldp = values.get();
            if(newLower > oldp.upper) throw new IllegalArgumentException(); // could also check preconditions in constructor
            Pair newp = new Pair(newLower, oldp.upper);
            if(values.compareAndSet(oldp, newp)) return; // uses == comparison, which is why should work with immutable
        }
    }
}
```

Now a conflicting update changes the reference, the CAS fails, and the loser retries against the new state.

:::warning `compareAndSet` compares references, and the JVM interns small integers
`AtomicReference.compareAndSet` uses `==`, reference identity, not `equals`. That is what makes the immutable-`Pair` pattern above work, and it is also a trap:

```java
static AtomicReference<Integer> as;
public static void main(String[] args) throws Exception {
    new Thread(() -> {
        as = new AtomicReference<>(1);
        as.compareAndSet(1,2);
    }).start();

    new Thread(() -> System.out.println(as.get())).start();
}
```

The expected outputs are a `NullPointerException` or $1$: the literal $1$ is autoboxed twice, in the constructor and in the `compareAndSet`, so with reference comparison the swap should fail. It does not. `Integer.valueOf` caches small values, so both boxes are the *same* object, the CAS succeeds, and $2$ is a possible output.

The example is doubly unsafe, since `as` is a non-volatile static with no happens-before edge to the reading thread either.
:::

### The ABA problem

CAS asks "is this still the value I read?", which is not the same question as "has nothing happened since?".

If a location goes $A \to B \to A$ between a thread's read and its CAS, the CAS succeeds and the thread concludes nothing changed:

1. thread $T_1$ reads value $A$;
2. $T_1$ is descheduled;
3. $T_2$ changes the value to $B$ and back to $A$;
4. $T_1$ resumes, sees $A$, and proceeds on a false assumption.

For a counter this is harmless. For anything where $A$ is a *reference* it can be fatal, since the node at that address may have been popped, freed and reallocated in between.

The fix is to give the location a version. `AtomicStampedReference` holds a reference and an integer stamp, and swaps both in one atomic operation:

```java
public class AtomicStampedReference<V> {
    public AtomicStampedReference(V ref, int stamp) { ... }
    public V getReference() { ... } // returns reference
    public int getStamp() { ... } // returns stamp
    public V get(int[] stampHolder) { ... } // returns both
    public void set(V newReference, int newStamp) { ... }
    public boolean compareAndSet(V expectedReference, V newReference, int expectedStamp, int newStamp) { ... }
    public boolean attemptStamp(V expectedReference, int newStamp) { ... }
}
```

Incrementing the stamp on every write makes $A \to B \to A$ distinguishable from no change at all:

```java
private final AtomicStampedReference<Integer> account =
        new AtomicStampedReference<>(100, 0); // initial value=100 stamp=0

public int deposit(int funds) {
    int[] stamp = new int[1];
    while (true) {
        int oldValue = account.get(stamp);
        int newValue = oldValue + funds;
        int newStamp = stamp[0] + 1;
        if (account.compareAndSet(oldValue, newValue, stamp[0], newStamp)) {
            return newValue;
        }
    }
}
```

:::note The source's version does not compile
It writes the condition as `if(account.compareAndSet(oldValue, newValue, stamp[0], newStamp);)`, with a stray semicolon inside the parentheses and no body, so the loop never terminates and the method returns nothing. Completed above.
:::

## Non-blocking data structures

With atomic references, data structures follow.

### Stack

A stack is the easy case, because a push and a pop both touch exactly one place, the head.

```java
public class ConcurrentStack<E> {
    private static class Node<E> {
        public final E item;
        public Node<E> next;
        public Node(E item) { this.item = item; }
    }

    final AtomicReference<Node<E>> head = new AtomicReference<>();

    public void push(E item) {
        Node<E> newHead = new Node<E>(item);
        while(true) {
            Node<E> oldHead = head.get();
            newHead.next = oldHead;
            if (head.compareAndSet(oldHead, newHead)) return;
        }
    }
    public E pop() {
        while(true) {
            Node<E> oldHead = head.get();
            if (oldHead == null) throw new EmptyStackException();
            Node<E> newHead = oldHead.next;
            if(head.compareAndSet(oldHead, newHead)) {
                return oldHead.item;
            }
        }
    }
}
```

Both methods are the same read-compute-attempt-retry loop. Note that this stack is the textbook home of the ABA problem: a popped node that is later pushed back can make a concurrent pop link the head to a stale `next`.

### Queue

A queue is harder, because a queue has two ends and an insertion has to touch both. A **dummy node** is used so that head and tail are never null, which leaves the tail in one of three states:

- pointing at the dummy, the same node as the head, meaning the queue is empty;
- pointing at the last element, the consistent state;
- pointing at the second-to-last element, which happens only in the middle of an insertion.

That third state is the trick. An insertion is two CASes, one to link the new node and one to advance the tail, and it cannot be one atomic step. So any thread that finds the tail lagging **helps** by advancing it before doing its own work, which is what keeps the structure lock-free: an insertion left half-finished by a descheduled thread is completed by whoever arrives next.

```java
public class ConcurrentQueue<E> {
    private static class Node<E> {
        final E item;
        final AtomicReference<Node<E>> next;
        public Node(E item, Node<E> next) {
            this.item = item;
            this.next = new AtomicReference<Node<E>>(next);
        }
    }

    private final Node<E> dummy = new Node<E>(null, null);
    private final AtomicReference<Node<E>> head = new AtomicReference<Node<E>>(dummy);
    private final AtomicReference<Node<E>> tail = new AtomicReference<Node<E>>(dummy);

    public boolean put(E item) {
        Node<E> newNode = new Node<E>(item, null);
        while (true) {
            Node<E> curTail = tail.get();
            Node<E> tailNext = curTail.next.get();
            if (tailNext != null) {
                // Queue in intermediate state, advance tail
                tail.compareAndSet(curTail, tailNext);
            } else {
                // In consistent state, try inserting new node
                if (curTail.next.compareAndSet(null, newNode)) {
                    // Insertion succeeded, try advancing tail
                    tail.compareAndSet(curTail, newNode);
                    return true;
                }
            }
        }
    }

    public E pop() {
        while (true) {
            Node<E> oldHead = head.get();
            Node<E> newHead = oldHead.next.get();
            if (newHead == null) throw new EmptyQueueException();
            if (head.compareAndSet(oldHead, newHead)) {
                return newHead.item;
            }
        }
    }
}
```

:::warning Two things fixed in the source's queue
Its `put` is missing two closing braces, so it does not compile.

Its `pop` is wrong in a way that compiles. It tests `oldHead == null` for emptiness and returns `oldHead.item`, but `oldHead` is the **dummy**, whose item is `null` by construction, and the head is never null because the dummy is always there. The dequeue has to return the item of the node *after* the head, and that node then becomes the new dummy, which is what the version above does.
:::
