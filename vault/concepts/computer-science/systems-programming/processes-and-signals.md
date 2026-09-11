---
title: Processes and Signals
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [theory, reference]
status: draft
sources: ["src:9bfb1e5a24"]
---

# Processes and Signals

> A program is a file. A process is that file running, with a memory space and an identity of its own.

## Processes

A **program** is a file containing instructions for creating a process. A **process** is an instance of a running program. One program can have many processes, and many processes can be running the same program.

The kernel sees a process as a region of user-space memory holding code, constants and initial values, plus a record of everything it needs to manage it: the **process ID**, the virtual memory space, the open [[posix-file-io|file descriptors]], and the signal handlers.

The PID is a positive integer. The `init` process, which brings the system up, has PID $1$. Every other process has a parent, so processes form a **tree** with `init` at the root, visible with `pstree`.

![A process tree printed in a terminal, with init at the root and every other process hanging beneath its parent.](../../../assets/processes-and-signals/process-tree.png)

```c
pid_t getpid(void);   // this process
pid_t getppid(void);  // its parent
```

:::note Orphans are adopted, and it is the parent PID that changes
The source says "if a process dies it gets adopted by init so has the PID=1". Two things are off. It is the process whose **parent** dies that gets adopted, not the dying process; and what becomes $1$ is its **parent** PID, reported by `getppid`, not its own PID, which never changes while it lives.
:::

### Memory layout

A process's memory is divided into segments: the program code, initialized data, uninitialized data (**bss**), the **stack** and the **heap**.

