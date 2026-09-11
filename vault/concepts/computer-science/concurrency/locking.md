---
title: Locking
type: concept
created: 2026-09-11
updated: 2026-09-11
tags: [theory, math, reference]
status: draft
sources: ["src:54d8723cb9"]
---

# Locking

> `i++` is not one operation, and four threads doing it a hundred thousand times each do not add up to four hundred thousand.

## Interleavings

An **interleaving** is one possible order in which the statements of several [[threads]] could actually execute. Which interleaving happens is chosen by the scheduler, not by the program, and in a concurrent program the result can depend on that choice.

![Two threads' statements shown merged into several different global orders, each a valid interleaving of the same program.](../../../assets/locking/interleaving.png)

Here is the canonical demonstration:

```java
class Counter {
    private int i = 0;
    public void inc() { i++; }
    public int getCount() { return i; }
}
class R implements Runnable {
    private Counter c;
    public R(Counter c) { this.c = c; }
    public void run() {
        for (int i = 0; i < 100000; i++) {
            c.inc();
        }
    }
}
public class CounterTest {
    public static void main(String[] args) {
        Counter c = new Counter();
        Runnable r = new R(c);
        Thread t1 = new Thread(r); Thread t2 = new Thread(r);
        Thread t3 = new Thread(r); Thread t4 = new Thread(r);
        t1.start(); t2.start(); t3.start(); t4.start();
        try {
            t1.join(); t2.join(); t3.join(); t4.join();
        } catch (InterruptedException e) {}
        System.out.println(c.getCount());
    }
}
```

Four threads, a hundred thousand increments each, all joined before the result is printed, so $400000$. In practice it prints something like $108600$, and a different number the next time.

The reason is that `i++` is a **read, modify, write** sequence, and the scheduler may switch threads between any two CPU operations. Two threads that read the same value both write back the same incremented value, and one of the two increments simply disappears.

![A trace of two threads: A reads i as 42, B reads 42, both compute 43, and both write 43, so two increments leave i at 43.](../../../assets/locking/lost-update.png)

Atomicity cannot be assumed anywhere. Even a single assignment is not necessarily one instruction: writing a `double` or a `long` may be done as two 32-bit halves, so a reader can observe a value that was never written.

### Counting the interleavings

How bad is the problem? For $n$ threads each executing $m$ atomic instructions, the number of possible interleavings is

$$
\frac{(n \cdot m)!}{(m!)^n}
$$

which is the number of ways to shuffle the threads' instruction sequences together while keeping each thread's own order. Two threads of three instructions each give $6!/(3!)^2 = 20$. Raise it to four threads of three instructions and it is $12!/(3!)^4 = 369600$.

Testing cannot cover that space, and this is the argument for reasoning about concurrent code rather than running it until it looks fine.

## Race conditions

A **race condition** is when the result depends on the interleaving. The case that matters in practice is narrower and worth stating on its own: two or more threads access shared data and **at least one of them writes**. Readers alone are harmless; a single writer is enough to make the outcome depend on timing.

**Synchronization** is the general name for managing access to shared mutable data so that this cannot happen.

## Locks

A **lock**, or **mutex** from *mutual exclusion*, allows only one thread at a time into a region of code. That region is the **critical section**, and guarding it makes the whole section behave atomically, since no other thread can be inside it concurrently.

![The same trace with a lock: A takes the lock and completes 42 to 43 while B blocks, then B takes the lock and completes 43 to 44.](../../../assets/locking/lost-update-fixed.png)

This is a double-edged tool. Locking makes the program correct, and it makes the guarded section serial, which is the one thing concurrency was supposed to avoid. Every lock is a small piece of Amdahl's law's $1-p$.

### `synchronized`

Java's built-in mechanism has two parts: an **object serving as the lock** and a **block of code** it guards. A thread reaching the block acquires the lock if it is free, and otherwise waits. On exit the lock is released and the waiting threads race for it.

Omitting the lock object uses `this`, or the class object in a static context.

```java
class Counter {
    private int i = 0;
    private final Object lock = new Object();
    public synchronized void inc() { i++; }
    // OR public void inc() { synchronized(this){ i++; } }
    // OR public void inc() { synchronized(lock){ i++; } }
    public int getCount() { return i; }
}
```

:::warning Never lock on a string literal
[Section 3.10.5 of the Java Language Specification](https://docs.oracle.com/javase/specs/jls/se18/html/jls-3.html#jls-3.10.5) says that identical string literals in different classes in different packages refer to *the same* `String` object, because literals are interned. Locking on one therefore locks on an object shared with every other piece of code in the JVM that happens to use the same literal, including libraries, with [predictable consequences](https://stackoverflow.com/a/463437).
:::

:::info Synchronizing is not free
It adds `monitorenter` and `monitorexit` to the bytecode, and it constrains the compiler and the CPU, which can make fewer reorderings and fewer cached-value optimizations across the boundary.
:::

### Deadlock

A **deadlock** is a set of threads each holding a resource and waiting for one held by another, so none can proceed. Four conditions must all hold, and breaking any one of them prevents it:

- **mutual exclusion**: a resource is held exclusively;
- **hold and wait**: a thread requests further resources while holding others;
- **no preemption**: a resource is released only by the thread holding it;
- **circular wait**: two or more threads form a cycle, each waiting on the next.

![Two threads, each holding one lock and waiting for the other's, forming a cycle.](../../../assets/locking/deadlock.png)

#### Global lock ordering

The practical defence attacks **circular wait**. Deadlock needs a cycle, and a cycle needs some pair of locks taken in opposite orders somewhere among the threads. It need not be two threads: three threads taking x-then-y, y-then-z and z-then-x close a cycle with no two of them in direct conflict.

![Three threads taking nested locks as x-then-y, y-then-z and z-then-x, drawn as a directed cycle through x, y and z.](../../../assets/locking/lock-order-problem.png)

Impose a **global order** on the locks, lexicographic or by identity hash or anything else total, and require every thread to acquire in that order. A cycle would need some thread to acquire a lower lock while holding a higher one, which the rule forbids.

![The same three threads rewritten to take x, y and z in lexicographic order, so the wait-for graph has no cycle.](../../../assets/locking/lock-order-fixed.png)

### Reentrancy

`synchronized` is **reentrant**: a thread already holding a lock may acquire it again.

Java implements this with a counter per lock, starting at zero. The first acquisition records the owning thread and sets the counter to one; each further acquisition by that same thread increments it; each release decrements it; and the lock becomes available only when the counter returns to zero.

```java
synchronized f() { g(); }
synchronized g() {
    /* no deadlock */
    synchronized(x) {
        synchronized(x) { /* still no deadlock */ }
    }
}
```

Without reentrancy, a synchronized method calling another synchronized method on the same object would deadlock against itself, which would make `synchronized` almost unusable.

### `java.util.concurrent.locks`

Beyond `synchronized` there is an explicit `Lock` interface, which is more flexible in exchange for being manual.

```java
interface Lock {
    void lock() // Acquires the lock.
    void lockInterruptibly() // Acquires the lock unless the current thread is interrupted.
    Condition newCondition() // Returns a new Condition instance that is bound to this Lock instance.
    boolean tryLock() // Acquires the lock only if it is free at the time of invocation.
    boolean tryLock(long time, TimeUnit unit) // Acquires the lock if it is free within the given waiting time and the current thread has not been interrupted.
    void unlock() // Releases the lock.
}
```

The extras are what `synchronized` cannot do: `tryLock` to fail rather than block, a timeout, an interruptible acquisition, and a lock that can be released in a different scope from where it was taken.

That last freedom is also the hazard, since the release is no longer automatic. **The `unlock` must be in a `finally`**, or an exception inside the critical section leaks the lock permanently:

```java
Lock lock = ...;

lock.lock();
try {
    // access resources protected by this lock
}
finally {
    lock.unlock(); // by the same thread!
}
```

:::note The source's usage pattern would not work
It writes this pattern as the body of a `public synchronized void inc()` with `Lock lock = ...;` declared *inside* the method. A lock created per invocation is a different object each time and guards nothing, and the `synchronized` modifier makes the explicit lock redundant anyway. The lock has to be a field, shared by everyone it is meant to exclude, which is how it is written above.
:::

#### `ReentrantLock`

`ReentrantLock` implements `Lock` with the same semantics as `synchronized`, plus introspection that a monitor cannot offer:

- `int getHoldCount()`, the number of holds by the current thread;
- `Thread getOwner()`, the owning thread or `null`;
- `Collection<Thread> getQueuedThreads()`, the threads waiting to acquire;
- `int getQueueLength()`, an estimate of how many.

Its constructor also takes a **fairness** flag. A fair lock hands ownership to the longest-waiting thread, FIFO. An unfair lock lets the waiting threads race, which is how `synchronized` behaves. Fairness sounds strictly better and is not: it forces a context switch at every handoff, where an unfair lock can let a thread that is already running reacquire immediately, so unfair locks usually have far higher throughput.
