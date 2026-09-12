---
title: C Pointers and Memory
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [theory, reference]
status: draft
sources: ["src:582459cba6", "src:1596d55ae8"]
---

# C Pointers and Memory

> The feature that makes C what it is, and the one that makes it dangerous.

## Pointers

Every variable occupies a memory location, and every location has an **address**, obtainable with the address-of operator `&`. A **pointer** is a variable whose value is such an address, written with `*` in its type and **dereferenced** with `*` to reach the value it points at.

A pointer carries the **type** of what it points to, which is how the compiler knows how many bytes the target occupies and how far `ptr + 1` advances. A pointer that deliberately points nowhere is set to `NULL`.

![A memory diagram: the variable var holding a value at some address, and the pointer p holding that address, with an arrow from p to var showing what dereferencing follows.](../../../../assets/c-pointers-and-memory/pointers.png)

```c
#include <stdio.h>

int main(void)
{
    int var = 5;
    int *p_var = &var;
    printf("var=%d and its address is %p\n", var, (void *)&var);
    printf("p_var=%p and its address is %p and the value it points to is %d\n",
           (void *)p_var, (void *)&p_var, *p_var);
    return 0;
}
```

Pointers are themselves variables in memory, so they have addresses too, which is what `&p_var` gives and what makes pointers-to-pointers possible.

The casts to `void *` are not decoration: `%p` is specified to take a `void *`, and passing any other pointer type through a variadic function is undefined behaviour. This also answers a question the source leaves as a note to itself, asking why the compiler warns about passing `&p_var` directly.

:::warning Never dereference an uninitialized pointer
An uninitialized pointer holds whatever was at that stack address. Dereferencing it reads or writes an arbitrary location, which may corrupt unrelated data, crash the program, or appear to work. Initialize to `NULL` if there is nothing to point at yet.
:::

:::note How wide is an address
The source says an address "is internally represented as an unsigned int on most systems". Not since 32-bit machines: on a 64-bit system an address is 64 bits and `unsigned int` is usually 32. The integer type guaranteed to hold one is `uintptr_t` from `stdint.h`, and the advice the source gives next, not to think of a pointer as an integer at all, is the right one.
:::

## `void` pointers

A `void *` holds an address of **any** type and cannot be dereferenced, because it does not know how many bytes to read. Casting it to a concrete pointer type supplies that.

```c
#include <stdio.h>

int main(void)
{
    int a = 10;
    void *ptr = &a;
    printf("Address of a is %p\n", ptr);
    printf("Value of a is %d\n", *((int *)ptr));
    return 0;
}
```

This is C's only form of generic programming, and it is how `malloc`, `qsort` and `memcpy` all work: they move or manage bytes without knowing what the bytes mean. The cost is that the compiler cannot check the cast, so getting it wrong is silent.

## `const` and pointers

`const` can qualify the **target** or the **pointer**, and the two are different.

**Pointer to a constant value**, `const` before the type. The value cannot be changed *through this pointer*, though it may still change by other routes, and the pointer itself may be reassigned:

```c
#include <stdio.h>

int main(void)
{
    int val = 10;
    const int *pointer = &val;
    // *pointer = 3;   // rejected: cannot write through this pointer
    val = 4;           // fine: val itself is not const
    pointer = &val;    // fine: the pointer can be repointed
    printf("%d", *pointer);  // 4
}
```

**Constant pointer**, `const` between the type and the name. The address cannot be changed, the value can:

```c
#include <stdio.h>

int main(void)
{
    int val = 10;
    int *const pointer = &val;
    int otherVal = 3;
    // pointer = &otherVal;  // rejected: cannot repoint
    *pointer = 5;            // fine: the target is not const
    printf("%d", *pointer);  // 5
}
```

Both together, `const int *const p`, fixes the pointer and forbids writing through it. The rule for reading these declarations is to read **right to left** from the name: `int *const p` is "p is a const pointer to int"; `const int *p` is "p is a pointer to const int".

:::note Two errors in the source's second example
It comments out `*pointer = &otherVal;` as the thing that does not work, but that line assigns an address **through** the pointer, which is a type error rather than a constness one; the line that the `const` rejects is `pointer = &otherVal;`. And it annotates the output as `// 4` when the preceding statement set the value to $5$.
:::

## Pointers to pointers

A `char **` or `int **` holds the address of a pointer. Going deeper than two levels is legal and almost always a sign that a struct would be clearer.

The reason double pointers exist is that C is **pass by value**: a function receiving an `int *` gets a copy of the pointer, so assigning to it changes only the copy. To let a function change the caller's *pointer*, it must receive the pointer's address.

