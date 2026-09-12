---
title: C++ Types and Variables
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [theory, reference]
status: draft
sources: ["src:f487507905", "src:3c9e200d3a", "src:30444f69e2", "src:a35beb6282"]
---

# C++ Types and Variables

> Everything [[c-types-and-variables|C has]], plus the parts that make it a different language.

C++ inherits C's types and adds to them. Fixed-width types come from `<cstdint>` rather than `<stdint.h>`, which is the general pattern: a C header `x.h` becomes `<cx>` in C++, with its contents in namespace `std`.

## Naming types

`typedef` works as in C, and `using` does the same thing with the name on the left, which reads better and, unlike `typedef`, can be templated:

```cpp
typedef int int32_t;                    // as in <cstdint>
typedef unsigned long long uint64_t;
using INT32 = int;
using UINT64 = unsigned long long;
```

## `auto` and `decltype`

`auto` deduces a variable's type from its initializer. For a function, an `auto` return type is deduced from the `return` statements.

`decltype(expr)` yields the type of an expression without evaluating it.

```cpp
#include <iostream>
#include <string>
using namespace std;

auto foo() { return "foo"; }

int main()
{
    auto x = 7;
    auto f = foo();
    decltype(69) y = x;
    // decltype(69) z = f;   // no: 69 is an int, f is a const char*
    cout << x << endl;
    cout << y << endl;
    cout << f << endl;

    return 0;
}
```

:::note Deduction happens at compile time
The source says that with an `auto` return type "that will be evaluated by return type expression **at runtime**". Nothing here happens at runtime. `auto` and `decltype` are both resolved entirely during compilation; the generated code is identical to what writing the type by hand would produce. That is the whole point, and it is why `auto` costs nothing.
:::

## `const` and `constexpr`

`const` behaves as in C: read-only. `constexpr` is new and stronger: it requires the value or function to be **computable at compile time**, so the result can be baked into the binary and used where a constant expression is required, such as an array bound or a template argument.

```cpp
#include <iostream>
using namespace std;

constexpr int product(int x, int y) { return x * y; }
constexpr size_t length = 100;

int main()
{
    constexpr int x = product(10, 20);   // computed during compilation
    cout << x << endl << length << endl;
    return 0;
}
```

The difference from `#define` is the difference between a language feature and a text substitution: `constexpr` is typed, scoped and visible to the debugger.

## Type conversions

Conversions are **implicit** or **explicit**, and as in C the implicit ones can still lose data.

```cpp
int num_int1 = 9;
double num_double1 = num_int1;    // implicit, int to double

double num_double2 = 3.14;
int num_int2 = num_double2;       // implicit, double to int: 3
```

C++ offers three notations, in increasing order of preference.

**C-style**, `(double) num_int`. Works, and says nothing about what kind of conversion is intended.

**Function-style**, `double(num_int)`. The older C++ spelling, no safer.

**The named cast operators**, which are what modern C++ uses. Their value is that each one asks for a *specific* kind of conversion, so the compiler can refuse the ones that do not apply and a reader can see which was meant. They are also greppable, which a C-style cast is not.

### `static_cast`

A compile-time cast between **related** types. Unrelated types are a compile error.

```cpp
class B {};
class D : public B {};
class X {};

int main()
{
    D* d = new D;
    B* b = static_cast<B*>(d);      // fine: D derives from B
    // X* x = static_cast<X*>(d);   // error: unrelated
    return 0;
}
```

Casting *down*, from base to derived, compiles but is **unchecked**: the compiler takes your word that the object really is a `D`.

### `dynamic_cast`

