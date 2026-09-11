---
title: POSIX Threads
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [theory, reference]
status: draft
sources: ["src:ec17bf0d4e"]
---

# POSIX Threads

> [[threads|Threads]] in C, where nothing is hidden and the sharing is the whole point.

A thread does what a [[processes-and-signals|process]] does, with one decisive difference: threads of one process **share global memory**. Each has only its own stack for locals and call frames, so creating one costs nothing like the price of a whole new address space. Hence the name **lightweight process**.

That sharing is also why [[interprocess-communication|IPC]] between processes is awkward and expensive while communication between threads is a variable assignment, and why everything on [[locking]] then becomes necessary.

**Shared** between threads of a process:

- the PID and parent PID;
- open [[posix-file-io|file descriptors]];
- signal handlers;
- global memory.

**Private** to each thread:

- the thread ID;
- the signal mask;
- `errno`;
- the stack.

The API is **Pthreads**, POSIX threads, shipped with gcc and enabled by compiling with `-pthread`.

:::info Pthreads reports errors differently
Unlike most of the standard library, Pthreads functions do **not** return $-1$ and set the global `errno`. They return $0$ on success and **return the error number itself** on failure. So the idiom is `int err = pthread_create(...); if (err != 0) ...` and `strerror(err)`, not `perror`.

The source says they "return 0 on success and add the errno on failure", which garbles this: nothing is added to `errno`, the value *is* the return.
:::

## Creating threads

```c
int pthread_create(pthread_t *restrict thread,
                   const pthread_attr_t *restrict attr,
                   void *(*start_routine)(void *),
                   void *restrict arg);
```

- **`thread`** is an output parameter, filled in with the new thread's identifier;
- **`attr`** carries thread attributes; `NULL` takes the defaults;
- **`start_routine`** is the function to run;
- **`arg`** is passed to it, cast to `void *`. For several arguments, pass a pointer to a struct.

```c
int pthread_join(pthread_t thread, void **retval);
```

`pthread_join` blocks until the named thread terminates, optionally collecting its return value.

```c
#include <stdio.h>
#include <pthread.h>

void *foo(void *arg)
{
    printf("foo ID: %ld\n", pthread_self());
    pthread_exit(NULL);
}

int main(void)
{
    printf("main ID: %ld\n", pthread_self());
    pthread_t foo_t;
    pthread_create(&foo_t, NULL, foo, NULL);

    pthread_join(foo_t, NULL);
    printf("done");

    return 0;
}
```

A thread terminates in three ways, and they are not equivalent:

- calling `void pthread_exit(void *retval);`
- returning from the thread function;
- calling `exit`, which terminates **the whole process** and every thread in it.

There is one asymmetry worth knowing: if the **main** thread calls `pthread_exit`, the other threads keep running. If it simply returns from `main`, they are all terminated.

## Passing values in

The fourth argument is the channel, and it carries a **pointer**, so the pointed-to object has to outlive the call:

```c
#include <stdio.h>
#include <stdlib.h>
#include <pthread.h>

typedef struct Point
{
    double x;
    double y;
} Point;

void *printPoint(void *args)
{
    Point p = *((Point *)args);
    printf("(%f, %f)", p.x, p.y);
    pthread_exit(NULL);
}

int main(void)
{
    pthread_t pid;
    Point p = {2, 10};

    pthread_create(&pid, NULL, printPoint, &p);
    pthread_join(pid, NULL);
    return 0;
}
```

This is safe only because `main` joins before returning, so `p` is still alive. Passing the address of a local in a function that returns before the thread reads it is the classic bug, and it is silent.

## Returning values out

`pthread_exit` takes a `void *` that `pthread_join` collects. The same lifetime problem applies in reverse and is worse, since the thread's stack is gone by the time the value is read, so **the value must be on the heap**:

```c
#include <stdio.h>
#include <stdlib.h>
#include <pthread.h>

typedef struct Point
{
    double x;
    double y;
} Point;

void *createPoint(void *arg)
{
    Point *p = malloc(sizeof(Point));
    p->x = 3;
    p->y = 7;
    pthread_exit((void *)p);
}

int main(void)
{
    pthread_t pid;
    Point p;
    void *res;
    pthread_create(&pid, NULL, createPoint, NULL);
    pthread_join(pid, &res);

    p = *((Point *)res);
    free(res);
    res = NULL;
    printf("(%f, %f)", p.x, p.y);
    return 0;
}
```

Ownership transfers with the pointer: the thread allocates and the joiner frees.

## Other operations

- `int pthread_equal(pthread_t t1, pthread_t t2);` compares two thread IDs. Needed because `pthread_t` is opaque and may not be comparable with `==`.
- `int pthread_detach(pthread_t thread);` By default a thread is **joinable**, meaning it holds its resources after terminating until someone joins it. A **detached** thread releases them on exit and cannot be joined, so its return value is unreachable. A joinable thread nobody joins is the threading equivalent of a [[processes-and-signals|zombie]].
- `int pthread_cancel(pthread_t thread);` requests cancellation. Whether and when the target acts on it depends on its cancelability state and type, so this is a request rather than a kill.
- `int pthread_kill(pthread_t thread, int sig);` sends a signal to a specific thread.

