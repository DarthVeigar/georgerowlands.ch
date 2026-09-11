---
title: System Programming
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [theory, reference]
status: draft
sources: ["src:f8c27aee98"]
---

# System Programming

> Everything a program cannot do for itself, it asks the kernel to do.

An **operating system** sits between the user and the hardware and controls the execution of every program. At its centre is the **kernel**, which schedules processes, starts and ends them, and provides the services a program cannot implement on its own: file systems, networking, memory management, device access.

![The layered structure of a Unix system, with hardware at the centre, the kernel around it, the shell and system libraries above that, and user applications outermost.](../../../assets/system-programming/unix-structure.png)

## Two modes and the boundary between them

A CPU runs in one of two modes. In **kernel mode** the running code may execute any instruction and touch any address; in **user mode** it may not. Privileged operations, talking to a device, changing the page tables, switching processes, are available only in kernel mode, and ordinary programs never run there.

That is a deliberate wall, and it needs a door. A **system call** is that door: a controlled entry point that switches the CPU into kernel mode, runs kernel code on the caller's behalf, and switches back with a result.

![A user program calling into the kernel through the system call interface, with the kernel in turn driving the hardware.](../../../assets/system-programming/system-calls.png)

Two consequences follow from the wall, and both shape everything on the rest of this track.

**System calls are not function calls.** Each one costs a mode switch, so the count matters: buffering exists to turn many small writes into one `write`, and the whole design of [[posix-file-io|file I/O]] is about how often the boundary is crossed.

**The kernel cannot trust its arguments.** Every pointer a program hands across has to be validated, which is why the interface is narrow and why errors come back as numbers rather than as exceptions.

## POSIX

**POSIX**, the Portable Operating System Interface, is a specification of that system call interface, written so that software conforming to it runs on any operating system that adheres to the standard.

This is why the tools on one Unix-like system behave almost identically on another: they are written against POSIX rather than against a particular kernel. It is also why "Unix-like" is a useful category at all, and why the same C program compiles and runs on Linux, the BSDs and macOS with no changes.

The pages that follow are all POSIX interfaces:

- [[posix-file-io]], where everything is a file;
- [[processes-and-signals]], creating processes and the asynchronous messages between them;
- [[interprocess-communication]], pipes, FIFOs, semaphores and shared memory;
- [[sockets]], the same idea extended across a network;
- [[pthreads]], concurrency inside one process;
- [[measuring-time]], calendar time, process time and timers.
