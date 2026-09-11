---
title: Interprocess Communication
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [theory, reference]
status: draft
sources: ["src:f866a6d514", "src:c7a6a459fa"]
---

# Interprocess Communication

> [[processes-and-signals|Processes]] do not share memory. Everything here is a way around that.

**Interprocess communication** is the business of exchanging data and synchronizing between processes, and the mechanisms split into two families that differ in one decisive way.

**Data transfer** mechanisms move bytes through [[posix-file-io|`read` and `write`]], so every exchange is a [[system-programming|system call]]. Reading is **destructive**: once data is read it is gone for everyone. Synchronization comes free, since a read on an empty channel simply blocks.

**Shared memory** mechanisms map the same physical pages into several processes, so exchanges need no system call at all and are correspondingly fast. Reading is **not** destructive, and nothing is synchronized for you, so semaphores are normally used alongside.

Within data transfer there is a second split, over whether message boundaries survive:

- **byte streams**, unbounded and boundary-free. Pipes, FIFOs and stream [[sockets]]. The number of bytes in a read has nothing to do with the number in a write.
- **message based**, where each read returns exactly one message as written. Message queues and datagram sockets. A partial message cannot be read, nor two at once.

## File locks

Where the shared object is a file rather than a channel, access is coordinated with **file locks**. They behave exactly like a [[coordination-primitives#read-write-lock|read-write lock]]: read locks may be held by many processes at once, a write lock excludes everything else.

:::note Left open
The source records only "flock and fcntl system calls???". The two interfaces differ in ways that matter, `flock` locking whole files with semantics tied to the open file description and `fcntl` locking byte ranges with semantics tied to the process, but the source has nothing on either and it is left open.
:::

## Pipes

A pipe is what the shell's `|` operator is. It redirects one program's standard output into another's standard input, and the programs on the right, doing the further processing, are traditionally called **filters**. Data flows one way only.

Underneath, a pipe is just a **buffer in kernel memory**, on Linux $64$ KiB by default, with a read end and a write end. That bound is what makes a pipe self-regulating:

- if the pipe is **empty**, `read` blocks;
- if the pipe is **full**, `write` blocks until a reader drains it.

So a fast producer is throttled by a slow consumer with no explicit coordination at all, which is [[coordination-primitives|backpressure]] with the kernel doing the bookkeeping.

```c
int pipe(int fd[2]);
```

fills the array with two descriptors: `fd[0]` is the **read** end and `fd[1]` is the **write** end. After a `fork`, both processes hold both ends, and each must **close the end it does not use**. That is not tidiness:

- `read` returns $0$, meaning EOF, only when **every** copy of the write end is closed. A process that forgets to close its unused write end blocks forever on a read that can never end;
- writing to a pipe whose read ends are all closed sends `SIGPIPE`, which terminates the writer by default. If the signal is ignored, `write` fails with `EPIPE` instead.

```c
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

int main(void)
{
    int fd[2]; // 0 = read, 1 = write end
    pipe(fd);

    int id = fork();

    if (id == -1) { printf("Error when forking"); return 1; }
    if (id == 0) // child process
    {
        close(fd[0]); // close read end
        int x;
        printf("CHILD: Input a number: ");
        scanf("%d", &x);
        if (write(fd[1], &x, sizeof(x)) == -1) { printf("Error writing to pipe"); return 3; }
        close(fd[1]); // close write end when finished
    }
    else // parent process
    {
        close(fd[1]); // close write end
        int y;
        if (read(fd[0], &y, sizeof(y)) == -1) { printf("Error reading from pipe"); return 3; }
        printf("PARENT: You put in: %d\n", y);
        close(fd[0]); // close read end when finished
    }
    return 0;
}
```

```
CHILD: Input a number: 4
PARENT: You put in: 4
```

### Two pipes for two directions

A pipe is unidirectional, so bidirectional communication takes **two** of them, one per direction. The bookkeeping doubles: each process closes two of the four ends.

```c
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

int main(void)
{
    /* Send a number from parent to child, child processes it and sends it back. */
    const int READ_END = 0; const int WRITE_END = 1;
    int childToParent[2];
    int parentToChild[2];
    if (pipe(childToParent) == -1) { printf("Error creating pipe"); return 1; }
    if (pipe(parentToChild) == -1) { printf("Error creating pipe"); return 1; }

    int id = fork();
    if (id == -1) { printf("Error when forking"); return 2; }

    if (id == 0) // child process
    {
        close(childToParent[READ_END]);
        close(parentToChild[WRITE_END]);
        int input;
        if (read(parentToChild[READ_END], &input, sizeof(input)) == -1) { return 3; }
        printf("CHILD: Received: %d\n", input);
        int output = input * 2;
        if (write(childToParent[WRITE_END], &output, sizeof(output)) == -1) { return 4; }
        printf("CHILD: Sent: %d\n", output);
    }
    else // parent process
    {
        close(parentToChild[READ_END]);
        close(childToParent[WRITE_END]);
        printf("PARENT: Input a number: ");
        int input;
        scanf("%d", &input);
        if (write(parentToChild[WRITE_END], &input, sizeof(input)) == -1) { return 5; }
        printf("PARENT: Sent: %d\n", input);
        int output;
        if (read(childToParent[READ_END], &output, sizeof(output)) == -1) { return 6; }
        printf("PARENT: Received: %d\n", output);
        close(parentToChild[WRITE_END]);
        close(childToParent[READ_END]);
    }
    return 0;
}
```

```
PARENT: Input a number: 5
PARENT: Sent: 5
CHILD: Received: 5
CHILD: Sent: 10
PARENT: Received: 10
```

Every deadlock in a two-pipe program comes from the same place: both ends reading at once, or an unclosed write end keeping a read from ever seeing EOF.

### Reimplementing `|`

The shell's pipe operator is `pipe`, `fork` twice, and `dup2`. The last is the trick: `dup2(oldfd, newfd)` makes `newfd` refer to the same open file description as `oldfd`, so pointing descriptor $1$ at the pipe's write end means the program's ordinary `printf` output goes into the pipe, with the program none the wiser.

```c
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <sys/wait.h>

int main(void)
{
    const int READ_END = 0;
    const int WRITE_END = 1;
    int fd[2];
    if (pipe(fd) == -1) { printf("Error creating pipe"); return 1; }

    int pingForkId = fork();
    if (pingForkId == -1) { printf("Error when forking"); return 2; }
    if (pingForkId == 0) // child process
    {
        dup2(fd[WRITE_END], STDOUT_FILENO); // point stdout at the pipe
        close(fd[READ_END]);
        close(fd[WRITE_END]); // safe: stdout still refers to it

        execlp("ping", "ping", "-c", "5", "google.com", NULL);
    }
    int grepForkId = fork();
    if (grepForkId == -1) { printf("Error when forking"); return 2; }
    if (grepForkId == 0) // child process
    {
        dup2(fd[READ_END], STDIN_FILENO); // point stdin at the pipe
        close(fd[READ_END]);
        close(fd[WRITE_END]);

        execlp("grep", "grep", "rtt", NULL);
    }

    close(fd[READ_END]);
    close(fd[WRITE_END]);
    waitpid(pingForkId, NULL, 0);
    waitpid(grepForkId, NULL, 0);
    return 0;
}
```

This is `ping -c 5 google.com | grep rtt`. Note that the **parent** must close both ends too, or `grep` never sees EOF and the program hangs after `ping` finishes.

`execlp` rather than `system` is deliberate: `exec` replaces the current process, keeping the descriptors just rearranged, where `system` would fork yet another child and lose the arrangement.

### Pipes as pure synchronization

A pipe need not carry data. Because a read blocks until every write end is closed, an empty pipe is a **barrier**: give each child the write end, have each close it on finishing, and the parent's read returns EOF exactly when the last child has exited.

```c
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

int main(void)
{
    int fd[2]; /* Process synchronization pipe */

    if (pipe(fd) == -1) { printf("Error creating pipe"); return 1; }

    for (int i = 0; i < 10; i++)
    {
        switch (fork())
        {
        case -1:
            printf("Error when forking");
            return 2;
        case 0:           // child process
            close(fd[0]); // close read end

            for (int j = 0; j < 100000000; j++) { }
            printf("Finished work in Process %d\n", i);
            close(fd[1]); // notify the parent by dropping a reference
            exit(EXIT_SUCCESS);
        default:
            break; // parent continues the loop
        }
    }
    printf("Finished creating all children\n");
    close(fd[1]); // the parent does not use the write end
    int dummy;
    if (read(fd[0], &dummy, 1) != 0) // blocks until all have finished
    {
        printf("Parent didn't get EOF");
        return 3;
    }
    printf("All finished");
    return 0;
}
```

```
Finished creating all children
Finished work in Process 0
Finished work in Process 1
Finished work in Process 2
Finished work in Process 4
Finished work in Process 3
...
All finished
```

The children finish out of order, which is the scheduler's choice and nothing to do with the pipe. What the pipe guarantees is that the parent's read returns only once the reference count on the write end has reached zero.

## FIFOs: named pipes

A pipe only reaches processes that inherited it, so a parent and its children, or siblings. Unrelated processes need a **FIFO**, a pipe with a name in the filesystem, hence *named pipe*.

```c
int mkfifo(const char *filepath, mode_t mode);
```

creates it like a file, taking the same permission `mode`. Opening it then behaves unlike a file in one important way: `open` in read-only or write-only mode **blocks until the other end is opened too**, because a pipe needs both ends to exist. `O_RDWR` on a FIFO is not allowed.

```c filename="fifo_write.c"
#include <stdio.h>
#include <unistd.h>
#include <fcntl.h>
#include <sys/stat.h>
#include <errno.h>

int main(void)
{
    char *fifoPath = "myfifo";
    if (mkfifo(fifoPath, S_IRUSR | S_IWUSR) == -1 && errno != EEXIST)
    {
        printf("Error when creating FIFO file\n");
        return 1;
    }
    int fd = open(fifoPath, O_WRONLY); // blocks until a reader opens it
    int input = 10;
    if (write(fd, &input, sizeof(input)) == -1) { return 3; }
    printf("Sent: %d", input);
    remove(fifoPath);
    return 0;
}
```

```c filename="fifo_read.c"
#include <stdio.h>
#include <unistd.h>
#include <fcntl.h>
#include <sys/stat.h>
#include <errno.h>

int main(void)
{
    char *fifoPath = "myfifo";
    if (mkfifo(fifoPath, S_IRUSR | S_IWUSR) == -1 && errno != EEXIST)
    {
        printf("Error when creating FIFO file\n");
        return 1;
    }
    int fd = open(fifoPath, O_RDONLY); // blocks until a writer opens it
    int output;
    if (read(fd, &output, sizeof(output)) == -1) { return 4; }
    printf("Received: %d", output);
    remove(fifoPath);
    return 0;
}
```

Either program may be started first; whichever runs first waits. Tolerating `EEXIST` is what lets both create it.

### Non-blocking FIFOs

Blocking `open` can deadlock, so `O_NONBLOCK` changes the rules, asymmetrically:

- opening **read-only** succeeds immediately even with no writer;
- opening **write-only** fails with `errno = ENXIO` unless a reader is already there.

The asymmetry is deliberate: a reader with no writer simply has nothing yet, while a writer with no reader has nowhere to put anything.

It changes reading and writing too. On an empty pipe, `read` returns $-1$ with `EAGAIN` rather than blocking, unless the write end is closed, in which case it returns EOF as usual. A `write` that would fill the buffer returns $-1$ with `EAGAIN`.

## POSIX semaphores

Where pipes synchronize implicitly, shared memory needs explicit synchronization, and a [[coordination-primitives#semaphore|semaphore]] is the usual tool.

**Named semaphores** have a filesystem-style name and can be used by unrelated processes, the same arrangement as a FIFO:

```c
#include <fcntl.h>
#include <sys/stat.h>
#include <semaphore.h>
#include <stdio.h>

int main(void)
{
    char *name = "/my_semaphore";                                 // must start with "/"
    sem_t *sema = sem_open(name, O_CREAT, S_IRUSR | S_IWUSR, 2);  // or O_CREAT | O_EXCL
    sem_wait(sema);
    // sem_wait(sema); // would block: only one permit left, then none
    int current = 0;
    sem_getvalue(sema, &current);
    printf("Decreased semaphore by 1, now: %d\n", current);
    sem_post(sema);
    sem_getvalue(sema, &current);
    printf("Increased semaphore by 1, now: %d\n", current);
    sem_close(sema);
    sem_unlink(name);
    return 0;
}
```

A process that opens an existing semaphore rather than creating one passes only the first two arguments. Alongside the blocking `sem_wait` there are `sem_trywait` and `sem_timedwait(sem_t *sem, const struct timespec *abs_timeout)`, the same three-way choice a mutex offers.

**Unnamed semaphores** live in memory rather than the filesystem and are shared through shared memory or, within one process, between threads:

```c
int sem_init(sem_t *sem, int pshared, unsigned int value);
int sem_destroy(sem_t *sem);
```

`pshared` decides the scope. Zero means shared between the **threads** of one process, and the semaphore must live somewhere all of them can see. Non-zero means shared between **processes**, and it must live in POSIX shared memory.

## POSIX shared memory

Shared memory gives processes a region of common address space with no file and no system call per access.

```c
int fd = shm_open(name, O_CREAT | O_RDWR, mode);   // a handle, not a file
ftruncate(fd, size);                              // give the object a size
void *addr = mmap(NULL, size, PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
```

`shm_open` returns a descriptor for a shared memory object, `ftruncate` sizes it, and `mmap` maps it into the address space. From then on it is ordinary memory: a pointer, dereferenced normally, with the writes visible to every process that mapped it.

```c
#include <stdio.h>
#include <sys/mman.h>
#include <sys/wait.h>
#include <fcntl.h>
#include <unistd.h>

int main(void)
{
    char *name = "/my_shm1";

    int fd = shm_open(name, O_CREAT | O_RDWR, S_IRUSR | S_IWUSR);
    if (fd == -1) { printf("Failed to create shm object"); return 1; }

    if (ftruncate(fd, sizeof(int)) == -1) { printf("Failed to size shm object"); return 2; }

    int *shared = mmap(NULL, sizeof(int), PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
    if (shared == MAP_FAILED) { printf("Failed to map shm object"); return 3; }

    *shared = 10;

    int id = fork();
    if (id == -1) { printf("Failed to fork"); return 4; }

    if (id == 0) // child process
    {
        *shared = 15;   // written through the mapping, so the parent sees it
        return 0;
    }

    wait(NULL);                          // let the update happen
    printf("data is: %d\n", *shared);    // 15

    munmap(shared, sizeof(int));
    close(fd);
    shm_unlink(name);
    return 0;
}
```

```
data is: 15
```

The `wait` is doing real work here and is the weak point of the example: it synchronizes by serializing, which is fine for a demonstration and useless in general. Anything concurrent needs a semaphore in the shared region itself.

:::warning The source's shared-memory example does not share anything
It is marked "TODOOOOOO an example that actually works", and the version above is that example. Three things were wrong with it:

- `ftruncate(data, sizeof(int))` passes `data`, the integer $10$, where the **descriptor** `fd` belongs. It sizes descriptor $10$, or fails;
- the child assigns to the local variable `data`, not through the mapping. Since `fork` gives the child its own copy of an ordinary variable, the parent never sees the change, and the program prints $10$ whatever happens. **This is exactly the mistake shared memory exists to avoid**, and it is instructive that it is so easy to make: the mapped region is reached only through the pointer `mmap` returned;
- the mode is `S_IRUSR | S_IRGRP`, read permission only, while the object is opened `O_RDWR` and mapped `PROT_WRITE`, so a freshly created object can refuse the write mapping. `S_IWUSR` has to be there.

The rewrite also adds the missing `munmap` and `close`.
:::
