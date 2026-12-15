---
title: Functional C++
type: concept
created: 2026-09-12
updated: 2026-12-07
tags: [theory, reference]
status: draft
sources: ["src:6392764cdd"]
---

# Functional C++

> A lambda is an object with an `operator()`. Knowing that explains everything else on this page.

## Functors

A **functor** is an object callable like a function, made so by [[cpp-overloading|overloading]] `operator()`.

```cpp
enum Mode { Rad, Deg, Gon };

class Sinus {
    Mode m_mode;
public:
    Sinus(Mode mode = Rad) : m_mode(mode) {}
    double operator()(double arg) const {
        switch (m_mode) {
            case Deg: return sin(arg / 180.0 * M_PI);
            case Gon: return sin(arg / 200.0 * M_PI);
            case Rad:
            default:  return sin(arg);
        }
    }
};
```

```cpp
int main() {
    Sinus sinrad;
    Sinus sindeg(Deg);
    cout << sinrad(M_PI / 4);   // called like a function
    cout << sindeg(45.0);       // same value, different unit
}
```

What a functor has that a plain function pointer does not is **state**: `m_mode` is configured at construction and carried into every call. That, and the fact that the call can be inlined because the type is known at compile time, is why the standard algorithms take functors rather than function pointers.

The `default` in the switch is worth keeping. Without a `return` on every path, falling off the end of a non-`void` function is undefined behaviour, and an `enum` variable is not guaranteed to hold one of its named values.

## Lambdas

A lambda is an anonymous functor with syntax:

```cpp
[bias] (int x, int y) -> int { return bias + x + y; }
```

Everything is familiar except the leading brackets, the **capture list**, which says what from the surrounding scope the lambda may use. Static and global variables are always available and need no capture.

| Capture | Meaning |
| --- | --- |
| `[bias]` | `bias` by value |
| `[&bias]` | `bias` by reference |
| `[=]` | everything used, by value |
| `[&]` | everything used, by reference |
| `[this]` | the enclosing object's members, through its `this` pointer |
| `[=, &bias]` | everything by value except `bias` |
| `[factor, &bias]` | `factor` by value, `bias` by reference |

The choice is a lifetime question, not a style one. **By reference** is cheap and dangling the moment the lambda outlives the scope it captured from, which is exactly what happens when a lambda is stored or passed to another thread. **By value** copies and is safe. `[&]` and `[=]` are convenient and hide which is which, so capturing explicitly is the safer habit.

`[this]` captures the **pointer**, so it is a by-reference capture of the object and dangles with it, whatever else the capture list says.

### What the compiler generates

```cpp
void fLambda() {
    int notUsed = 3, byval = 4, byref = 5;
    auto op = [byval, &byref](int i) { ++byref; return i + byval + byref; };
    cout << op(10) << endl;
}
```

becomes roughly

```cpp
void fLambda() {
    int notUsed = 3, byval = 4, byref = 5;
    struct Op {
        const int m_val;     // captured by value: a copy, const by default
        int& m_ref;          // captured by reference: a reference member
        Op(int val, int& ref) : m_val{val}, m_ref{ref} {}
        int operator()(int i) const { ++m_ref; return i + m_val + m_ref; }
    } op(byval, byref);
    cout << op(10) << endl;
}
```

Two things follow from the generated code and explain most lambda behaviour. `notUsed` is not a member, because it was not captured: the object is exactly as big as what it captures. And `operator()` is generated `const`, which is why a by-value capture cannot be modified.

### `mutable`

```cpp
int main() {
    int f = 2;
    // auto l0 = [f](int x) { return x * f++; };          // error: f is const here
    auto l1 = [&f](int x) { return x * f++; };            // modifies the original
    auto l2 = [f](int x) mutable { return x * f++; };     // modifies its own copy

    cout << "value= " << l1(3) << ", f = " << f << endl;  // value= 6, f = 3
    cout << "value= " << l1(3) << ", f = " << f << endl;  // value= 9, f = 4
    cout << "value= " << l2(3) << ", f = " << f << endl;  // value= 6, f = 4
    cout << "value= " << l2(3) << ", f = " << f << endl;  // value= 9, f = 4
}
```

`mutable` removes the `const` from the generated `operator()`, so a by-value capture becomes modifiable. The state then lives **in the lambda object** and persists between calls, which is what the last two lines show: `l2` starts from the $2$ it copied when it was created, not from the $4$ that `f` has reached, and its own counter advances independently.

That is genuinely a closure with private mutable state, and it is why a `mutable` lambda is not a pure function.

## `std::function`

`<functional>` provides `std::function`, a **type-erased** wrapper that can hold anything callable with a given signature: a functor, a lambda, a function pointer, or a bound member function.

```cpp
#include <iostream>
#include <functional>
using namespace std;
using namespace std::placeholders;

struct Funktor {
    float m_div;
    Funktor(float f) : m_div(f) {}
    float operator()(float a, int x) const { return a + x / m_div; }
};

struct Binding {
    float m_div;
    Binding(float f) : m_div(f) {}
    float meth(float a, int x) const { return a + x / m_div; }
};

float foo(float a, int x) { return a + x / 2.0f; }

int main() {
    function<float(float, int)> func;

    func = Funktor(2.0f);                                  // a functor
    Binding binding(2.0f);
    func = bind(&Binding::meth, &binding, _1, _2);         // a bound member function
    func = &foo;                                           // a function pointer
    func = [](float a, int x) { return a + x / 2.0f; };    // a lambda
}
```

All four have **different types** and none of them is a `std::function`; the wrapper stores any of them behind a uniform interface. The cost is real: `std::function` may allocate, and the call is indirect and cannot be inlined, where passing the callable as a template parameter is free. Use `std::function` when the type must be erased, as in a member that holds a callback, and a template parameter otherwise.

:::note Functors and lambdas are not `std::function`s
The source says "functors and lambdas are both instances of functional from the `<functional>` header". They are not instances of anything from that header. A lambda's type is a unique unnamed class the compiler invents; a functor's type is your own class. `std::function` is a separate class that can **wrap** either, and the whole reason it exists is that those types have nothing in common.
:::

:::warning `bind` with no placeholders binds everything
The source writes

```cpp
func = bind(&Binding::meth, &binding, 1.0, 2);   // last arguments are parameters
```

Supplying `1.0` and `2` **fixes** them, producing a callable that takes no arguments at all, which cannot be assigned to a `function<float(float, int)>`.

The placeholders `_1` and `_2` from `std::placeholders` are what leave arguments open, as in the version above. In practice a lambda is clearer than `bind` for almost everything, `[&](float a, int x) { return binding.meth(a, x); }`, which is why `bind` has largely fallen out of use.
:::