## Mutexes

Threads sharing state need the shared state protected. A **critical section** is a block touching shared data that must execute atomically with respect to other threads, or the result depends on the interleaving; a mutex enforces that. The reasoning is on [[locking]].

A `pthread_mutex_t` must be initialized before use, statically or dynamically:

```c
pthread_mutex_t m = PTHREAD_MUTEX_INITIALIZER;
int pthread_mutex_init(pthread_mutex_t *restrict mutex,
                       const pthread_mutexattr_t *restrict attr);
```

and then:

- `int pthread_mutex_lock(pthread_mutex_t *mutex);` acquires, blocking if held. **Locking it twice from the same thread deadlocks**: the default mutex is not reentrant, unlike Java's `synchronized`.
- `int pthread_mutex_unlock(pthread_mutex_t *mutex);` releases.
- `int pthread_mutex_trylock(pthread_mutex_t *mutex);` returns `EBUSY` instead of blocking.
- `int pthread_mutex_timedlock(pthread_mutex_t *restrict mutex, const struct timespec *restrict abstime);` gives up with `ETIMEDOUT` after an **absolute** deadline.

```c
struct timespec {
    time_t tv_sec;  // seconds
    long tv_nsec;   // nanoseconds
};
```

Note that `abstime` is a point in time, not a duration, so it must be computed from the current time before the call.

```c
#include <stdio.h>
#include <string.h>
#include <pthread.h>
#include <stdlib.h>
#include <unistd.h>

pthread_t tid[2];
int counter;
pthread_mutex_t lock;

void *incrementCounter(void *arg)
{
    for (unsigned long i = 0; i < 1000; i++)
    {
        pthread_mutex_lock(&lock);
        counter++;
        pthread_mutex_unlock(&lock);
    }
    pthread_exit(NULL);
}

int main(void)
{
    if (pthread_mutex_init(&lock, NULL) != 0)
    {
        printf("\n mutex init failed\n");
        return 1;
    }
    int i = 0;
    while (i < 2)
    {
        int err = pthread_create(&(tid[i]), NULL, &incrementCounter, NULL);
        if (err != 0)
            printf("\ncan't create thread :[%s]", strerror(err));
        i++;
    }
    pthread_join(tid[0], NULL);
    pthread_join(tid[1], NULL);
    printf("Counter: %d", counter);
    pthread_mutex_destroy(&lock);

    return 0;
}
```

This is the [[locking|lost-update counter]] in C, with the lock already in place. Removing the two lock calls reproduces the failure exactly.

## Condition variables

Mutexes give exclusion; **condition variables** give waiting, and the [[coordination-primitives|reasoning is the same as in Java]]. `pthread_cond_signal` corresponds to `notify()` and `pthread_cond_broadcast` to `notifyAll()`.

```c
pthread_mutex_t lock;            // PTHREAD_MUTEX_INITIALIZER
pthread_cond_t count_nonzero;    // PTHREAD_COND_INITIALIZER
unsigned int count;

void decrementCount(void)
{
    pthread_mutex_lock(&lock);
    while (count == 0)
        pthread_cond_wait(&count_nonzero, &lock);
    count = count - 1;
    pthread_mutex_unlock(&lock);
}

void incrementCount(void)
{
    pthread_mutex_lock(&lock);
    if (count == 0)
        pthread_cond_broadcast(&count_nonzero);
    count = count + 1;
    pthread_mutex_unlock(&lock);
}
```

Three things carry over unchanged from the Java version: the wait is inside a `while`, not an `if`, because a woken thread only knows it was woken; `pthread_cond_wait` **releases the mutex** while waiting and reacquires it before returning, which is the whole reason it takes the mutex as an argument; and the condition is re-tested after reacquiring.

:::warning The source's `incrementCount` never wakes anybody
It increments first and then tests:

```c
count++;
if (count == 0) { pthread_cond_broadcast(&count_nonzero); }
```

`count` is `unsigned` and has just been incremented, so it is zero only on wraparound. The broadcast is effectively dead code and a waiter in `decrementCount` sleeps forever.

The test belongs **before** the increment, as in the version above, where `count == 0` means "it is about to become non-zero, so anyone waiting for that can proceed". Testing `count == 1` after incrementing is equivalent. This is the standard example from the `pthread_cond_wait` manual page with the two statements transposed, and the transposition is exactly what breaks it.
:::

## `errno` in threads

`errno` is per-thread, which it has to be or two threads would overwrite each other's error codes. That is arranged by making it a macro over a function returning a pointer to thread-local storage:

```c
#define errno (*__errno_location())
```

so an assignment like `*__errno_location() = EBUSY;` reaches this thread's copy. This is already what `<errno.h>` provides on glibc; it is shown to explain why `errno` is safe here, not as something to write.
