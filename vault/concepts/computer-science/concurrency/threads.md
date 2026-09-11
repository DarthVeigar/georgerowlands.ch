---
title: Threads
type: concept
created: 2026-09-11
updated: 2026-09-11
tags: [theory, reference]
status: draft
sources: ["src:7b22498575"]
---

# Threads

> A thread is a flow of control. Several of them in one address space is both the point and the problem.

## Processes and threads

A **process** is an executable program loaded into memory. The kernel gives it its own logical address space, which is isolated from every other process, and switching between processes is expensive precisely because that isolation has to be swapped in and out. Processes communicate through signals, interprocess communication, files or sockets, all of which cross a boundary deliberately.

A **thread** is a single sequential flow running *inside* a process's address space, which it shares with the other threads of that process. Each thread has its own execution context, in particular its own call stack and registers, but the heap is common.

![A JVM process containing several threads, each with its own stack and program counter, all sharing one heap and method area.](../../../assets/threads/jvm-process.png)

That sharing is the whole difference. Threads communicate through **shared memory**, which is cheap, immediate, and requires no serialization, and which is also dangerous enough that the rest of this track exists to manage it.

## Threading models

A threading model says who is responsible for managing threads, and the naming counts user threads against kernel threads.

- **1:1, kernel-level.** Every thread is a kernel thread, scheduled by the kernel onto available CPUs. Threads can run on different processors, and every context switch and blocking call goes through the kernel. Most current JVM implementations work this way.
- **N:1, user-level.** Threads are created and scheduled by a runtime library without the kernel knowing, so-called **green threads**. Context switching is very cheap and the scheduling can be tailored to the application, but the kernel sees one thread, so they cannot be spread across processors, and one blocking system call blocks all of them.
- **M:N, hybrid.** Many user-level threads are multiplexed onto a smaller set of kernel threads, aiming for cheap switching *and* real parallelism, at the cost of a much more complicated runtime.

![Three diagrams showing user threads mapped one-to-one onto kernel threads, many-to-one onto a single kernel thread, and many-to-many onto a smaller set of kernel threads.](../../../assets/threads/threading-models.png)

:::note Which way round the ratio reads
The source writes the user-level model as "1:n". The conventional notation counts user threads first, so the same model is normally written N:1, many user threads on one kernel thread, and the source's ordering reads it the other way. The hybrid case is M:N under either convention, which is why it does not give the ordering away.
:::

## Scheduling

**Scheduling** is the allocation of CPU time to threads, and it is the kernel's job. It also has to ensure each processor runs at most one thread at any instant.

### Cooperative

Under **cooperative** scheduling a thread keeps the processor until it voluntarily gives it up. The scheduler never interrupts.

![A timeline of threads on one processor, each running until it explicitly yields before the next begins.](../../../assets/threads/scheduling-cooperative.png)

This is simple and the switch points are predictable, which makes reasoning about interleavings much easier. It also means a thread that never yields, by design or by bug, hogs the processor and can lock out everything else.

### Preemptive

Under **preemptive** scheduling the kernel can interrupt a running thread at any point and switch to another.

![A timeline of threads on one processor, each interrupted mid-execution by the scheduler and resumed later.](../../../assets/threads/scheduling-preemptive.png)

No thread can monopolize the processor, at the cost of a switch being possible *anywhere*, including between the read and the write of what looks like a single statement. That is the assumption everything on [[locking]] is built around. Java leaves the choice to the implementation, and in practice preemptive scheduling is what is used.

## Threads in Java

A Java program starts in `main`, on the initial **main thread**, which is a non-daemon thread. The work a thread performs is expressed through the functional interface `Runnable`:

```java
interface Runnable {
    void run();
}
```

The `Thread` class represents a thread, takes a `Runnable`, and implements `Runnable` itself:

```java
class Thread implements Runnable {
    Thread(Runnable target){...}
    Thread(Runnable target, String name){...}

    void run(){...}
    void start(){...}
    void join(){...}
    void join(long millis){...}
    static void sleep(long millis){...}
    static void yield(){...}
    void setDaemon(boolean b){...}
    void setPriority(int newPriority){...}
}
```

The distinction that catches everyone once: **`start()` creates a new thread** and arranges for `run()` to execute on it, returning immediately. Calling `run()` directly just calls a method on the current thread and starts nothing.

There are several ways to supply the work, in increasing order of preference:

```java
class ThreadExamples {
    // Extending Thread
    static class MyThread extends Thread {
        public void run() {
            System.out.println("MyThread running");
        }
    }

    // Anonymous subclass of Thread
    static Thread thread = new Thread() {
        public void run() {
            System.out.println("Anonymous MyThread running");
        }
    };

    // Implementing Runnable
    static class MyRunnable implements Runnable {
        public void run() {
            System.out.println("MyRunnable running");
        }
    }

    // Anonymous implementation of Runnable
    Runnable myRunnable = new Runnable() {
        public void run() {
            System.out.println("Anonymous MyRunnable running");
        }
    };

    // Lambda runnable
    static Runnable lambdaRunnable = () -> System.out.println("Lambda Runnable running");

    public static void main(String[] args) {
        MyThread t1 = new MyThread();
        Thread t2 = new Thread(new MyRunnable());
        Thread t3 = new Thread(lambdaRunnable);
        Thread t4 = new Thread(() -> System.out.println("Inline Lambda Runnable running"));
        t1.start();
        t2.start();
        t3.start();
        t4.start();
        // main waits for all to finish before exiting
    }
}
```

Extending `Thread` is the shortest but conflates *what to do* with *where to run it*. Implementing `Runnable` separately keeps those apart, and since `Runnable` is a functional interface a lambda is usually the cleanest form.

The rest of the API:

- **`yield()`** hints to the scheduler that this thread is willing to give up the processor. It is a hint and may be ignored entirely.
- **`join()`** blocks the calling thread until the thread it is called on terminates. With a millisecond argument it gives up after that long.
- **`setDaemon()`** marks a thread as a daemon or a user thread, and must be called before the thread is started, since the type cannot change while it runs. When only daemon threads remain the JVM exits, taking them with it. Daemons are for background work that must not keep the program alive.
- **priority** is an integer from $1$ to $10$, with $10$ highest. The JVM is free to implement priorities however it likes, including ignoring them.

![The Java thread state machine, with new, runnable, blocked, waiting, timed waiting and terminated, and the transitions between them.](../../../assets/threads/java-thread-states.png)

### Exceptions do not cross threads

An exception thrown inside a thread can be caught and handled there. If it is not, the thread terminates, and that is all that happens: the exception does not propagate to whoever started or joined the thread.

```java
public static void main(String[] args) throws Exception {
    Thread t = new Thread(() -> {
        int value = 1 / 0;
    });
    t.start();
    t.join();
    System.out.println("Main continues");
}
```

`join()` returns normally and `main` carries on as though nothing went wrong. A thread that dies of an exception has still terminated, and terminating is exactly what `join()` waits for.

:::note The exception is reported, not lost
The source says "the exception itself is lost". It does not reach the joining thread, which is the point being made and is right, but it is not silent either: the thread's uncaught exception handler runs, and the default prints the stack trace to `stderr`. A handler can be installed per thread with `setUncaughtExceptionHandler`, which is how a failure is actually turned into something the program can act on.
:::
