---
title: C Arrays and Strings
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [theory, reference]
status: draft
sources: ["src:58368bcd06", "src:4123f4667e"]
---

# C Arrays and Strings

> An array is a block of memory and a length you have to remember yourself. A string is an array with a convention.

## Arrays

An array holds multiple values of one type, with the count fixed at declaration and elements indexed from $0$.

**Nothing checks the index.** An access outside $0$ to $\text{length}-1$ is not caught by the compiler and does not raise an error; it reads or writes whatever is at that address, which may crash, may corrupt something else, or may appear to work. This is the single largest source of memory-safety bugs in C, and it follows directly from an array being an address rather than an object.

```c
#include <stdio.h>

void printIntArray(int arr[], int length){
    printf("%d", arr[0]);
    for(int i = 1; i < length; i++) {
        printf(", %d", arr[i]);
    }
    printf("\n");
}

int main(void)
{
    int empty[1];
    int marks[5] = {19, 10, 8, 17, 9};
    int otherMarks[] = {1, 2, 3};              // length inferred
    int moreMarks[5] = {[2] = 10, [4] = 40};   // designated initializers; the rest are 0

    printIntArray(empty, 1);
    printIntArray(marks, 5);
    printIntArray(otherMarks, 3);
    printIntArray(moreMarks, 5);

    return 0;
}
```

```
-410826608
19, 10, 8, 17, 9
1, 2, 3
0, 0, 10, 0, 40
```

The first line is the interesting one.

:::warning Local arrays are not zero-initialized
The source says "arrays are initialized with the default value of that type", and its own output contradicts it: `int empty[1];` prints `-410826608`, which is whatever was on the stack.

The actual rules are:

- an array with **automatic** storage, a plain local, is uninitialized;
- an array with **static** storage, global or `static`, is zero-initialized;
- an array with **any** initializer has the unlisted elements zeroed, which is why `moreMarks` prints zeros and why `int x[100] = {0};` is the idiom for a cleared array.
:::

Note also what `printIntArray(int arr[], int length)` says: the array **decays to a pointer** when passed, the `[]` is cosmetic, and the length has to be passed separately because `sizeof` inside the function would report the size of a pointer.

### Multidimensional arrays

Arrays of arrays, `int grid[3][4]`, laid out contiguously in **row-major** order. Two dimensions read as a table; more than that becomes hard to follow quickly.

### Pointer arithmetic

An array's name is a pointer to its first element, and arithmetic on a pointer moves in **units of the pointed-to type**, not bytes. `ptr + 1` on an `int *` advances four bytes on a typical machine.

```c
#include <stdio.h>

void printIntArray(int *arr, int length) {
    int *arr_end = arr + length;
    for (int *ptr = arr; ptr < arr_end; ptr++) {
        printf("%p\t%d\n", (void *)ptr, *ptr);
    }
}

int main(void)
{
    int marks[] = {19, 10, 8, 17, 9};
    int *ptr = marks;   // same as &marks[0]
    printIntArray(ptr, 5);

    return 0;
}
```

Indexing is defined in terms of this: `arr[i]` **means** `*(arr + i)`, which is also why the notorious `i[arr]` compiles and does the same thing.

## Strings

A string in C is an array of `char` terminated by the **null character** `'\0'`, which is not the same as `NULL`, the null pointer. The compiler appends it to every string literal, so a string always occupies one byte more than its visible length. `strlen` from `string.h` walks to the terminator to find the length, which makes it $O(n)$ rather than $O(1)$.

```c
#include <stdio.h>
#include <string.h>

size_t getStringLength(char *str)
{
    size_t count;
    for (count = 0; str[count] != '\0'; ++count)
        ;
    return count;
}

int main(void)
{
    char a[6] = {'h', 'e', 'l', 'l', 'o', '\0'};
    char b[] = {'h', 'e', 'l', 'l', 'o', '\0'};
    char c[] = "hello";      // string literal
    char d[] = {"hello"};
    char e[50] = "hello";    // room to spare
    char f[5] = "hello";     // too short: no room for '\0'

    printf("%s length=%zu strlen=%zu\n", a, getStringLength(a), strlen(a));
    printf("%s length=%zu strlen=%zu\n", b, getStringLength(b), strlen(b));
    printf("%s length=%zu strlen=%zu\n", c, getStringLength(c), strlen(c));
    printf("%s length=%zu strlen=%zu\n", d, getStringLength(d), strlen(d));
    printf("%s length=%zu strlen=%zu\n", e, getStringLength(e), strlen(e));
    printf("%s length=%zu strlen=%zu\n", f, getStringLength(f), strlen(f));
    return 0;
}
```

```
hello length=5 strlen=5
hello length=5 strlen=5
hello length=5 strlen=5
hello length=5 strlen=5
hello length=5 strlen=5
hellohello length=10 strlen=10
```

