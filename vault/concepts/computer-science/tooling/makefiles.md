---
title: Makefiles
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [reference]
status: draft
sources: ["src:59aa309f64"]
---

# Makefiles

> Rules with timestamps. Everything else `make` does is built on that one idea.

A Makefile decides which parts of a large program need rebuilding. It is most associated with big [[c-language|C]] and [[cpp-classes|C++]] projects — other languages have their own build tools along the same lines, Gradle and Maven for Java — and it is not really about compilation at all: it defines instructions to run depending on which **files have changed**.

`make --help` says whether it is installed. The file is called `Makefile`, with no extension, which is where the name comes from.

## Hello world

```makefile
hello:
	echo "Hello, World"
```

```
foo@bar:~$ make
echo "Hello, World"
Hello, World
```

`make` with no argument builds the **first** target in the file.

## Rules

A Makefile is a set of **rules**:

```makefile
targets: dependencies
	command
	command
```

- **targets** are filenames — usually one per rule, several separated by spaces;
- **commands** are the steps that produce the target, and **must be indented with a tab**, not spaces. This is the single most common way a Makefile fails, and it is worth checking what your editor inserts;
- **dependencies**, also called prerequisites, are filenames that must exist, and be up to date, before the commands run.

Applied back to the first example: `hello` is a target with no dependencies, so in principle the rule exists to create a **file** called `hello`, by running `echo`. `make` and `make hello` do the same thing here, the first because it is the first rule and the second because it was named. Because the rule never creates the file it claims to, it can be run over and over.

## Timestamps

```c
#include "stdio.h"

int main(void) {
    printf("I am a C program");
    return 0;
}
```

```makefile
main:
	gcc main.c -o main
```

Now the target really is created, and the second run does nothing:

```
foo@bar:~$ make
gcc main.c -o main
foo@bar:~$ make
make: `main' is up to date.
```

Which is also wrong, in the way that matters: editing `main.c` and running `make` again still does nothing, because the rule never said the two were related. That is what dependencies are for:

```makefile
main: main.c
	gcc main.c -o main
```

Now `make` compares **modification timestamps**: if the target is missing, or older than any of its dependencies, the commands run; otherwise they do not. That comparison is the whole of `make`, and everything else is a way of writing rules more briefly.

It is also the source of the classic failure: a build that is subtly wrong because a dependency was not declared, so a changed header never triggers a rebuild. Declaring too few dependencies gives a stale binary, and declaring too many only costs time.

:::note
The source ends here, having reached the timestamp rule. Phony targets, variables, automatic variables such as `$@` and `$<`, pattern rules, and generating header dependencies with `gcc -MMD` are all past its scope; [makefiletutorial.com](https://makefiletutorial.com/) is the reference it recommends.
:::
