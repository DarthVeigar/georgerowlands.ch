---
title: Java Memory Model
type: concept
created: 2026-09-11
updated: 2026-09-11
tags: [theory, reference]
status: draft
sources: ["src:f18b711820"]
---

# Java Memory Model

> [[locking|Mutual exclusion]] is only half the problem. The other half is that a write by one thread may simply never be seen by another.

The **Java Memory Model** is the part of the specification that says what the JVM guarantees about concurrency. It answers three questions:

- **visibility**: when does a write to a variable become visible to other threads?
- **atomicity**: which operations happen all at once?
- **ordering**: under what circumstances can the effects of operations appear out of order to some thread?

Without such a model there is nothing to reason about, since the compiler, the JIT and the CPU are all permitted to rearrange work as long as a *single* thread cannot tell.

## Why a memory model is needed at all

A modern CPU does not talk to main memory directly. It has registers and several levels of cache, because the latency difference is enormous: a register access is a fraction of a nanosecond, an L1 hit a few, and a main memory access on the order of a hundred. [This comparison](https://gist.github.com/hellerbarde/2843375) makes the scale vivid.

![A CPU with several cores, each with its own registers and L1 and L2 caches, above a shared L3 cache and main memory.](../../../assets/java-memory-model/cpu-memory-layout.png)

The consequence is that the same variable can exist in several places at once, at different values. Threads share main memory, but each core has its own caches, so there can be inconsistency between what two threads believe a variable holds, with neither of them wrong from its own point of view.

Consider two threads, with `x` and `y` both starting at zero:

![Thread 1 executes x = 1 then b = y; thread 2 executes y = 1 then a = x, after both x and y are initialized to 0.](../../../assets/java-memory-model/reordering-expected.png)

There are six interleavings, and inspecting them gives $(a, b)$ equal to $(1,0)$, $(1,1)$ or $(0,1)$. Whichever thread writes second must see the other's write.

Run it and $(0,0)$ comes out too.

![The same program with the compiler reordering thread 2's two statements, and separately with thread 1's write to x sitting in a cache that has not been flushed, both producing a = 0 and b = 0.](../../../assets/java-memory-model/reordering-observed.png)

Two independent mechanisms produce it. **Compiler reordering**: the two statements in a thread are independent of each other, so the compiler may swap them, and no single-threaded execution can tell. **Caching**: the write to `x` may sit in one core's cache while the other core reads a stale value from memory.

No amount of locking around the *wrong* thing fixes this, because nothing here is a race in the read-modify-write sense. The values are simply not where the other thread is looking.

## Happens-before

The JMM's answer is a relation called **happens-before** over actions such as reading and writing variables, acquiring and releasing monitors, and starting and joining threads.

If action $A$ *happens-before* action $B$, then the effects of $A$ are guaranteed visible to $B$. If there is no happens-before relation between them, **there is no guarantee at all** and any interleaving of their effects is legal, including the ones that look impossible.

That is the whole framework: to make a program correct, establish a chain of happens-before edges from every write to every read that must see it. The rules below are the edges available.

### Rule 1: program order

Each action in a thread happens-before every action that comes later in that thread's program order.

![One thread executing i = 5, j = 2, i = j and print(i), with a happens-before arrow linking each statement to the next, so the print sees 2.](../../../assets/java-memory-model/happens-before-1.png)

This is the rule that makes single-threaded code behave as written. Note what it does *not* say: it constrains only what this thread can observe, which is exactly why the compiler may still reorder the two independent statements above.

### Rule 2: monitors

Releasing a lock happens-before every subsequent acquisition of the **same** lock.

![One thread writing i = 5 inside a synchronized block on a lock object, with a happens-before arrow from its exit to another thread's entry to a synchronized block on the same lock, where the read sees 5.](../../../assets/java-memory-model/happens-before-2.png)

This is the rule that makes locks about more than mutual exclusion. Releasing a monitor flushes the thread's writes; acquiring it invalidates stale cached reads. A lock that excludes correctly but is not the *same* lock object on both sides provides neither.

### Rule 3: volatile

A write to a `volatile` field happens-before every subsequent read of that same field.

![One thread assigning 5 to a volatile int, with a happens-before arrow across to another thread's print of it, which sees 5.](../../../assets/java-memory-model/happens-before-3.png)

### Rule 4: thread start

A call to `start()` happens-before every action in the started thread.

![A thread setting i = 5, then constructing and starting a Thread, with a happens-before arrow from before the start into the new thread's print, which sees 5.](../../../assets/java-memory-model/happens-before-4.png)

So everything the parent did before starting the child is visible to the child. This is why passing data through a `Runnable`'s fields is safe.

### Rule 5: thread termination

Every action in a thread happens-before another thread detects that it has terminated, whether by returning from `join()` or by `isAlive()` returning false.

![A thread setting i = 5 and terminating, with a happens-before arrow from its termination to the joining thread's print, which sees 5.](../../../assets/java-memory-model/happens-before-5.png)

This is the counterpart of rule 4 and is what makes the results of a joined thread safe to read.

### Rule 6: transitivity

Happens-before is transitive: if $A$ happens-before $B$ and $B$ happens-before $C$, then $A$ happens-before $C$.

![One thread writing a plain j = 4 then a volatile i = 5, and another reading i then j; the volatile edge plus the two program-order edges chain together so the second thread sees both 5 and 4.](../../../assets/java-memory-model/happens-before-6.png)

Transitivity is what makes the other five rules compose, and it is the rule actually being used in most arguments: a write, then a lock release, then a lock acquisition, then a read.

## Volatile

A `volatile` field guarantees visibility. Reading one fetches a fresh value rather than a cached one; writing one flushes the thread's pending writes to memory. Volatile variables are, in effect, never cached.

That costs something on every access, and the cost is easy to underestimate: touching a volatile inside a loop can be more expensive than synchronizing the whole loop once.

What volatile buys, beyond the variable itself, is rule 3 plus rule 6. Everything written before a volatile write is visible to a thread that reads that volatile afterwards:

```java
class MyExchanger {
    private volatile Pair data = null;
    public String getPairAsString() {
        return data == null ? null : data.toString();
    }
    public boolean isReady() {
        return data != null;
    }
    public void setPair(Object first, Object second) {
        Pair tmp = new Pair();
        tmp.setFirst(first);
        tmp.setSecond(second);
        data = tmp; // guaranteed to have both
    }
}
```

The `Pair` is built in a local variable and only then published through the volatile field. A reader that sees a non-null `data` is guaranteed to see both of its fields set, because both writes precede the volatile write in program order. Publishing the object first and filling it in afterwards would guarantee nothing.

### Volatile also fixes assignment atomicity

Assignment of a `long` or a `double` is not guaranteed atomic, since an implementation may write it as two 32-bit halves, so another thread can observe a value that was never assigned. Declaring the field `volatile` makes the assignment atomic as well as visible.

## Double-checked locking

The classic case where all of this comes together: a lazily initialized, thread-safe singleton.

The straightforward version is correct and slow.

```java
public class Singleton {
    private static Singleton instance;
    public synchronized static Singleton getInstance() {
        if(instance == null) {
            instance = new Singleton();
        }
        return instance;
    }
    private Singleton() { /* initialization */ }
}
```

Every call pays for synchronization, forever, to guard an initialization that happens once.

The fix is to check before locking, and check again inside:

```java
public class Singleton {
    private volatile static Singleton instance;
    public static Singleton getInstance() {
        if(instance == null) {
            synchronized(Singleton.class) {
                if(instance == null) {
                    instance = new Singleton();
                }
            }
        }
        return instance;
    }
    private Singleton() { /* initialization */ }
    // other methods
}
```

The first check avoids the lock in the common case. The second is needed because two threads can pass the first check together, and only one of them may construct. And **`volatile` is not optional**: `instance = new Singleton()` is an allocation, a constructor call, and an assignment, and without a happens-before edge the assignment may become visible before the constructor's writes. A second thread would then take the fast path, see a non-null reference, and use a half-built object. This was a famously broken idiom for years for exactly that reason, and the volatile is the whole repair.

Related, and often simpler: [[safe-object-sharing]] covers what `final` fields guarantee, which removes the need for volatile in several of these situations.