The first five agree. The sixth does not, and the reason is the whole lesson of the page.

:::warning The last line is undefined behaviour, not a feature
`char f[5] = "hello"` is legal C and stores exactly five characters with **no terminator**, because there is no room for one. Every string function then runs off the end of `f` looking for a `'\0'`, and here it happens to find `e` laid out next to it in memory, which is why the output reads `hellohello`.

That result depends entirely on the stack layout the compiler chose. A different compiler, a different optimization level, or a different arrangement of locals gives a different answer, and there is no guarantee it terminates at all. Read it as a demonstration of what a missing terminator does, not as behaviour to rely on.
:::

### Wide characters

A `wchar_t` holds a character code wider than a `char`, for text outside the $256$ values a byte can hold. Wide-string literals take an `L` prefix, and the wide-character functions mirror the narrow ones with a `w` in the name: `wcslen` for `strlen`.

```c
#include <stdio.h>
#include <wchar.h>
#include <locale.h>

int main(void)
{
    setlocale(LC_ALL, "");
    wchar_t w = L'A';
    wchar_t *p = L"Hello!";
    size_t length = wcslen(p);
    wprintf(L"Wide character: %lc\n", w);
    wprintf(L"Wide string with length %zu: %ls\n", length, p);
    return 0;
}
```

:::note Three corrections to the wide-character section
**ASCII is 128 values, not 256.** The source says "a char can take 256 values which corresponds to entries in the ascii table". A `char` holds $256$ values; ASCII defines $128$. The upper half is whatever the locale's code page says.

**`wchar_t` is not 16 bits everywhere.** The source says it "takes up twice the space" and holds $65536$ values "which corresponds to unicode values". It is $16$ bits on Windows and $32$ on Linux and macOS, and Unicode has over a million code points, so $65536$ has not been enough since 1996. This is exactly why portable code uses `char16_t`, `char32_t` or UTF-8 in plain `char` rather than `wchar_t`.

**The listing does not compile or work.** It calls `wcslen` without `<wchar.h>`, and prints a `wchar_t` with `%c` and a wide string with `%S` through the narrow `printf`. The version above includes the header, sets the locale, and uses `wprintf` with `%lc` and `%ls`.
:::

### Converting

```c
#include <stdio.h>
#include <stdlib.h>

int main(void)
{
    char number[] = "123.321 hello";
    char *restL;
    char *restF;

    int i = atoi(number);      // 0 on failure, indistinguishable from a real 0
    long l = atol(number);
    double f = atof(number);

    strtol(number, &restL, 10);  // third argument is the base
    strtod(number, &restF);

    printf("%s = %d\n", number, i);
    printf("%s = %ld\n", number, l);
    printf("%s = %f\n", number, f);
    printf("%s\n", restL);
    printf("%s\n", restF);
    return 0;
}
```

```
123.321 hello = 123
123.321 hello = 123
123.321 hello = 123.321000
.321 hello
 hello
```

The `strto*` family is the one to use. It stops at the first character it cannot consume and **writes that position back** through the second argument, so the caller can tell how much was parsed and whether anything was. The `ato*` family cannot: it returns $0$ both for the string `"0"` and for input that was not a number at all.

### Comparing

```c
char str1[] = "Hello Earth";
char str2[] = "Hello World";

strcmp(str1, str2);          // -18
strncmp(str1, str2, 5);      // 0
```

`strcmp` returns negative, zero or positive according to lexicographic order, and **only the sign is specified**. The $-18$ here is `'E' - 'W'`, which glibc happens to return; portable code tests `< 0`, `== 0` or `> 0` and nothing finer. `strncmp` compares at most the first $n$ characters, which is why the first five match.

### Classifying

```c
#include <ctype.h>

char c = 'c';
islower(c);  // 1
isupper(c);  // 0
isalpha(c);  // 2
isdigit(c);  // 0
isalnum(c);  // 2
isspace(c);  // 0
```

Here too, only **zero or non-zero** is specified. The $2$ that `isalpha` returns is a glibc implementation detail, from the bitmask it uses internally, and testing for $1$ rather than for truth is a portability bug.

These functions also take an `int` whose value must be representable as an `unsigned char` or be `EOF`. Passing a plain `char` that happens to be negative is undefined behaviour, which is why real code writes `isalpha((unsigned char)c)`.

:::note Four sections left empty
The source has headings for **Searching**, **Copying**, **Concatenating** and **Tokenizing** with nothing under them. Those would be `strchr` and `strstr`, `strcpy` and `strncpy` and `memcpy`, `strcat` and `strncat`, and `strtok`. Left open, with the standing warning that the unbounded members of each family, `strcpy` and `strcat`, are the classic buffer overflow.
:::
