---
title: POSIX File I/O
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [theory, reference]
status: draft
sources: ["src:f90e1c5d91"]
---

# POSIX File I/O

> In Unix everything is a file, so these six system calls are most of the interface to the machine.

POSIX defines the file I/O [[system-programming|system calls]] found on every Unix system. They are not just for text files: devices, [[sockets]], [[interprocess-communication|pipes]] and kernel interfaces are all reached through the same calls, which is what "everything is a file" buys.

## File descriptors

When a process opens or creates a file, the kernel assigns it a slot in an array private to that process. The index of that slot is the **file descriptor**, and it is just a small integer.

The indirection behind it has three levels, and knowing them explains most of the surprising behaviour:

- the process's **descriptor table** maps an integer to an entry in the open file table;
- the system-wide **open file table** holds, per open, the status flags and the current **offset**;
- the **vnode table** holds the file itself, one entry per actual file however many times it is open.

![The three-level indirection from a process's file descriptor table through the shared open file table to the vnode table, with two processes sharing entries at different levels.](../../../assets/posix-file-io/file-descriptor-tables.png)

That middle level is where the offset lives, which is why two independent `open` calls on the same file have independent offsets, while a descriptor duplicated with `dup2` or inherited across `fork` **shares** one. It is exactly what makes shell redirection and the `|` operator work.

Descriptors are per-process, so the same integer in two processes usually means different files. Three are fixed by convention:

| Stream | Descriptor | Constant in `unistd.h` |
| --- | --- | --- |
| Standard input | 0 | `STDIN_FILENO` |
| Standard output | 1 | `STDOUT_FILENO` |
| Standard error | 2 | `STDERR_FILENO` |

:::note The source's third constant
It gives the standard error constant as `STDERR`. It is `STDERR_FILENO`, matching the other two.
:::

## The system calls

### Opening and closing

```c
int open(const char *pathname, int flags, mode_t mode);
int close(int fd);
```

`open` returns **the smallest descriptor not currently in use by the process**, which is why the first file a program opens is almost always $3$, and why closing standard input and then opening a file puts that file on descriptor $0$. `close` releases the descriptor; the kernel closes any still open when the process terminates.

On failure `open` returns $-1$ and sets the global `errno`. The common values:

| Constant | Meaning |
| --- | --- |
| `EACCES` | the requested access to the file or directory is not allowed |
| `EISDIR` | the path is a directory and write access was requested |
| `EMFILE` | the per-process limit on open descriptors has been reached |
| `ENFILE` | the system-wide limit on open files has been reached |
| `ENOENT` | file not found and `O_CREAT` was not specified |
| `EROFS` | the file is on a read-only filesystem and write access was requested |
| `ETXTBSY` | the file is an executable that is currently running |

#### Flags

The second argument combines access, creation and status flags, bitwise OR'd together:

| Constant | Meaning |
| --- | --- |
| `O_RDONLY` | open for reading only |
| `O_WRONLY` | open for writing only |
| `O_RDWR` | open for reading and writing |
| `O_APPEND` | seek to the end before every write |
| `O_CREAT` | create the file if it does not exist; **requires** `mode` |
| `O_TRUNC` | truncate to zero length |
| `O_EXCL` | with `O_CREAT`, fail with `EEXIST` if the file already exists |
| `O_SYNC` | make every write synchronous, returning only once data is on the device |

`O_CREAT | O_EXCL` together are the standard atomic "create only if it does not exist", which is how lock files are made without a race.

#### Modes

With `O_CREAT` the third argument gives the permissions of the new file, again bitwise OR'd:

| Constant | Meaning |
| --- | --- |
| `S_IRUSR` | user read |
| `S_IWUSR` | user write |
| `S_IRGRP` | group read |
| `S_IWGRP` | group write |

### Reading and writing

```c
ssize_t read(int fd, void *buf, size_t count);
ssize_t write(int fd, const void *buf, size_t count);
```

`read` attempts up to `count` bytes from the current offset into `buf`, advances the offset by however many it got, and **returns that number**. Zero means end of file.

`write` does the reverse, and may also write **fewer** bytes than asked, for instance when a device or pipe is full.

Both return values are the point, and ignoring them is the single most common bug in code that uses these calls. A short read is not an error, and a correct program loops until it has what it needs.

### Positioning, truncating, flushing

```c
off_t lseek(int fd, off_t offset, int whence);
int ftruncate(int fd, off_t length);
int fsync(int fd);
```

Each open descriptor carries an **offset**, the position of the next read or write. `lseek` moves it, with `whence` one of `SEEK_SET`, `SEEK_CUR` or `SEEK_END` to measure from the start, the current position, or the end.

`ftruncate` sets the file's length to exactly `length` bytes, extending with zeros or discarding the tail.

`fsync` forces buffered data out to the storage device. Without it, a successful `write` means only that the kernel has the data, not that a power cut would preserve it.

:::note `fsync` is not the same as `O_SYNC`
The source says `fsync` "has the same effect as adding the `O_SYNC` flag when opening the file". The durability guarantee is the same, but the timing is not: `O_SYNC` makes **every** write synchronous, which is much slower, while `fsync` lets writes be buffered and flushes them at chosen points. That difference is the whole design space of database and log-file durability.
:::

## A complete example

```c
#include <stdio.h>
#include <fcntl.h>
#include <unistd.h>
#include <string.h>

int main(void)
{
    int fd = open("text.txt", O_RDWR | O_CREAT | O_SYNC, S_IRUSR | S_IWUSR);
    char *msg = "Hello World";
    int written = write(fd, msg, strlen(msg));
    printf("wrote %d bytes to %d\n", written, fd);

    lseek(fd, -written, SEEK_CUR);

    char read_msg[100];
    int n = read(fd, read_msg, sizeof(read_msg) - 1);
    read_msg[n] = '\0';

    printf("read from file %d: \"%s\"", fd, read_msg);

    return 0;
}
```

```
wrote 11 bytes to 3
read from file 3: "Hello World"
```

The descriptor is $3$ because $0$, $1$ and $2$ are taken. The `lseek` by $-11$ from the current position undoes the write's advance, so the read starts where the write began.

:::warning The source's version prints an unterminated buffer
It reads into `char read_msg[100]` and passes it straight to `%s` without a terminator. `read` does not add one: it moves bytes and nothing else. Printing the buffer is then undefined behaviour, and it appears to work only because the rest of the stack happened to be zero.

The fix is the two lines above: capture `read`'s return value and write the terminator yourself. This is the same class of bug as the one `strncpy` is famous for, and it is why the byte count that `read` returns is not optional information.
:::
