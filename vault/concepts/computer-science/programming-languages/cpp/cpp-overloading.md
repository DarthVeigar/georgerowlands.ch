---
title: C++ Overloading
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [theory, reference]
status: draft
sources: ["src:f32db7d43c"]
---

# C++ Overloading

> The same name for several functions, and the built-in operators are functions too.

## Function overloading

Several functions may share a name in one scope as long as they differ in the **number or types** of their parameters. They may **not** differ only in return type, because a call site does not always reveal what the return value is used for.

```cpp
class PrintData {
public:
    void print(int i) {
        cout << "Printing int: " << i << endl;
    }
    void print(double f) {
        cout << "Printing double: " << f << endl;
    }
    void print(const char* c) {
        cout << "Printing string: " << c << endl;
    }
};
```

Note `const char*` rather than `char*`: a string literal is a `const char[]`, and binding one to a `char*` has been ill-formed since C++11.

## Operator overloading

Most built-in operators can be given meanings for user-defined types. An overload is an ordinary function with a special name, the keyword `operator` followed by the symbol, with a return type and a parameter list like any other.

There are two forms, and the choice matters:

- as a **member function**, so `x + y` is `x.operator+(y)`, with `this` available and the left operand necessarily of this class's type;
- as a **free function**, so `x + y` is `operator+(x, y)`, with no `this`. Declaring it `friend` inside the class gives it access to private members while leaving it a free function, and it may still be defined outside.

The free form is the one that supports conversions on the **left** operand, which is why `operator<<` and symmetric arithmetic operators are usually written that way.

```cpp filename="Box.h"
#pragma once
class Box {
    double m_length;
    double m_breadth;
    double m_height;

public:
    Box(const double length = 0, const double breadth = 0, const double height = 0)
        : m_length(length)
        , m_breadth(breadth)
        , m_height(height)
    {}

    double getVolume() const {
        return m_length * m_breadth * m_height;
    }
    void setLength(double length)   { m_length = length; }
    void setBreadth(double breadth) { m_breadth = breadth; }
    void setHeight(double height)   { m_height = height; }

    Box operator+(const Box& b) const {
        Box box;
        box.m_length  = this->m_length  + b.m_length;
        box.m_breadth = this->m_breadth + b.m_breadth;
        box.m_height  = this->m_height  + b.m_height;
        return box;
    }
};
```

```cpp filename="main.cpp"
#include <iostream>
#include "Box.h"

using namespace std;

int main()
{
    Box box1(6, 7, 5);
    Box box2(12, 13, 10);

    cout << "Volume of Box1 : " << box1.getVolume() << endl;
    cout << "Volume of Box2 : " << box2.getVolume() << endl;

    Box box3 = box1 + box2;

    cout << "Volume of Box3 : " << box3.getVolume() << endl;
    return 0;
}
```

```
Volume of Box1 : 210
Volume of Box2 : 1560
Volume of Box3 : 5400
```

:::note The source's three output figures are all wrong
It prints $180$, $1440$ and $4860$. The code gives $6 \times 7 \times 5 = 210$, $12 \times 13 \times 10 = 1560$, and $(6{+}12) \times (7{+}13) \times (5{+}10) = 18 \times 20 \times 15 = 5400$.

The quoted values correspond to $6 \times 6 \times 5$, $12 \times 12 \times 10$ and $18 \times 18 \times 15$, that is, to a box whose breadth equals its length, so they appear to have been carried over from a version of the example with different dimensions.
:::

### What cannot be overloaded

`::`, `.`, `.*` and `?:`, along with `sizeof`, `typeid`, `alignof` and the named casts. These are the operators whose meaning the language itself depends on.

:::warning Overloading `&&` or `||` destroys short-circuit evaluation
The built-in versions guarantee that the right operand is not evaluated when the left decides the answer. An overload is an ordinary function call, so **both** operands are evaluated before it runs, and evaluation order between them is unspecified.

Code written against the built-in guarantee, `p != nullptr && p->isValid()`, then dereferences a null pointer. This is why overloading them is essentially never done.
:::

### The index operator

Two decisions, and the second is the one that catches people.

First, **bounds checking**. Good practice is to write a `T at(size_t)` that checks the range and throws, then implement `operator[]` in terms of it, or deliberately not to, which is what the standard containers do: `at` checks, `operator[]` does not.

Second, whether to return **by value or by reference**:

![Four diagrams. With T operator[]() const, reading x = a[1] copies the element into a temporary and then into x, and writing a[1] = x copies x into a temporary that is then discarded. With T& operator[](), both read and write go directly between x and the element.](../../../../assets/cpp-overloading/index-operator.png)

Returning **by value** works for reading and silently breaks writing: `a[1] = x;` assigns into the temporary the operator returned, which is discarded at the end of the statement, so the container never changes. Returning a **reference** makes `a[1]` name the element itself, so both directions work.

