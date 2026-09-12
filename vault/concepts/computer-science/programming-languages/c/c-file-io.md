---
title: C Standard File I/O
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [theory, reference]
status: draft
sources: ["src:ff47ff7ea3"]
---

# C Standard File I/O

> The buffered layer over [[posix-file-io|the system calls]]. Slower to describe, faster to use.

Files in C are reached through a `FILE *`, a **stream**, which tracks where in the file the program is. A text file is a sequence of characters in lines, each ending with `\n`.

You have been using this since the first program: C opens three streams automatically, **standard input** from the keyboard, **standard output** and **standard error** to the display, and `scanf` and `printf` read from and write to them.

## Opening and closing

```c
FILE *fopen(const char *restrict pathname, const char *restrict mode);
int fclose(FILE *stream);
```

`fopen` returns a `FILE *` or **`NULL`** on failure, which must be checked; every other function here dereferences it. `fclose` releases the stream, and **flushes** it, which is the part that matters: data written and not flushed is lost if the program exits without closing.

`EOF`, end of file, is the sentinel returned by the reading functions, conventionally $-1$.

### Modes

| Mode | Behaviour |
| --- | --- |
| `r` | read. `NULL` if the file does not exist |
| `w` | write. Truncates an existing file, creates a missing one |
| `a` | append. Writes go to the end; creates a missing file |
| `r+` | read and write. `NULL` if the file does not exist |
| `w+` | read and write. Truncates an existing file, creates a missing one |
| `a+` | read and append. Creates a missing file |

The distinction that costs people data is `w` against `a`: opening with `w` destroys the file's contents **at `fopen` time**, before anything is written.

## Buffering

Characters written to a stream are normally accumulated and sent to the file in **blocks**, and input is fetched in blocks too. That is buffering, and it is the entire reason this layer exists on top of the raw system calls: one `write` per block instead of one per character.

Three strategies:

- **unbuffered**: characters are transmitted individually, as soon as possible;
- **line buffered**: transmitted in blocks when a newline is written;
- **fully buffered**: transmitted in blocks of arbitrary size.

Standard error is unbuffered, so error messages appear even if the program then crashes. Standard output is line buffered to a terminal and **fully** buffered to a pipe or file, which is why output order changes when a program's output is redirected.

**Flushing** transmits everything accumulated. It happens automatically when:

- the output buffer fills;
- the stream is closed;
- the program terminates by calling `exit`;
- a newline is written to a line-buffered stream.

and can be forced with `int fflush(FILE *stream)`.

Note what is missing from that list: terminating by any route that is not `exit`, a signal or a crash, loses the buffer. This is why a program that segfaults often shows less output than it produced.

The buffering can be bypassed entirely by using the [[posix-file-io|POSIX calls]] on file descriptors instead.

## Reading

Three ways, at three granularities:

- `int fscanf(FILE *restrict stream, const char *restrict format, ...)`, the file version of `scanf`;
- `int fgetc(FILE *stream)`, one character, returned as an `int`, advancing the position;
- `char *fgets(char *restrict s, int n, FILE *restrict stream)`, one line, up to `n-1` characters, **keeping** the newline.

```c
#include <stdio.h>

int main(void)
{
    char *fileName = "./text.txt";
    FILE *file = fopen(fileName, "r");
    if (file == NULL) {
        printf("Failed to open %s!\n", fileName);
        return 1;
    }

    int c;                          // int, not char
    while ((c = fgetc(file)) != EOF) {
        printf("%c", c);
    }
    printf("\n");
    rewind(file);                   // back to the start

    char str[100];
    while (fgets(str, sizeof(str), file)) {
        printf("%s", str);          // fgets kept the newline
    }

    rewind(file);

    int bananaCount = 0;
    fscanf(file, "%s %s %d %s", str, str, &bananaCount, str);
    printf("bananaCount=%d\n", bananaCount);

    fclose(file);
    return 0;
}
```

```text filename="text.txt"
I have 3 bananas
```

`fgets` returning `NULL` is the loop condition, since it reports end of file and error the same way. `fscanf` splits on whitespace exactly as `scanf` does, so reading into `str` three times and into `bananaCount` once picks the number out of the middle of the line.

:::warning `fgetc` returns `int`, and storing it in a `char` breaks the loop
The source writes

```c
char c = '\0';
while (c != EOF) {
    c = fgetc(file);
    printf("%c", c);
}
```

with two defects, one of them the best-known bug in C file handling.

`fgetc` returns an **`int`**, not a `char`, precisely so that it can return every one of the $256$ possible byte values **and** a distinct `EOF`. Narrowing it to a `char` throws that away. Where `char` is unsigned, the comparison to `EOF` is never true and the loop never ends; where it is signed, a legitimate byte `0xFF` in a binary file compares equal to `EOF` and the loop stops early. Neither failure appears on a plain ASCII text file, which is what makes the bug survive testing.

Second, the test happens **before** the assignment on the first pass and after printing on the rest, so the `EOF` value itself is printed before the loop exits. Reading and testing in one expression, `while ((c = fgetc(file)) != EOF)`, fixes both.
:::

## Writing

The mirror images:

- `int fprintf(FILE *restrict stream, const char *restrict format, ...)`
- `int fputc(int c, FILE *stream)`
- `int fputs(const char *restrict s, FILE *restrict stream)`

`fputs` does **not** write the terminating `'\0'`, and does not add a newline either, which is the difference from `puts`.

## Positioning

```c
long int ftell(FILE *stream);
int fseek(FILE *stream, long int offset, int whence);
```

`ftell` reports the current position. `fseek` moves it, with `whence` one of `SEEK_SET`, `SEEK_CUR` or `SEEK_END` to measure from the beginning, the current position or the end. `rewind(file)` is `fseek(file, 0, SEEK_SET)` with the error indicator cleared as well.

Seeking is also what makes `r+` and `w+` usable: switching between reading and writing on the same stream requires an intervening `fseek` or `fflush`.

## Renaming and removing

```c
int rename(const char *old_filename, const char *new_filename);
int remove(const char *pathname);
```

`rename` also **moves** a file when the two paths are in different directories, as long as they are on the same filesystem, which is why moving across devices has to be a copy and a delete.

`remove` dispatches on what the path is: `unlink` for a file, `rmdir` for a directory. On a file, "remove" means removing the **name**; the data survives until the last name and the last open descriptor referring to it are gone, which is how a program can safely delete a file it still has open.
