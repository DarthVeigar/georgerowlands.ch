---
title: The C Language
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [theory, reference]
status: draft
sources: ["src:a2fe847351", "src:f1ddd4a8e5"]
---

# The C Language

> The language the operating system is written in, and therefore the one everything else sits on.

## History

C was developed at Bell Labs by Dennis Ritchie in 1972, to write utilities for Unix. It was then used to reimplement the Unix kernel itself, and has been the kernel language of Unix ever since.

Standardization came in 1989, first by ANSI as **ANSI C**, also called C89, and later the same year by ISO as **Standard C**. ISO has revised it periodically, each revision named for its year: C90, C99, C11, C17, and C23.

That lineage is why C matters beyond C: every system call on [[system-programming|POSIX]] is specified as a C function, and the ABI every other language interoperates through is C's.

## From source to running program

Four phases, and it is worth knowing which one an error comes from.

**Editing.** Writing the code.

**Compiling**, itself two stages:

- **preprocessing**, where the source is textually transformed. `#include`, `#define` and the conditional directives all happen here, before the compiler proper sees anything;
- **compilation**, where syntax and semantics are checked and the code is translated to assembly and then to machine instructions, deposited in **object files** with the extension `.o` or `.obj`.

**Linking.** The linker combines the object files with the libraries they need into a single executable. This is where "undefined reference" errors come from, and they are a different kind of error from a compile error: the compiler was satisfied, and nothing supplied the definition.

**Running.**

### A first program

```c filename="helloWorld.c"
#include <stdio.h>

int main(void)
{
    printf("Hello World"); // prints "Hello World"
    return 0;
}
```

```bash
foo@bar:~$ gcc -std=c11 -pedantic -pedantic-errors -Wall -Wextra -g -o helloWorld helloWorld.c
foo@bar:~$ ./helloWorld
Hello World
```

The flags are worth using by default:

| Flag | Effect |
| --- | --- |
| `-std=c11` | compile against the C11 standard; also `-std=c89`, `-std=c99`, `-ansi` |
| `-pedantic` | warn about anything outside strict ISO C |
| `-pedantic-errors` | make those warnings errors |
| `-Wall` | enable the common warnings |
| `-Wextra` | enable more |
| `-g` | emit debug information |
| `-o` | name the output executable |

`-Wall -Wextra` is not optional in practice. C will compile a great deal of code that is wrong, and the warnings are most of what stands between a program and undefined behaviour.

:::note Two slips in the source's example
It writes `#include "stdio.h"` with quotes, which the same page later explains is the form for **your own** headers; a standard header takes angle brackets. And its shell transcript runs `helloWorld.exe` at a `foo@bar:~$` prompt, mixing a Windows executable name with a Unix shell; on Unix it is `./helloWorld`.
:::

## Comments

`//` to the end of the line, `/* ... */` across lines. The same as Java, which took them from C.

## `#include`

`#include <stdio.h>` is a **preprocessor directive**; every one of them starts with `#`. It tells the preprocessor to paste in the contents of `stdio.h` before compilation begins.

The `.h` extension marks a **header file**, which declares *information about* functions, the **prototypes**: name, return type, parameter types. The definitions live elsewhere and are supplied by the linker.

The two bracket forms differ, and the difference matters:

- **`<stdio.h>`** searches a predetermined set of system directories, which is where the standard library lives;
- **`"myheader.h"`** searches the directory of the source file first, then the system directories.

So angle brackets for library headers, quotes for your own.

## Control flow

These behave as in most languages descended from C, which is most of them.

```c
if (testExpression1) {
    // statements
}
else if (testExpression2) {
    // statements
}
else {
    // statements
}
```

```c
for (initializationStatement; testExpression; updateStatement) {
    // body
}

while (testExpression) {
    // body
}

do {
    // body
} while (testExpression);
```

`break` leaves a loop immediately; `continue` skips to the next iteration.

### `switch`

```c
switch (expression) {
    case constant-expression-1:
        // statements
        break;

    case constant-expression-2:
        // statements
        break;

    default:
        // default statements
}
```

Two constraints that are easy to forget. The expression and every case label must have **integral** type, and each label must be a constant known at compile time, so a `switch` on a string or a variable is not possible. And the `break` is what prevents **fall-through** into the following case; omitting it is legal and occasionally deliberate, which is why forgetting it is such a productive source of bugs.

### `goto`

It exists.

```c
#include <stdio.h>

int main(void)
{
    int num, i = 1;
    printf("Enter the number whose table you want to print? ");
    scanf("%d", &num);
table:
    printf("%d x %d = %d\n", num, i, num * i);
    i++;
    if (i <= 10)
        goto table;
    return 0;
}
```

The source's advice is "just don't use this", which is right for the case shown, where a `for` loop is clearer. The narrow case where it earns its place in real C is unwinding from a deeply nested error path to a single cleanup block at the end of a function, `goto cleanup;`, which is common in the Linux kernel precisely because C has no destructors or `finally`.

## Command-line arguments

`main` may take two parameters: `argc`, the argument **count**, and `argv`, the argument **vector**, an array of strings, which is to say an array of character arrays, which is to say an array of character [[c-pointers-and-memory|pointers]].

```c filename="main.c"
#include <stdio.h>

int main(int argc, char *argv[])
{
    printf("argc=%d\n", argc);

    // the first argument is the name of the executable
    printf("exe name=%s\n", argv[0]);

    for (int i = 1; i < argc; i++)
    {
        printf("argv[%d]=%s\n", i, argv[i]);
    }

    return 0;
}
```

```bash
foo@bar:~$ gcc -std=c11 -pedantic -pedantic-errors -Wall -Wextra -g -o argvExample main.c
foo@bar:~$ ./argvExample arg1 arg2
argc=3
exe name=./argvExample
argv[1]=arg1
argv[2]=arg2
```

`argv[0]` is the program name, so `argc` is always at least $1$ and the real arguments start at index $1$. `argv[argc]` is guaranteed to be `NULL`, which is the other way to walk the list.