The usual pair is therefore a `const` overload returning by value or by `const&` for reading, and a non-`const` overload returning `T&` for writing.

### Increment and decrement

The prefix and postfix forms are distinguished by a **dummy `int` parameter** on the postfix one, which exists only to give the two different signatures.

```cpp
class Point
{
    int m_x, m_y;
public:
    Point& operator++();       // prefix
    Point operator++(int);     // postfix
    Point& operator--();       // prefix
    Point operator--(int);     // postfix

    Point(const int x = 0, const int y = 0)
        : m_x(x), m_y(y)
    {}

    int x() const { return m_x; }
    int y() const { return m_y; }
};

Point& Point::operator++()
{
    m_x++;
    m_y++;
    return *this;
}

Point Point::operator++(int)
{
    Point temp = *this;
    ++(*this);
    return temp;
}

Point& Point::operator--()
{
    m_x--;
    m_y--;
    return *this;
}

Point Point::operator--(int)
{
    Point temp = *this;
    --(*this);
    return temp;
}
```

The return types encode the semantics. Prefix returns a **reference to the incremented object**; postfix must return the **old value by value**, which is why it copies, and why `++it` is preferred over `it++` in loops when the result is discarded.

### Conversion operators

A conversion operator has no return type in its declaration, because the name supplies it:

```cpp
#include <cmath>
#include <iostream>

class Complex {
    double m_real;
    double m_imag;

public:
    Complex(double r = 0.0, double i = 0.0)
        : m_real(r), m_imag(i)
    {}

    double mag() const { return getMag(); }

    operator double() const { return getMag(); }   // conversion to double

private:
    double getMag() const { return sqrt(m_real * m_real + m_imag * m_imag); }
};

int main()
{
    Complex com1(3.0, 4.0);
    std::cout << com1.mag() << std::endl;    // 5

    Complex com2(4.0, 5.0);
    std::cout << com2 << std::endl;          // 6.40312, via the implicit conversion
}
```

`std::cout << com2` has no `operator<<` for `Complex`, so the conversion to `double` is applied and the `double` overload is used. Marking the operator `explicit` prevents that and requires `static_cast<double>(com2)`, which is usually the safer choice for the same reason `explicit` constructors are.

### Literal operators

User-defined literals attach a suffix to a numeric or string literal:

```cpp
#include <iostream>
#include <string>

struct Distance
{
private:
    long double kilometers;
    explicit Distance(long double val) : kilometers(val) {}

    friend Distance operator"" _km(long double val);
    friend Distance operator"" _mi(long double val);

public:
    const static long double km_per_mile;
    long double get_kilometers() const { return kilometers; }

    Distance operator+(Distance other) const {
        return Distance(get_kilometers() + other.get_kilometers());
    }
};

const long double Distance::km_per_mile = 1.609344L;

Distance operator"" _km(long double val) { return Distance(val); }
Distance operator"" _mi(long double val) { return Distance(val * Distance::km_per_mile); }

int main()
{
    // the literal must have a decimal point to bind to a long double operator
    Distance d(402.0_km);
    std::cout << "Kilometers in d: " << d.get_kilometers() << std::endl;    // 402

    Distance d2{ 402.0_mi };
    std::cout << "Kilometers in d2: " << d2.get_kilometers() << std::endl;  // 646.956

    Distance d3 = 36.0_mi + 42.0_km;
    std::cout << "d3 value = " << d3.get_kilometers() << std::endl;         // 99.9364

    return 0;
}
```

The constructor is private and the literal operators are `friend`s, so a `Distance` can only be created **with a unit attached**. That is the pattern's real value: it makes the unit part of the type, so `36.0_mi + 42.0_km` is meaningful and a bare number is not constructible at all. `std::chrono` uses exactly this for `10ms` and `2h`.

### The output operator

```cpp
#include <iostream>

class Date
{
    int m_month, m_day, m_year;
public:
    Date(int m, int d, int y)
        : m_month(m), m_day(d), m_year(y)
    {}

    friend std::ostream& operator<<(std::ostream& os, const Date& dt) {
        os << dt.m_month << '/' << dt.m_day << '/' << dt.m_year;
        return os;
    }
};

int main()
{
    Date dt(5, 6, 92);
    std::cout << dt << std::endl;   // 5/6/92
}
```

Three details are forced rather than chosen. It must be a **free function**, because the left operand is a stream and not a `Date`. It takes and returns `std::ostream&`, which is what makes `cout << a << b` chain. And `friend` is what lets it read the private members without a getter for each.

:::note Left open
The source has an empty `### Assignment operator` heading. Assignment is covered from the copy-and-move side on [[cpp-copy-and-move]], where the two overloads and the self-assignment check are the subject.
:::
