---
title: Coordination Primitives
type: concept
created: 2026-09-11
updated: 2026-09-11
tags: [theory, reference]
status: draft
sources: ["src:c9ca1ecf7b", "src:c1b83846b3", "src:456d2cfa64"]
---

# Coordination Primitives

> A [[locking|lock]] answers "may I touch this?". Everything here answers "is it time yet?".

A **synchronizer** is any object that coordinates the control flow of threads according to its own state. Locks are the simplest kind, and they only ever express exclusion. The primitives below express *waiting for a condition*, which is the other half of what concurrent programs need, plus the mechanism for giving up on a wait that will never end.

## Condition variables

A thread that needs a condition to hold before it can proceed has only bad options with a lock alone. Holding the lock and spinning burns a core and, worse, prevents anyone from establishing the condition. Releasing and retrying in a loop is polling.

A **condition variable** lets a thread suspend until another thread signals that something may have changed.

The standing example is a car park. Arriving at a full car park, you wait; when a car leaves, you want to be told, so you can go in.

```java
public class CarPark {
    private int spaces;
    public CarPark(int spaces) { this.spaces = spaces; }
    public synchronized void enter() {
        while(spaces == 0) {
            try { this.wait(); } // wait and releases lock
            catch (InterruptedException e) { }
        }
        spaces--;
    }
    public synchronized void exit() {
        spaces++;
        this.notifyAll(); // wakes up all threads for race to get the lock
    }
}
```

Three things make this work, and each is easy to get wrong.

**`wait()` and `notify()` are called on the lock object.** Since any object can be a monitor in Java, the methods live on `Object` itself. Calling `wait()` on an object whose monitor you do not hold throws.

**`wait()` releases the lock.** That is the whole point: a waiting thread must not block the thread that will satisfy the condition. On waking, it reacquires the lock before returning, and continues where it left off.

**The check is a `while`, never an `if`.** A thread returning from `wait()` knows only that it was woken, not that its condition holds. It may have been woken by a notification meant for a different condition, it may have been beaten to the last space by another thread between the notify and its reacquiring the lock, or it may be a **spurious wakeup**, which the specification explicitly permits. Re-checking in a loop is the only correct response.

### `notify` versus `notifyAll`

`notify()` wakes **one** waiting thread, chosen arbitrarily, which must then still compete for the lock. With no threads waiting it does nothing at all; a notification is not remembered.

`notifyAll()` wakes **all** of them to compete.

Which is safe depends on who is waiting:

- **uniform waiters**: every waiting thread is waiting for the same condition and any of them can proceed. `notify()` is fine;
- **one-in, one-out**: a notification enables at most one thread to continue.

When both hold, `notify()` is correct and cheaper, since it avoids waking $n$ threads for one opportunity, a thundering herd. When either fails, `notify()` can wake a thread that cannot proceed while the thread that could stays asleep, and the program stalls with no bug visible anywhere.

`notifyAll()` is safe in both cases and slower. Use it unless both conditions are clearly met.

### Building a blocking queue

A bounded buffer needs *two* conditions: consumers wait for not-empty, producers wait for not-full.

![A five-slot array with front at index 3 and rear at index 4, shown again as a ring so that the indices wrap around.](../../../assets/coordination-primitives/circular-buffer.png)

The tempting structure is one monitor for mutual exclusion plus one object per condition:

```java
public class Queue {
    private final static int SIZE = 10;
    private Object[] buf = new Object[SIZE];
    private int tail = 0, head = 0;

    private Object notEmpty = new Object();
    private Object notFull = new Object();

    public synchronized Object dequeue() {
        while (tail == head) { // while empty
            synchronized (notEmpty) {
                try { notEmpty.wait(); } catch (Exception e) {}
            }
        }
        synchronized (notFull) { notFull.notify(); }
        Object e = buf[head]; head = (head + 1) % SIZE;
        return e;
    }
    public synchronized void enqueue(Object c) {
        while ((tail + 1) % SIZE == head) {
            synchronized (notFull) {
                try { notFull.wait(); } catch (Exception e) {}
            }
        }
        synchronized (notEmpty) { notEmpty.notify(); }
        buf[tail] = c;
        tail = (tail + 1) % SIZE;
    }
}
```

