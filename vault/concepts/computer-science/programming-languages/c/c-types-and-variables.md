---
title: C Types and Variables
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [theory, reference]
status: draft
sources: ["src:1596d55ae8"]
---

# C Types and Variables

> A name, a type, and a decision about where in memory it lives.

A variable name starts with a letter or underscore and continues with letters, underscores or digits, and must not be a reserved word. **Declaring** it, `int x;`, reserves the memory its type requires; **initializing** it, `int a = 12;`, gives it a first value. The two can be done together and, crucially, need not be: an uninitialized local variable holds whatever was already at that address.

## Basic types

C's [basic types](https://en.wikipedia.org/wiki/C_data_types#Main_types) have sizes that are **implementation-defined**, varying by machine and compiler. The ranges follow from the sizes and can be checked with [`limits.h`](https://pubs.opengroup.org/onlinepubs/007904975/basedefs/limits.h.html) for integers and [`float.h`](https://pubs.opengroup.org/onlinepubs/007904975/basedefs/float.h.html) for floating point.

Some things worth knowing:

- literals can be **hexadecimal**, `int x = 0xFFFFFF`, or in **scientific notation**, `float x = 1.7e4`;
- **`short`, `long`, `signed` and `unsigned`** modify the numeric types. `short` *may* shrink the type and `long` *may* widen it; the standard only fixes minimum ranges and an ordering. `signed` is the default and changes nothing; `unsigned` moves the range to non-negative values including zero. Except for `int` itself, the word `int` may be dropped, so `long int` and `long` are the same type;
- **fixed-width types** live in [`stdint.h`](https://pubs.opengroup.org/onlinepubs/009696899/basedefs/stdint.h.html), `int32_t` and friends, for when the size actually matters. There is no float equivalent because [[floating-point|IEEE 754]] already fixes the layouts, so `float` and `double` are already the same everywhere that matters.

:::note `short short` is not a thing
The source remarks that "you can also do `long long` and `short short` who knows why?". `long long` is a real type, standard since C99, guaranteed at least $64$ bits. `short short` is **not** valid C; `short` cannot be repeated.

The "who knows why" for `long long` has an answer: when `long` was $32$ bits on most systems and a wider integer was needed, widening `long` would have broken every existing ABI, so a new type was added instead.
:::

## Enums

An `enum` restricts a variable to named values, which are integer constants underneath. Unspecified values count up from the previous one, starting at $0$.

```c
#include <stdio.h>

int main(void)
{
    enum planets {mercury, venus, earth, mars, jupiter, saturn, uranus};
    enum planets home = earth;
    printf("Our home is the %d. planet from the sun.\n", home + 1);

    enum days {monday = 1, tuesday, wednesday, thursday, friday, saturday = 10, sunday};
    printf("Level of motivation on a monday is %d and on a tuesday %d.\n", monday, tuesday);
    printf("On saturday it is %d and sunday %d.\n", saturday, sunday);
}
```

`earth` is $2$, so `home + 1` is $3$. `monday` is explicitly $1$ so `tuesday` is $2$; `saturday` is explicitly $10$ so `sunday` is $11$. Note that the enum constants are ordinary integers with no type safety: nothing stops `enum planets home = 47;`.

## Booleans

C had no boolean type until C99. Three ways, in historical order.

**`_Bool`**, the C99 built-in, holding $0$ for false and $1$ for true:

```c
_Bool x = 1;
_Bool y = 0;
if (x) { /* runs */ }
if (!y) { /* also runs */ }
```

**An enum with a `typedef`**, which is what code predating C99 does, and works because enum constants are integers:

```c
typedef enum { FALSE, TRUE } Boolean;
```

**`stdbool.h`**, from C99 onwards, which is just `_Bool` with readable names and is what to use:

```c
#include <stdbool.h>

bool x = true;
bool y = 0;
```

Underneath, all three are integers, and any non-zero value is true.

## Format specifiers

`printf` and its relatives take a format string whose specifiers say how to interpret each argument:

| Specifier | Output | Example |
| --- | --- | --- |
| `d` or `i` | signed decimal integer | `392` |
| `u` | unsigned decimal integer | `7235` |
| `o` | unsigned octal | `610` |
| `x` / `X` | unsigned hexadecimal, lower / upper case | `7fa` / `7FA` |
| `f` / `F` | decimal floating point | `392.65` |
| `e` / `E` | scientific notation | `3.9265e+2` |
| `g` / `G` | whichever of `%e` and `%f` is shorter | `392.65` |
| `a` / `A` | hexadecimal floating point | `-0xc.90fep-2` |
| `c` | character | `a` |
| `s` | string of characters | `sample` |
| `p` | pointer address | `b8000000` |
| `n` | prints nothing; stores the count of characters written so far through a `signed int *` argument | |
| `%` | a literal `%` | `%` |

Width, padding and precision go between the `%` and the specifier:

```c
#include <stdio.h>

int main(void)
{
    printf("Characters: %c %c \n", 'a', 65);
    printf("Preceding with blanks: %10d \n", 1977);
    printf("Preceding with zeros: %010d \n", 1977);
    printf("Some different radices: %d %x %o %#x %#o \n", 100, 100, 100, 100, 100);
    printf("floats: %.2f %+.0e %E \n", 3.1416, 3.1416, 3.1416);
    printf("Width trick: %*d \n", 20, 10);
    printf("%s", 0 ? "true" : "false");
    return 0;
}
```

`%c` with `65` prints `A`, since the argument is an integer character code. `%*d` takes the width from the argument list rather than the format string. The [documentation for `printf`](https://www.cplusplus.com/reference/cstdio/printf/) has the rest.

:::warning `%n` is a security hole
`%n` writes through a pointer taken from the argument list, which is what makes **format string attacks** possible: a program that passes user input as the format string, `printf(userInput)` rather than `printf("%s", userInput)`, hands the attacker an arbitrary memory write. Most modern libc implementations disable `%n` in writable format strings for this reason. Never pass untrusted data as a format string.
:::

## Operators

C's operators behave as in the languages that copied them. The precedence table is the part worth having to hand, since C has more levels than most and some of them surprise:

| Precedence | Operators | Associativity |
| --- | --- | --- |
| 1 | `++` `--` (postfix), `()` call, `[]` subscript, `.` and `->` member access, compound literals | left to right |
| 2 | `++` `--` (prefix), unary `+` `-`, `!` `~`, `(type)` cast, `*` dereference, `&` address-of, `sizeof`, `_Alignof` | right to left |
| 3 | `*` `/` `%` | left to right |
| 4 | `+` `-` | left to right |
| 5 | `<<` `>>` | left to right |
| 6 | `<` `<=` `>` `>=` | left to right |
| 7 | `==` `!=` | left to right |
| 8 | `&` bitwise AND | left to right |
| 9 | `^` bitwise XOR | left to right |
| 10 | `&#124;` bitwise OR | left to right |
| 11 | `&&` | left to right |
| 12 | `&#124;&#124;` | left to right |
| 13 | `?:` | right to left |
| 14 | `=` and all the compound assignments | right to left |
| 15 | `,` | left to right |

The row to memorize is that the **bitwise operators bind more loosely than the comparisons**, so `a & b == c` parses as `a & (b == c)`, almost never what was meant. Parenthesize bitwise expressions.

### Casting

Conversion between types is either **implicit**, applied automatically, or **explicit**, written as a cast:

```c
(int) 25.1 + (int) 27.435   // 25 + 27 = 52
```

Converting to a floating-point type of at least the same width is silent because nothing is lost. Converting to an integer truncates toward zero, discarding the fractional part, and the standard requires that to be written out.

:::note Implicit does not mean lossless
The source says "double to float is implicit as no data is lost". It is implicit, and data **is** lost: `double` has $52$ mantissa bits and `float` has $23$, so the conversion rounds. The rule is not about loss but about whether the language requires you to acknowledge it, and narrowing floating-point conversions are one of the places where it does not, which is why `-Wconversion` exists.
:::

### `sizeof`

```c
int x = 3;
printf("An int takes up %zu bytes and a double %zu\n", sizeof(x), sizeof(double));  // 4 and 8
```

`sizeof` reports the bytes a type or variable occupies, and it is evaluated at **compile time**, so it costs nothing at runtime.

:::note `sizeof` returns `size_t`
The source prints it with `%ld`. The type is `size_t`, whose matching specifier is `%zu`. On a platform where `size_t` and `long` differ, `%ld` is undefined behaviour, and it is the kind that works on the machine it was written on.
:::

## Scope and lifetime

Every identifier must be declared before use, and where it is declared determines what can see it.

Identifiers in the same block must be **unambiguous**. An inner block sees the outer block's identifiers and may **shadow** them by redeclaring the same name.

```c
#include <stdio.h>

int main(void)
{
    int x = 6;
    {
        int x = 9;
        {
            int x = 10;
            printf("%d", x);  // 10
        }
        printf("%d", x);      // 9
    }
    printf("%d", x);          // 6
}
```

:::note Two things fixed in this listing
The source says identifiers in a block "must be ambiguous", where it means **unambiguous**; and its version of the program is missing four semicolons, so it does not compile.
:::

### Global

A variable declared outside every block is **global**: it lives for the whole run of the program and can be reached from another file by declaring it there with `extern`.

```c filename="main.c"
#include <stdio.h>

int x = 5; // global

int main(void)
{
    printf("%d", x); // 5
}
```

### `static`

`static` on a global restricts its visibility to **this file**, which is C's only form of encapsulation across translation units and the reason it appears on almost every helper function in a well-organized C program.

`static` on a **local** variable means something different: the variable keeps its value between calls, because it is stored with the globals rather than on the stack.

```c
#include <stdio.h>

int inc(void)
{
    static int count = 0;
    count++;
    return count;
}

int main(void)
{
    printf("%d ", inc()); // 1
    printf("%d ", inc()); // 2
    return 0;
}
```

Two keywords spelled the same, doing unrelated things, which is a well-known wart.

## Constants

### `#define`

A preprocessor substitution, applied as text before compilation. No type, no `=`, no semicolon:

```c
#include <stdio.h>
#define PI 3.14

int main(void)
{
    printf("%f", PI);
    return 0;
}
```

Definitions can be made conditional on other definitions, which is how portable C is written:

```c
#define X 2

#if X == 1
    #define Y 1
#elif X == 2
    #define Y 2
#else
    #define Y 3
#endif
```

and code can be included or excluded by whether a symbol is defined at all:

```c
#define UNIX 1

int main(void)
{
    #ifdef UNIX
    printf("UNIX specific function calls go here.\n");
    #endif
    printf("C has some weird things.\n");

    return 0;
}
```

### `const`

`const`, added in C90, makes a variable read-only.

```c
const double PI = 3.14;
```

It is more flexible than `#define` because it has a **type**, so the compiler checks its use and the debugger can see it, where a macro is gone by the time the compiler runs.

:::note The source's example and its performance claim
It writes `const int PI = 3.14;`, which truncates to $3$, and then says `const` is "better for performance" than `#define`. Neither is really true: the type should be `double`, and a `#define` is substituted before compilation so it cannot be slower. The genuine advantages of `const` are type checking, scoping and debuggability.
:::

## Reading input

`scanf`, from `stdio.h`, reads from standard input and parses it with the same specifier language as `printf`, splitting on whitespace.

```c filename="main.c"
#include <stdio.h>

int main(void)
{
    char str[100];
    int i;
    printf("Enter a word followed by a space and a number: ");
    // pass pointers to where the values go; str is already a pointer to its first element
    int tokensRead = scanf("%99s %d", str, &i);

    printf("%d tokens were read, str: %s and i: %d", tokensRead, str, i);

    return 0;
}
```

`scanf` returns the number of items successfully assigned, which is the only way to tell whether the input matched, and ignoring it is the usual bug.

:::warning `%s` without a width is a buffer overflow
The source writes `scanf("%s %d", str, &i)` into a `char str[100]`. `%s` with no width reads until whitespace **however long the input is**, straight past the end of the buffer. This is the vulnerability behind a large share of historical remote exploits.

The width must be one less than the buffer, `%99s` for `char[100]`, leaving room for the terminator. Better still, read a whole line with `fgets` and parse it afterwards.
:::