![The segments of a process's address space, with code at the bottom, then initialized and uninitialized data, the heap growing upward and the stack growing downward from the top.](../../../assets/processes-and-signals/memory-layout.png)

The heap grows up and the stack grows down, meeting in the middle of the unused space between them, which is the arrangement that lets either be large without deciding in advance which.

Unix uses **virtual memory**: only the **pages** currently needed sit in RAM and the rest is on disk. The kernel keeps a **page table** per process mapping virtual addresses to physical page frames.

![A page table mapping a process's virtual address space onto physical page frames in RAM, with some pages unmapped.](../../../assets/processes-and-signals/page-table.png)

Address ranges not in use are simply **not mapped**, and touching one is a **segmentation fault**, delivered as the `SIGSEGV` signal. That is what a segfault is: not a corrupt value, but an address the page table has no entry for.

### Stack frames

A **stack frame** is the region of stack allocated when a function is called, holding its arguments, its local variables and saved copies of the registers it will overwrite. Returning pops the frame.

Deep or unbounded recursion exhausts the stack, which is a **stack overflow**: the same mechanism as a segfault, since the page below the stack is deliberately left unmapped as a guard.

## Environment variables

The environment is a null-terminated array of strings in the global `extern char **environ`, reachable through

```c
char *getenv(const char *name);
int putenv(char *string);
```

It is inherited across `fork` and, unlike everything else about a process, survives `exec`, which is what makes it the standard way to configure a program from outside.

## Signals

A **signal** is a short asynchronous message to a process. Most come from the kernel, on input, on an event, or on an exception such as division by zero.

The lifecycle has two steps and they can be far apart. A signal is **generated** by the source, then stays **pending** until the destination process is scheduled, at which point it is **delivered** and the process does one of three things: terminate, ignore it, or run a **signal handler**.

Every signal has a symbolic name in `signal.h` and a number. Pressing Ctrl+C makes the kernel send `SIGINT`. **Always use the symbol**, because the numbers differ between systems. Numbers $1$ to $31$ are the standard signals; $32$ to $64$ are real-time signals.

### Registering a handler

```c
sighandler_t signal(int signum, sighandler_t handler);
```

with a handler of the form `void handle(int signal)`. It returns the previously registered handler, or `SIG_ERR` on failure. Besides a function, the handler may be `SIG_IGN` to ignore the signal or `SIG_DFL` for the default behaviour.

![One process sending a signal to another, which interrupts its normal flow, runs the registered handler, and resumes where it left off.](../../../assets/processes-and-signals/signal-handler.png)

In practice a handler usually does almost nothing, typically setting a global flag:

```c
volatile sig_atomic_t flag;
```

and the real work is done by the main flow when it next checks. The reason is that a handler runs at an arbitrary point in the middle of whatever the process was doing, so it may only call **async-signal-safe** functions. `printf` and `malloc` are not among them, and calling them from a handler is a real, intermittent bug rather than a theoretical one.

### Sending

```c
int kill(pid_t pid, int sig);
int raise(int sig);
```

`kill` is badly named: it sends any signal, not only fatal ones. Its `pid` argument has special values, $0$ for every process in the same group and $-1$ for every process it is permitted to signal except `init`. Passing `sig = 0` sends nothing and only checks whether the signal **could** be sent, which is the standard way to test whether a PID still exists.

`raise(sig)` signals the calling process, equivalent to `kill(getpid(), sig)`.

### Waiting

```c
int pause(void);
```

suspends the process until a signal arrives. The usual pattern is to `pause` and then check the flags a handler may have set.

### Masks

Signals can be **blocked**, staying pending until unblocked. A mask is built from a set:

```c
int sigemptyset(sigset_t *set);
int sigfillset(sigset_t *set);
int sigaddset(sigset_t *set, int sig);
int sigdelset(sigset_t *set, int sig);
int sigprocmask(int how, const sigset_t *restrict set, sigset_t *restrict oldset);
```

with `how` one of `SIG_BLOCK` to add the set to the mask, `SIG_UNBLOCK` to remove it, or `SIG_SETMASK` to replace the mask outright. Blocking is how a critical section protects itself from being interrupted halfway.

## The process lifecycle

```c
pid_t fork(void);
void exit(int status);
pid_t wait(int *wstatus);
```

**`fork`** creates a child that is a copy of the parent. Copying the entire address space would be ruinously expensive, and usually wasted, since most children immediately replace it. So the kernel maps the same physical pages into both processes **read-only** and copies a page only when one of them writes to it: **copy-on-write**.

![The parent and child page tables pointing at the same physical frames after a fork, with one frame duplicated at the moment a write occurs.](../../../assets/processes-and-signals/copy-on-write.png)

`fork` returns **twice**: the child's PID in the parent, and $0$ in the child. That return value is the only thing distinguishing the two.

**`exit`** terminates a process and makes `status` available to whoever is waiting. **`wait`** blocks until a child terminates and collects that status. To wait for all children:

```c
while (wait(NULL) != -1) { }
```

```c
#include <stdio.h>
#include <stdlib.h>
#include <sys/wait.h>
#include <unistd.h>

int main(void)
{
    int id = fork(); // child's PID in the parent, 0 in the child
    if (id == 0)
    {
        printf("hello from child\n");
        sleep(3);
        exit(EXIT_SUCCESS);
    }
    else
    {
        printf("hello from parent\n");
        int status;
        wait(&status);
        printf("child has terminated with %d\n", WEXITSTATUS(status));
    }

    printf("Bye\n"); // without the child's exit, it would print this too
    return 0;
}
```

:::note The status word is not the exit code
The source prints `status` directly. That word packs several things together: whether the child exited or was killed, the exit code if it exited, and the signal number if it was killed. It must be unpacked with the macros, `WIFEXITED(status)` then `WEXITSTATUS(status)`, or `WIFSIGNALED` then `WTERMSIG`.

Printing it raw happens to give $0$ for `EXIT_SUCCESS`, which is why the example looks correct; a child exiting with $1$ would print $256$.
:::

### Replacing the program

```c
int execve(const char *pathname, char *const argv[], char *const envp[]);
```

`execve` discards the current program code, stack and heap and loads a new program in their place. **It does not return**, because there is nothing left to return to: reaching the line after it means it failed.

![A process before and after execve, with the same PID and open descriptors but an entirely replaced program image.](../../../assets/processes-and-signals/execve.png)

`fork` then `exec` is the Unix way of starting a program, and splitting it in two is what gives the child a window in which to rearrange its descriptors before the new program sees them. That window is exactly what the shell uses to implement redirection and [[interprocess-communication|pipes]].

```c
int system(const char *command);
```

does the whole thing at once, forking, running a shell command and waiting, hiding the details. It is convenient and it invokes a shell, so any untrusted input in `command` is a command injection.

### Zombies

:::note Written here, not in the source
The source's `### Zombie processes` heading is empty, so the following is added: the `wait` above only makes sense against it.
:::

When a child terminates, the kernel cannot discard its entry entirely, because the parent may still want the exit status. So it keeps a stub, holding the PID and the status and nothing else. That stub is a **zombie**: a process that has terminated but has not been reaped.

`wait` reaps it and the entry disappears. A parent that never waits accumulates zombies, and since PIDs are a finite resource, a long-running parent that forks in a loop and ignores its children will eventually be unable to fork at all. Zombies cannot be killed, because they are already dead; killing the **parent** works, since the orphaned zombie is adopted by `init`, which waits reflexively.