:::warning This deadlocks, and it is worth seeing why
`wait()` releases only the monitor of **the object it is called on**. `notEmpty.wait()` releases `notEmpty` and keeps the `this` monitor that the `synchronized` method acquired on entry.

So a consumer that finds the queue empty goes to sleep still holding `this`. Every producer blocks at the entry to `enqueue`, which is synchronized on the same `this`. Nobody can ever add an element, nothing ever notifies `notEmpty`, and the queue is dead from the first empty `dequeue`.

The bug is structural, not a typo: a monitor gives one lock and one wait set, so several conditions under one lock simply cannot be expressed with `wait`/`notify` on separate objects. The honest version with a monitor uses one lock, `this`, waits on it for both conditions, and calls `notifyAll()`, accepting the wasted wakeups. The version below is the better answer.
:::

`Lock` fixes this by separating the two roles. One lock, as many `Condition` objects as there are conditions, each with its own wait set, and awaiting any of them releases **the lock**:

```java
public class Queue {
    private final static int SIZE = 10;
    private final Object[] buf = new Object[SIZE];
    private int tail = 0, head = 0;

    private final Lock lock = new ReentrantLock();
    private final Condition notEmpty = lock.newCondition();
    private final Condition notFull = lock.newCondition();

    public Object dequeue() {
        lock.lock();
        try {
            while (tail == head) { // while empty
                try { notEmpty.await(); } catch (Exception e) {}
            }
            Object e = buf[head]; head = (head + 1) % SIZE;
            notFull.signal(); return e;
        } finally { lock.unlock(); }
    }
    public void enqueue(Object c) {
        lock.lock();
        try {
            while ((tail + 1) % SIZE == head) {
                try { notFull.await(); } catch (Exception e) {}
            }
            buf[tail] = c; tail = (tail + 1) % SIZE;
            notEmpty.signal();
        } finally {
            lock.unlock();
        }
    }
}
```

Now `signal()` on a condition wakes only threads waiting for *that* condition, so the "uniform waiters" requirement holds per condition and the cheap wakeup is correct. This is the reason `Condition` exists.

## The standard synchronizers

Everything above can be built by hand. In practice the library already has it.

### Semaphore

A **semaphore** holds a count of **permits**. `acquire()` takes one, blocking while none are available; `release()` returns one. It is the tool for limiting how many threads may use a resource at once.

```java
public class Semaphore {
    public Semaphore(int permits) {...}
    // acquires a permit, blocking until one is available, or the thread is interrupted.
    public void acquire() throws InterruptedException {...}
    // acquires a permit, blocking until one is available.
    public void acquireUninterruptibly() {...}
    public void release() {...}
}
```

