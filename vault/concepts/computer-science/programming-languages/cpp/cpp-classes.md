---
title: C++ Classes
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [theory, reference]
status: draft
sources: ["src:7c4aff98c8"]
---

# C++ Classes

> Most of what goes wrong in a C++ class goes wrong in its constructor.

## Constructors

C++'s primitive types have no constructors, so a class member of primitive type is **not** initialized unless the class initializes it.

The obvious way is to assign in the constructor body, and it is the wrong way:

```cpp
#include <iostream>
using namespace std;

class Point {
private:
    double m_x;
    double m_y;

public:
    Point() = default;                 // or Point() {}
    Point(double x, double y) {        // members are already constructed by now
        m_x = x;                       // this is assignment, not initialization
        m_y = y;
    }
};
```

By the time the constructor's body runs, every member has already been constructed. Assigning in the body therefore does the work **twice**: once to default-construct, once to overwrite. For a `double` that is cheap; for a member that is a `std::string` or a container it is a wasted allocation.

The defaulted constructor is worse: it leaves `m_x` and `m_y` holding whatever was at those addresses.

### Member initializer lists

The fix is the **initializer list**, which constructs each member directly with its final value:

```cpp
class Point {
private:
    double m_x;
    double m_y;

public:
    Point() : m_x(0), m_y(0) {}
    Point(double x, double y) : m_x(x), m_y(y) {}
};
```

One construction per member instead of two. Members are initialized in the order they are **declared in the class**, not the order they appear in the list, which is a real source of bugs when one member's initializer reads another.

### Default arguments

The two constructors above collapse into one, since a default constructor is just the general one with defaults supplied:

```cpp
class Point {
private:
    double m_x;
    double m_y;

public:
    Point(const double x = 0, const double y = 0) : m_x(x), m_y(y) {}
};
```

:::warning `Point p1();` does not create an object
The source writes `Point p1();` three times, annotating it "default constructor, very bad nothing is initialized" and later "x and y are 0". Neither is right, and the truth is stranger: **`Point p1();` declares a function** named `p1` taking no arguments and returning a `Point`. No object exists, and `p1.something()` will not compile.

This is the **most vexing parse**: anything that *can* be read as a declaration *is* read as a declaration. The ways to actually default-construct are

```cpp
Point p1;      // default construction
Point p1{};    // brace initialization, and unambiguous
```

which is one of the reasons brace initialization is preferred in modern C++.
:::

## Explicit constructors

A single-argument constructor doubles as an **implicit conversion** from its argument type, which is occasionally what you want and frequently a trap.

```cpp
#include <iostream>
using namespace std;

class Complex {
private:
    double real;
    double imag;

public:
    explicit Complex(double r = 0.0, double i = 0.0)
        : real(r), imag(i)
    {}

    bool operator==(const Complex& rhs) const {
        return real == rhs.real && imag == rhs.imag;
    }
};

int main()
{
    Complex com1(3.0, 0.0);
    cout << (com1 == Complex(3.0)) << endl;
    // without `explicit`, `com1 == 3.0` would silently build a Complex(3.0, 0.0) and compare
    return 0;
}
```

`explicit` forbids the implicit construction, so `com1 == 3.0` becomes a compile error rather than a comparison the author did not write. The guidance is to mark every constructor callable with one argument `explicit` unless the implicit conversion is deliberately part of the design.

:::note The source's comparison line does not compile
It writes `cout << com1 == 3.0 << endl;`. `<<` binds tighter than `==`, so this parses as `(cout << com1) == (3.0 << endl)`, which is nonsense twice over: there is no `operator<<` for `Complex`, and `3.0 << endl` is a shift on a double. The comparison needs its own parentheses, which is the same precedence trap as `a & b == c` on [[c-types-and-variables#operators|the C page]].
:::

## Temporary objects

An object can be constructed without a name, used, and discarded at the end of the full expression:

```cpp
#include <iostream>
using namespace std;

class Point {
    double m_x, m_y;
public:
    Point(double x = 0, double y = 0) : m_x(x), m_y(y) {}

    void print() {
        cout << "(" << m_x << "/" << m_y << ")" << endl;
    }
};

int main()
{
    Point(1, 3).print();
    return 0;
}
```

`Point(1, 3)` here is unambiguously a construction rather than a declaration, because it appears in an expression. Temporaries are also what [[cpp-copy-and-move|move semantics]] exist to make cheap: they are prvalues, and their contents can be stolen rather than copied.

## `const` member functions

Writing `const` **after** the parameter list promises that the function does not modify the object. Reading members is fine; assigning to one is a compile error.

```cpp
#include <iostream>
using namespace std;

class Demo {
    int val;
public:
    Demo(int x = 0) : val(x) {}
    int getValue() const {
        // val++;   // error: this is a const member function
        return val;
    }
};

int main() {
    Demo d(8);
    cout << "The value using object d : " << d.getValue();
    return 0;
}
```

The promise is enforced by the type of `this`, which becomes `const Demo*` inside such a function. That has a consequence worth knowing: a `const` object can only have its `const` member functions called, so **forgetting** `const` on a getter makes the class unusable through a `const` reference, which is how most objects are passed around.