The checked downcast, performed at **runtime** using [[cpp-inheritance#rtti|RTTI]]. It requires the classes to be polymorphic, and returns `nullptr` when the object is not of the requested type rather than producing a broken pointer.

### `const_cast`

Removes (or adds) `const`.

```cpp
#include <iostream>
using namespace std;

int main()
{
    int x = 50;
    const int* y = &x;
    cout << "old value is " << *y << "\n";
    int* z = const_cast<int*>(y);
    *z = 100;
    cout << "new value is " << *y;   // 100
}
```

This is legal **only because `x` itself is not const**; the `const` was on the pointer. Casting away `const` from a genuinely `const` object and then writing to it is undefined behaviour, and the compiler is entitled to have placed the object in read-only memory. `const_cast` exists mainly for calling older APIs that forgot to mark a parameter `const`.

### `reinterpret_cast`

:::info The source leaves this one as "???? very confussing"
It reinterprets the **bit pattern** at an address as a different type. No conversion happens and no check is made: the bits stay where they are and the compiler is told to treat them as something else.

That is why it is the one to be nervous about. `static_cast<double>(i)` converts a value; `reinterpret_cast<double*>(&i)` claims the integer's bytes are a double, which they are not. Its legitimate uses are narrow: converting a pointer to `char*` to inspect an object's bytes, converting to and from `uintptr_t`, and talking to C APIs that pass things as `void*`. Almost everything else is undefined behaviour.

The ordering to remember is: prefer `static_cast`, use `dynamic_cast` when the answer must be checked, `const_cast` only for other people's missing `const`, and `reinterpret_cast` when you genuinely mean "these bytes, other type".
:::

## Enums and enum classes

Plain `enum` works as in C, with the constants leaking into the enclosing scope and converting freely to `int`.

**`enum class`**, the scoped enumeration, fixes both. Its constants are strongly typed and strongly scoped: they do not implicitly convert to `int`, they do not collide with other names, and values of two different enum classes cannot be compared with each other.

```cpp
#include <iostream>
using namespace std;

int main()
{
    enum class Color { Red, Green, Blue };
    enum class State { Good, Bad };

    int Green = 10;   // no collision: Color::Green does not leak into this scope

    Color x = Color::Green;

    if (x == Color::Red)
        cout << "It's Red\n";
    else
        cout << "It's not Red\n";

    State p = State::Good;

    if (p == State::Bad)
        cout << "Something went wrong\n";
    else
        cout << "All is good\n";

    // if (x == p) ...   // error: different enum types
    // cout << x;        // error: no implicit conversion to int
    cout << int(x);      // 1, with an explicit conversion

    return 0;
}
```

The `int Green = 10;` line is the demonstration: with a plain `enum` it would be a redefinition, and with `enum class` the enumerator lives only inside `Color`.

## Unions

All members of a `union` share one memory location, so it holds at most one of them at a time and occupies only as much space as its largest member.

```cpp
#include <iostream>
using namespace std;

union Record      // occupies as much space as a double
{
    char   ch;
    int    i;
    long   l;
    float  f;
    double d;     // the largest member
    int*   int_ptr;
};

int main() {
    Record t;
    t.i = 5;      // t holds an int
    t.f = 7.25;   // t now holds a float; the int is gone

    cout << t.f << endl;
    cout << t.i << endl;
}
```

```
7.25
1088946176
```

The second number is the bit pattern of the `float` $7.25$ read back as an `int`: sign $0$, exponent $10000001$, mantissa $1101\ldots$, which is `0x40E80000` and $1088946176$ in decimal.

:::warning Reading a member other than the last one written is undefined behaviour in C++
The output above is what every mainstream compiler produces and what the hardware does, and the standard does not sanction it. C has permitted this **type punning** since C99; C++ has not, and only ever guarantees reading the member that was last written.

The supported way to reinterpret bytes in modern C++ is `std::bit_cast` in C++20, or `memcpy`, both of which the optimizer recognizes and compiles to nothing. Unions are for genuinely alternative representations, which is what `std::variant` on [[cpp-standard-library]] does with the tag included.
:::

## Structs

:::warning A C++ struct is a class
The source says "structs can only hold public attributes and no functions". That is C. In C++ a `struct` and a `class` differ in **exactly one respect**: the default access of members and base classes is `public` for a `struct` and `private` for a `class`. A struct can have member functions, constructors, private sections, virtual functions and base classes.

The convention that follows from that, and the reason the distinction survives, is that `struct` signals a plain aggregate of data and `class` signals something with invariants to maintain.
:::

### Padding and packing

A struct occupies contiguous memory, and members are **aligned**: each is placed at an offset that is a multiple of its own alignment, with padding inserted where necessary, and the whole struct is padded up to a multiple of its largest member's alignment. Alignment exists because a misaligned load is slower or, on some architectures, illegal.

The consequence is that **member order changes the size**:

```cpp
struct top {      // 16 bytes total
    char* p;      // 8 bytes on a 64-bit system
    int i;        // 4
    short s;      // 2
    char c;       // 1
                  // 1 byte of padding to reach a multiple of 8
};

struct bottom {   // 24 bytes total
    char c;       // 1
                  // 7 bytes of padding, so the pointer lands on a multiple of 8
    char* p;      // 8
    short s;      // 2
                  // 2 bytes of padding, so the int lands on a multiple of 4
    int i;        // 4
};
```

Same four members, half again the size, purely from the order. Declaring members in **descending size order** is the rule of thumb that avoids it.

`alignof(top)` reports the alignment. It can be overridden with `alignas(4) struct S {};`, or with `#pragma pack(1)` before the declaration and `#pragma pack()` after to restore the default, at the cost of the misaligned accesses alignment was there to prevent.

### Bit fields

Members of integral type can be given an explicit width in **bits**, so several pack into one byte:

```cpp
struct halfbyte_t {
    unsigned int half1 : 4;
    unsigned int half2 : 4;
} halfbyte;
```

Two 4-bit members in a single byte rather than two. Most useful for a group of boolean flags, which would otherwise cost a byte each, and for matching a hardware register or wire format layout exactly.

:::note Left open
The source's `## Namespaces` section, and its `### Scope operator and using` subsection, are both empty headings.
:::
