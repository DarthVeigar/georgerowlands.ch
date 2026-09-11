---
title: Safe Object Sharing
type: concept
created: 2026-09-11
updated: 2026-09-11
tags: [theory, reference]
status: draft
sources: ["src:b074da8ed2"]
---

# Safe Object Sharing

> The cheapest synchronization is the kind you do not need.

[[locking]] and [[lock-free-programming]] both manage *shared mutable* state. Removing either adjective removes the problem instead:

- make the shared object **immutable**, so there is no inconsistent state to observe;
- make the state **not shared**, so no two threads can see the same object.

## Immutable objects

Immutability is straightforward in principle and has one subtlety that matters enormously: **how the object becomes visible**. A half-initialized object is just as broken as a mutated one.

```java
// immutable
final class Account {
    private int balance;
    public Account(int balance) {
        this.balance = balance;
    }
    public String toString() { return "" + balance; }
}
class Company {
    private Account account = null;
    public Account getAccount() { // lazy initialization
        if(account == null) account = new Account(10000);
        return account;
    }
}
```

`Account` never changes after construction, and this is still unsafe. With two threads both calling `company.getAccount().toString()`, the result is not guaranteed to be $10000$: it can be $0$.

The reason is the same as on [[java-memory-model|double-checked locking]]. `account = new Account(10000)` is an allocation, a constructor, and an assignment, and without a happens-before edge the second thread may see the assigned reference before it sees the constructor's write to `balance`. It reads a fully allocated object whose field is still at its default.

One fix is to publish through a `volatile` field:

```java
class Company {
private volatile Account account = null; // safe publication
    public Account getAccount() {
        if(account == null) account = new Account(10000);
        return account;
    }
}
```

Everything the constructor wrote precedes the volatile write in program order, so a thread that reads a non-null `account` sees all of it.

This works and it is heavy-handed. `volatile` costs on **every** access, forever, and the guarantee is only needed for the first one.

### `final` fields

The JMM has a rule for exactly this: **the values a constructor assigns to `final` fields are guaranteed visible to any thread that sees a reference to the object.** No volatile, no lock, no cost after construction.

```java
class Account {
    private final int balance;
    public Account(int balance) { this.balance = balance; }
    public String toString() { return "" + balance; }
}
```

The guarantee extends through references: if a `final` field holds a reference, everything reachable through it at the end of the constructor is visible too.

So `final` is not decoration. It is the mechanism that makes immutable objects safe to hand between threads without any synchronization at all, and it is the single strongest argument for declaring fields final by default.

:::warning Initialization safety requires the object to be finished
The guarantee applies only if the object is accessed *after* it is fully constructed, which means `this` must not escape during construction. Three ways it commonly does:

- **publishing an inner class instance.** A non-static inner class holds a hidden reference to its enclosing instance, so registering an event listener from the constructor publishes the enclosing object too, half-built;
- **starting a thread in the constructor.** The new thread almost always receives `this`, explicitly as a constructor argument or implicitly because the `Runnable` is an inner class. It can then observe the owner before the owner exists;
- **calling an alien method from the constructor.** Any method whose behaviour the class does not fully control, one in another class or an overridable one, may hand `this` anywhere. An overridable method called from a constructor also runs on a subclass whose own fields are not yet initialized.

Create the object first, publish it second.
:::

:::note Visibility is not the only race here
Making `account` volatile fixes what the source is demonstrating, and leaves a second problem the source does not mention: two threads can both pass the `account == null` test and both construct an `Account`. One reference wins and the other is discarded.

For an immutable value object nobody can tell, which is why the pattern is acceptable here. It stops being acceptable the moment construction has a side effect or the identity of the instance matters, and the fix is then the double-checked locking on [[java-memory-model]], or a static holder class.
:::

## Thread confinement

The other route is to stop sharing.

Java's `DateFormat` is [documented as not thread-safe](https://docs.oracle.com/javase/7/docs/api/java/text/DateFormat.html), and the documentation's own advice is to use a fresh instance per call or one instance per thread.

```java
public class BadFormatter {
    private static final SimpleDateFormat sdf = new SimpleDateFormat();
    public static String format(Date d) {
        return sdf.format(d);
    }
}
public class GoodFormatter {
    public static String format(Date d) {
    SimpleDateFormat sdf = new SimpleDateFormat();
        return sdf.format(d);
    }
}
```

`BadFormatter` shares one mutable formatter across every caller. `GoodFormatter` is correct, because a local is confined to the thread executing the method, and it pays for a new formatter on every call, which is not cheap.

`ThreadLocal` gets both: one instance per thread, reused across that thread's calls.

```java
class ThreadLocal<T> {
    public T get();
    public void set(T value);
    protected T initialValue();
    public void remove();
}
```

```java
class ThreadLocalFormatter {
    private static ThreadLocal<SimpleDateFormat> local = ThreadLocal.withInitial(() -> new SimpleDateFormat());
    public static String format(Date d) {
        return local.get().format(d);
    }
}
```

A thread-local variable gives each thread its own copy of the value. Beyond performance, it is also a way of passing state down a call stack without threading an extra parameter through every method, which is how request contexts and transaction handles are usually carried.

:::warning `remove()` exists for a reason
On a pool whose threads outlive the work they run, and every thread pool is such a pool, a `ThreadLocal` keeps its value alive as long as the thread lives. That is a memory leak, and with a context classloader involved it can hold a whole application's classes. Whatever sets a thread-local on a pooled thread should clear it in a `finally`.
:::

### `ThreadLocalRandom`

`java.util.Random` **is** thread-safe, and that is precisely its problem under concurrency: it is thread-safe by using a single atomic seed, so every thread sharing an instance contends on that one location, and [thread contention](https://stackoverflow.com/questions/1970345/what-is-thread-contention) makes it slow.

`ThreadLocalRandom` is the answer, a per-thread generator with no shared seed:

```java
ThreadLocalRandom.current().nextInt() // current returns the current thread's ThreadLocalRandom instance
```

Correct and uncontended, which is the same trade as the formatter above: the fastest way to make shared state safe is usually to stop sharing it.