```c
#include <stdio.h>
#include <stdlib.h>

void foo(int **p)
{
    *p = malloc(sizeof(int));   // replace the caller's pointer
    **p = 5;
}

int main(void)
{
    int *p = malloc(sizeof(int));
    *p = 42;
    free(p);        // release the first block before repointing
    foo(&p);
    printf("%d\n", *p); // 5
    free(p);
    p = NULL;

    return 0;
}
```

:::warning The source's version returns a dangling pointer and then frees the stack
Its `foo` is

```c
void foo(int **p)
{
    int a = 5;
    *ptr = &a;
}
```

with three defects. `ptr` is undefined; the parameter is `p`. It points the caller's pointer at `a`, a **local** that ceases to exist the moment `foo` returns, so the `printf` in `main` reads freed stack: undefined behaviour that usually prints $5$ and is wrong anyway. And `main` then calls `free` on that stack address, which is a second, worse undefined behaviour.

It also leaks: the block `malloc`'d in `main` is never released, because `p` was overwritten.

The version above allocates in `foo`, which is the pattern the example is reaching for and the reason double pointers are used in practice: an allocating function that reports the new block through an out-parameter.
:::

The other common use is arrays of strings, which are arrays of `char *`:

```c
int wordsInSentence(char **s) {
    int w = 0;
    while (*s) {
        w++;
        s++;
    }
    return w;
}

int main(void)
{
    char *word = "foo";
    char **sentence = malloc(4 * sizeof *sentence);

    sentence[0] = word;
    sentence[1] = word;
    sentence[2] = word;
    sentence[3] = NULL;   // sentinel

    printf("total words in my sentence: %d\n", wordsInSentence(sentence));

    free(sentence);
    return 0;
}
```

The `NULL` sentinel is what lets `wordsInSentence` stop without being told a length, and it is the same convention as `argv`.

:::warning The source frees a string literal
Its version ends with `free(word);` where `word = "foo"`. A string literal lives in static, often read-only, storage and was never allocated; freeing it is undefined behaviour. Only the `malloc`'d array is freed above.
:::

## Where memory lives

Three storage durations, and choosing between them is most of what memory management in C is.

**Automatic**, on the **stack**. Ordinary locals. They exist for the enclosing block and vanish at its end. Returning one by value **copies** it, which is correct and can be expensive for a large struct; returning its *address* is the dangling-pointer bug above.

**Static**, for the whole run of the program. Globals, and locals declared `static`.

**Dynamic**, on the **heap**, requested at runtime and released explicitly. This is the only option when the size is not known until the program runs, and the only way to return an object from a function without copying it. It needs `stdlib.h`.

:::note The source says stack where it means heap
Discussing how to return an object from a function, it writes "we can create the object on the stack and then just return the address of the object". That is exactly the bug the warning above describes. The object must be created on the **heap**, which is what `malloc` does and why the section it introduces is about `malloc`.
:::

### `malloc`

```c
void *malloc(size_t size);
```

allocates one block of `size` bytes and returns a pointer to it, or `NULL` if it cannot.

```c
#include <stdio.h>
#include <stdlib.h>

int main(void)
{
    int *ptr;
    int n, i;

    printf("Enter number of elements: ");
    scanf("%d", &n);
    printf("Entered number of elements: %d\n", n);

    ptr = malloc(n * sizeof(int));

    if (ptr) {
        printf("Memory successfully allocated using malloc.\n");

        for (i = 0; i < n; ++i) {
            ptr[i] = i + 1;
        }

        printf("The elements of the array are: ");
        for (i = 0; i < n; ++i) {
            printf("%d, ", ptr[i]);
        }
    }

    free(ptr);
    ptr = NULL;

    return 0;
}
```

Two rules:

- **`malloc` does not initialize the memory.** The block contains whatever was there before, which is why reading it before writing it is a bug that behaves differently every run.
- **Every `malloc` needs a `free`.** Not freeing leaks; freeing twice is undefined behaviour, which is why the pointer is set to `NULL` afterwards. `free(NULL)` is explicitly safe, so the habit costs nothing.

:::note Casting `malloc` is unnecessary
The source writes `ptr = (int*)malloc(...)`. In C, `void *` converts to any object pointer implicitly, so the cast adds nothing and can hide a missing `#include <stdlib.h>`: without the declaration, the compiler assumes `malloc` returns `int`, and the cast silences the warning that would have caught it. The cast **is** required in C++, which is where the habit comes from.
:::

### `calloc`

```c
void *calloc(size_t nmemb, size_t size);
```

takes a count and an element size rather than a total, and **zero-initializes** the block. The two-argument form is not cosmetic: `calloc` checks the multiplication for overflow, where `malloc(n * sizeof(int))` silently wraps on a large `n` and allocates far too little.

```c
ptr = calloc(n, sizeof(int));
```

Otherwise it is used exactly like `malloc`, and freed the same way.
