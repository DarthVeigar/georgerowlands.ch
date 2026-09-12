---
title: C Functions
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [theory, reference]
status: draft
sources: ["src:d2e5791b60"]
---

# C Functions

> Everything is passed by value, which is why half of C is about pointers.

A function must be declared before use. The declaration is a **prototype**: a name, a return type, and the types of the parameters.

```c
#include <stdio.h>

int addNumbers(int a, int b);   // prototype

int main(void)
{
    int n1 = 1, n2 = 2, sum;

    sum = addNumbers(n1, n2);
    printf("sum = %d", sum);

    return 0;
}

int addNumbers(int a, int b) {
    return a + b;
}
```

The prototype exists so the compiler can check the call before it has seen the definition, which is what allows definitions to appear in any order and across files.

## Pass by value

**Every** parameter in C is passed by value: the function receives a copy on its own stack frame, and changes to it are invisible to the caller.

The consequence is immediate and catches everyone once:

```c
#include <stdio.h>

void swap(int a, int b) {
    int temp = a;
    a = b;
    b = temp;
    printf("swap: a=%d, b=%d\n", a, b);
}

int main(void)
{
    int a = 10;
    int b = 5;

    swap(a, b);
    printf("main: a=%d, b=%d\n", a, b);

    return 0;
}
```

`swap` reports the values exchanged and `main` reports them unchanged, because `swap` exchanged its copies.

The fix is to pass the **addresses** and work through them, which is what "pass by reference" means in C: still passing a value, the value just happens to be a [[c-pointers-and-memory|pointer]].

```c
#include <stdio.h>

void swap(int *a, int *b) {
    int temp = *a;
    *a = *b;
    *b = temp;
    printf("swap: a=%d, b=%d\n", *a, *b);
}

int main(void)
{
    int a = 10;
    int b = 5;

    swap(&a, &b);
    printf("main: a=%d, b=%d\n", a, b);

    return 0;
}
```

:::note Two slips in the source's version
Its `printf` inside the pointer version prints `a` and `b` rather than `*a` and `*b`, so it reports the two **addresses** with `%d` instead of the swapped values, which is also a type mismatch.

And its explanation of why the first version fails reads "due to functions in **java** being pass by value". The language is C; Java is where the reader might have met the idea before.
:::

The same mechanism gives **multiple return values**: pass pointers as *out-parameters* and write the extra results through them. C functions return one value, and this is the convention that works around it, which is why so much of the standard library returns a status code and delivers the real result through a pointer.

## Function pointers

A function has an address too, and a variable can hold it. The declaration `int (*f)(int)` reads as "f is a pointer to a function taking an `int` and returning an `int`"; the parentheses around `*f` are required, since without them it would be a function returning `int *`.

```c
#include <stdio.h>

#define LENGTH 5

void map(int a[], int len, int (*f)(int))
{
    for (int i = 0; i < len; i++)
    {
        a[i] = f(a[i]);
    }
}

int inc(int i)
{
    return i + 1;
}

int main(void)
{
    int values[LENGTH] = {88, 56, 100, 2, 25};

    map(values, LENGTH, inc);

    for (int i = 0; i < LENGTH; i++)
    {
        printf("%d ", values[i]);
    }

    return 0;
}
```

```
89 57 101 3 26
```

`inc` is passed by name, with no `&` needed: a function name decays to a pointer to it, just as an array name decays to a pointer to its first element.

This is C's mechanism for **behaviour as a parameter**, and it is what the [[behavioural-patterns#strategy|strategy pattern]] is in a language without objects. It is also how callbacks, dispatch tables and the whole of `qsort` work.

### `qsort`

```c
void qsort(void *base, size_t nitems, size_t size, int (*compar)(const void *, const void *));
```

The signature says everything about how generics work in C: an untyped base pointer, an element count, an element **size** so the sort can move elements it knows nothing about, and a comparison function to supply the only type-specific behaviour.

```c
#include <stdio.h>
#include <stdlib.h>

#define LENGTH 5

int compareInts(const void *a, const void *b)
{
    int x = *(const int *)a;
    int y = *(const int *)b;
    return (x > y) - (x < y);
}

int main(void)
{
    int values[LENGTH] = {88, 56, 100, 2, 25};

    qsort(values, LENGTH, sizeof(int), compareInts);

    for (int i = 0; i < LENGTH; i++)
    {
        printf("%d ", values[i]);
    }

    return 0;
}
```

```
2 25 56 88 100
```

The comparator must return negative, zero or positive, matching [[c-arrays-and-strings|`strcmp`]]'s convention.

:::warning Subtracting in a comparator overflows
The source writes the comparator as `return (*(int *)a - *(int *)b);`, which is the textbook version and is wrong for the full range of `int`. Comparing $2^{31}-1$ with $-1$ gives a subtraction that overflows, which is undefined behaviour and in practice wraps to a **negative** result, so `qsort` concludes the larger value is smaller and produces garbage.

`(x > y) - (x < y)` gives the same three-way answer with no arithmetic that can overflow.
:::

## Macros

A macro is a `#define` with parameters, substituted as **text** in the preprocessing phase. One line unless continued with a trailing backslash.

```c
#include <stdio.h>

#define PRINT(a) \
    printf("value=%d\n", a)

#define MAX(a, b) (((a) > (b)) ? (a) : (b))

int main(void)
{
    int a = 5;
    int b = 4;

    PRINT(a);             // 5
    int c = MAX(++a, b);  // becomes (((++a) > (b)) ? (++a) : (b))
    PRINT(c);             // 7
}
```

Macros can be faster than functions, since they leave no call behind, only the substituted text. They also cannot be stepped through in a debugger, and because they are textual they have failure modes functions do not.

`MAX(++a, b)` is the standard demonstration. It expands to `(((++a) > (b)) ? (++a) : (b))`, which increments `a` **twice**: once in the test, from $5$ to $6$, and once in the chosen branch, from $6$ to $7$. `c` is $7$, not $6$. An argument with a side effect is evaluated as many times as it appears in the body, and there is no way for the macro to prevent it.

:::note Parenthesize everything
The source writes `#define MAX(a, b) ((a) > (b)) ? (a) : (b)` with the arguments parenthesized and **the body not**. That is half the discipline. Without the outer parentheses, `2 * MAX(x, y)` expands to `2 * ((x) > (y)) ? (x) : (y)`, and since `*` binds tighter than `?:` this parses as `(2 * ((x) > (y))) ? (x) : (y)`, which is not a multiplication at all.

The rule is: parenthesize every parameter **and** the whole body.
:::

### Macro operators

**`\`** continues a definition onto the next line.

**`defined`** tests whether a symbol exists, so `#if defined(DEBUG)` is the general form of `#ifdef DEBUG` and can be combined with `&&` and `||`.

**`#`**, the stringizing operator, wraps a parameter in double quotes, turning the argument's *text* into a string literal. Combined with the fact that adjacent string literals are concatenated during preprocessing, it gives a printing macro that names its own argument:

```c
#include <stdio.h>

#define PRINTINT(var) printf(#var "=%d\n", var)

int main(void)
{
    int count = 100;
    PRINTINT(count);   // printf("count" "=%d\n", count) -> printf("count=%d\n", count)
    return 0;
}
```

```
count=100
```

This is the whole basis of C's assertion and logging macros: nothing else in the language can see the source text of an expression.