![A semaphore initialized with 2 permits: T1 and T2 each acquire, taking the count to 1 and then 0, so T0's acquire waits until T1 releases.](../../../assets/coordination-primitives/semaphore.png)

The car park is exactly this, with the counting done for you:

```java
class SemaphoreCarPark implements CarPark {
    private final Semaphore s;
    public SemaphoreCarPark(int places) {
        s = new Semaphore(places);
    }
    public void enter() {
        s.acquireUninterruptibly();
        log("enter carpark");
    }
    public void exit() {
        log("exit carpark");
        s.release();
    }
}
```

A **binary semaphore**, one permit, works as a lock:

```java
class SemaphoreLock {
private final Semaphore mutex = new Semaphore(1);
    public void lock() { mutex.acquireUninterruptibly();}
    public void unlock() { mutex.release(); }
}
```

with two differences from a real lock, and they follow from a semaphore being a *count* with no notion of ownership. It is **not reentrant**, so a thread that takes it twice deadlocks against itself. And **any thread can release it**, not only the one that acquired it. The first is a hazard; the second is occasionally the feature, since it is what lets a semaphore signal between threads at all.

### Read-write lock

One lock for both reading and writing serializes readers against each other for no reason: concurrent readers cannot interfere. A **read-write lock** is a pair of locks over the same state, where the read lock may be held by many threads at once and the write lock by exactly one, with the two mutually exclusive. So at any moment the state is either being read by any number of threads or written by one.

```java
public interface ReadWriteLock {
    Lock readLock(); // allows for concurrent reads
    Lock writeLock(); // writes are exclusive
}
```

![T1 and T2 both take the read lock concurrently; T0's write lock waits until both readers unlock, then holds exclusively while T1's next read lock waits.](../../../assets/coordination-primitives/read-write-lock.png)

```java
class KeyValueStore {
    private final Map<String, Object> m = new TreeMap<>();
    private final ReadWriteLock rwl = new ReentrantReadWriteLock();
    private final Lock r = rwl.readLock();
    private final Lock w = rwl.writeLock();
    public Object get(String key) {
        r.lock(); try { return m.get(key); } finally { r.unlock(); }
    }
    public Set<String> allKeys() {
        r.lock(); try { return new HashSet<>(m.keySet()); } finally { r.unlock(); }
    }
    public void put(String key, Object value) {
        w.lock(); try { m.put(key, value); } finally { w.unlock(); }
    }
    public void clear() {
        w.lock(); try { m.clear(); } finally { w.unlock(); }
    }
}
```

Note that `allKeys` copies the key set inside the read lock rather than returning a view, because a view would be read after the lock was released.

This pays off only when reads dominate and are long enough to matter; the bookkeeping is more expensive than a plain lock, and a write-heavy workload is slower with it than without.

### Countdown latch

A **`CountDownLatch`** holds a count and releases every waiting thread when it reaches zero. It is one-shot: once open it stays open, and there is no way to reset it.

```java
public class CountDownLatch {
    public CountDownLatch(int count) {...}
    // Causes the current thread to wait until the latch has counted down to zero
    public void await() {...}
    // Decrements the count, releasing all waiting threads if the count reaches zero.
    public void countDown() {...}
    public long getCount() {...}
}
```

Two uses, which are the same object read in opposite directions.

A latch counting $1$ is a **starting gun**: every worker calls `await()`, and one thread fires them all at once with a single `countDown()`.

![A latch initialized to 1: T1 and T2 both await, then T0's single countDown takes the count to 0 and both proceed.](../../../assets/coordination-primitives/countdown-latch-gate.png)

A latch counting $n$ is a **completion signal**: one thread calls `await()` while $n$ workers each `countDown()` as they finish.

![A latch initialized to 2: T0 awaits, then T1 and T2 each count down, and T0 proceeds when the count reaches 0.](../../../assets/coordination-primitives/countdown-latch-wait.png)

### Cyclic barrier

A **`CyclicBarrier`** makes a set of threads wait for each other at a common point. When the last one arrives, all are released together.

```java
public class CyclicBarrier {
    public CyclicBarrier(int nThreads) {...}
    public CyclicBarrier(int nThreads, Runnable barrierAction)
    public void await() {...}
}
```

![A barrier for 3 threads: T1, T2 and T0 each await, the count falls to 0, the barrier resets to 3 and all three are released together.](../../../assets/coordination-primitives/cyclic-barrier.png)

The differences from a latch are the whole reason both exist. A barrier is **cyclic**: it resets after tripping, so the same object serves round after round, which is what an iterative parallel algorithm needs between phases. And the threads that wait are the same threads that trip it, rather than one party waiting on another. The optional `barrierAction` runs once per round, on the last thread to arrive, before anyone is released, which is where the between-phases bookkeeping goes.

### Exchanger

An **`Exchanger`** pairs up two threads and swaps an object between them. Each calls `exchange` with what it is giving and receives what the other gave; both block until both have arrived.

```java
public class Exchanger<T> {
    public T exchange(T t) {...}
}
```

![T1 calls exchange(x) and waits; T0 calls exchange(y); T0 receives x and T1 receives y.](../../../assets/coordination-primitives/exchanger.png)

The use is buffer recycling in a producer-consumer pair: the producer hands over a full buffer and gets an empty one back to fill, so two buffers circulate forever with no allocation.

### Blocking queue

A **`BlockingQueue`** is a queue whose `take()` waits while it is empty and whose `put()` waits while it is full.

```java
public interface BlockingQueue<E> extends Queue<E> {
    E take() throws InterruptedException;
    void put(E e) throws InterruptedException;
    ...
}
```

![A capacity-2 queue: T1's take waits on the empty queue until T0 puts a; then T0 puts b and c, is blocked putting d until T1 takes b, leaving c and d.](../../../assets/coordination-primitives/blocking-queue.png)

This is the workhorse, and it is the bounded-buffer implementation above with the details handled. Its usual home is the **producer-consumer** pattern:

![A producer looping and pushing items into a BlockingQueue, with one or more consumers looping and taking items out of it.](../../../assets/coordination-primitives/producer-consumer.png)

Producers and consumers never refer to each other, only to the queue, which decouples them completely and lets either side be scaled independently. The **bound** is the part that is easy to overlook and is doing real work: it applies backpressure, so a fast producer is throttled by a slow consumer instead of exhausting memory.

## Interruption

Every primitive above can block forever if its condition never arrives. Something has to be able to say "stop waiting".

`Thread.stop()` exists and is deprecated as unsafe. It makes the target thread throw immediately, wherever it is, releasing every monitor it holds. Objects halfway through an update become visible to other threads in that broken state, with no way to know it happened. There is no safe way to use it.

### The interrupt flag

Instead, every thread carries a boolean **interrupted** flag, and interruption is cooperative.

Calling `interrupt()` on a thread sets its flag. What happens then depends on what the thread is doing:

- if it is **blocked** in `wait()`, `sleep()` or `join()`, the flag is **cleared** and an `InterruptedException` is thrown at the blocking call;
- if it is **running**, the flag is simply set, and it is up to the code to notice.

The flag is read with `isInterrupted()`. The static `Thread.interrupted()` reads **and clears** it, returning the previous value. And if the flag is already set, the *next* `wait()`, `sleep()` or `join()` throws immediately rather than blocking.

```java
public static void main(String args[]) {
    Thread.currentThread().interrupt(); // true
    System.out.println(Thread.interrupted()); // prints true, now false
    try {
        Thread.sleep(1000);
        System.out.println("ok1"); // prints
    } catch (InterruptedException e) {
        System.out.println("IE: " + Thread.currentThread().isInterrupted());
    }
    Thread.currentThread().interrupt(); // true
    System.out.println(Thread.currentThread().isInterrupted()); // prints true
    try {
        Thread.sleep(1000);
        System.out.println("ok2"); // doesn't print
    } catch (InterruptedException e) {
        System.out.println("IE: " + Thread.currentThread().isInterrupted()); // prints false
    }
}
```

The last line is the one to notice: inside the handler the flag is already **false**, because throwing the exception consumed it. An interruption that is caught and not rethrown or restored has been swallowed, and nothing upstream can tell it happened.

:::note `stop()` is an instance method
The source calls `Thread.stop()` "the static function". It is an instance method, called on the thread being stopped, which is what lets it affect a thread other than the caller.
:::

### Handling `InterruptedException`

Three responses, and the choice is a real decision rather than boilerplate.

**Ignore** it, legitimately, when the thread's `interrupt()` is known never to be called, or when the work must not be interruptible.

```java
try {
    wait();
} catch (InterruptedException e) {
    //ignore
}
```

**Propagate** it up the call stack, doing any cleanup needed first. This is the default choice: the caller knows what cancellation means for its own work and this method does not.

```java
public synchronized void foo() throws InterruptedException {
    ...
    try {
        wait(); // wait until not full
    } catch ( InterruptedException e ) {
        /* some cleanup */
        throw e;
    }
    ...
}
```

**Defer** it when propagation is impossible, which most often means inside a `Runnable`, whose `run()` cannot declare a checked exception. Restore the flag so that code higher up the stack can act on it:

```java
try {
    wait();
} catch (InterruptedException e) {
    // Restore the interrupted status
    Thread.currentThread().interrupt();
}
```

What is not on the list is catching it and doing nothing, which is what an empty catch block amounts to, and which destroys the only evidence that cancellation was requested.

### The lost wakeup

Interruption and notification interact badly, in a way that is worth knowing before it is met in the wild.

A `notify()` hands the notification to exactly one waiting thread. If that thread is interrupted at the same moment, it leaves `wait()` by throwing instead of by being notified, and the notification goes with it. The notifier has no way to tell.

1. threads $t_1$ and $t_2$ are both in `wait()`;
2. $t_3$ calls `notify()`, and $t_1$ is selected;
3. $t_4$ interrupts $t_1$;
4. $t_1$'s `wait()` throws `InterruptedException`, so $t_1$ never processes the notification;
5. $t_2$ is never woken, and everyone stalls.

The fix is to pass the notification on before leaving:

```java
catch (InterruptedException e) {
    notify();
    throw e;
}
```

or to sidestep it entirely by using `notifyAll()`, which is another instance of the general rule that `notify()` is an optimization to be applied only when its preconditions are genuinely met.
