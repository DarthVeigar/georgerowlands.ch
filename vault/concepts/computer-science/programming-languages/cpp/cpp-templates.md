---
title: C++ Templates
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [theory, reference]
status: draft
sources: ["src:b5066f72c3"]
---

# C++ Templates

> Java's generics erase types at compile time. C++'s templates generate a separate program for each one.

```cpp
template<typename T> T min(T a, T b) {
    return (a < b) ? a : b;
}

template<class T> T min(T a, T b) {
    return (a < b) ? a : b;
}
```

`typename` and `class` are interchangeable here; the two definitions are identical. `typename` is the clearer word, since the argument need not be a class.

Template parameters need not be types. A **non-type** parameter is a compile-time constant, which is what makes a fixed-size generic container possible:

```cpp
template<class T, int S>
class Array {
    T m_array[S];
public:
    Array() : Array(0) {}
    template<typename E> Array(E val) {
        for (auto& a : m_array) {
            a = static_cast<T>(val);
        }
    }
    const T& operator[](int pos) const { return m_array[pos]; }
    T& operator[](int pos) { return m_array[pos]; }
    void print() const {
        cout << '[' << m_array[0];
        for (int i = 1; i < S; i++) cout << ',' << m_array[i];
        cout << ']' << endl;
    }
};

int main() {
    Array<int, 10> arr;
    arr[3] = 4;
    arr.print();
}
```

`Array<int, 10>` and `Array<int, 11>` are **unrelated types**, because `S` is part of the type. That is the difference from a runtime length, and it is what lets the array live inline rather than on the heap.

The two `operator[]` overloads are the pattern from [[cpp-overloading#the-index-operator|operator overloading]]: `const` for reading, non-`const` returning a reference for writing.

## Generic classes

Template parameters may have **defaults**, which Java's generics cannot:

```cpp
template<typename T> class Vector {
    T* m_array;
    // ...
};

template<typename T = char> class String {   // default is char
    T* m_string;
};
```

### Explicit instantiation

A template is not code until it is **instantiated**; the compiler generates a fresh class or function for every distinct set of arguments, in every translation unit that uses it, on every build. That is the source of C++'s compile times.

Explicit instantiation moves the work to one place:

```cpp
template<typename T> class A {
    T m_t;
public:
    A(T t) : m_t(t) {}
    void f(T t);
};

// in a header: promise that A<int> is instantiated elsewhere
extern template class A<int>;

// in exactly one .cpp: instantiate it here
template class A<int>;
```

## Templates of templates

A template parameter can itself be a template:

```cpp
// takes any Container template specialized on T and an allocator A
template<template<typename, typename> class Container, class T, class A>
std::ostream& operator<<(std::ostream& os, const Container<T, A>& v) {
    os << '[';
    auto it = v.begin();
    if (it != v.end()) os << *it++;
    for (; it != v.end(); it++) os << ", " << *it;
    os << ']';
    return os;
}
```

This prints any standard container that takes an element type and an allocator, `vector`, `list`, `deque`, with one definition.

## Specialization

A **full specialization** replaces the generic definition for one specific argument:

```cpp
template<typename T> T min(T a, T b) {
    return (a < b) ? a : b;
}

template<> char min<char>(char a, char b) {   // case-insensitive for chars
    a = tolower(a);
    b = tolower(b);
    return (a < b) ? a : b;
}
```

### Partial specialization

With several parameters, some can be fixed and others left generic. **Classes only**: function templates cannot be partially specialized, which is why overloading is used instead.

```cpp
template<typename T, class C> class MyClass {};        // generic
template<class C> class MyClass<char, C> {};           // partial

MyClass<int, string> c1;      // generic
MyClass<char, string> c2;     // partial
MyClass<char, iostream> c3;   // partial
```

### Specialization against overloading

```cpp
template<typename T> void foo(T x)  { cout << "Generic" << endl; }
template<> void foo(int* p)         { cout << "Specialized" << endl; }
template<typename T> void foo(T* p) { cout << "Overloaded" << endl; }

int i = 5;
foo(i);    // Generic
foo(&i);   // Overloaded
```

`foo(&i)` picks the **overload**, not the specialization, and the reason is the order of the rules: overload resolution runs first over the primary templates and picks `foo(T*)`, and only then is that template's specializations consulted. The `foo(int*)` specialization above specializes `foo(T)`, not `foo(T*)`, so it is never reached.

The practical rule is to **overload rather than specialize** function templates, precisely because specialization interacts with overload resolution in ways that are hard to predict.

## Alias templates

`typedef` cannot be templated; `using` can, which is the reason to prefer it:

```cpp
// old
typedef array<vector<uint64_t>*, 50> AV50;

// modern, and parameterizable
template<typename T> using MA50 = array<T, 50>;
using MAV50 = MA50<vector<uint64_t>>;

int main() {
    array<vector<uint64_t>*, 50> longWay;
    AV50 shortWay;
    MAV50 aliasWay;
}
```

## Variadic templates

`...` declares a **parameter pack**, a template taking any number of arguments, resolved at compile time:

```cpp
template<typename... Ts> class C {
    size_t types = sizeof...(Ts);      // how many types
};

template<typename... Ts> void func(const Ts&... vs) {
    size_t params = sizeof...(vs);     // how many arguments
}
```

A pack is consumed by peeling off the first element and recursing, with a non-variadic overload as the base case:

```cpp
template<typename First, typename... Rest>
void logging(const First& first, const Rest&... rest) {
    cout << '[' << sizeof...(Rest) << "] ";
    cout << first << ", ";
    logging(rest...);                  // recurse on the remainder
}

// base case, called when one argument is left
template<typename T> void logging(const T& t) {
    cout << "[0] " << t << endl;
}
```

The recursion is **compile-time**: each call instantiates a new function with one fewer parameter, and the generated code is a straight-line sequence with no recursion left in it.

## Perfect forwarding

A function template taking `T&&` has a **forwarding reference**, which binds to both lvalues and rvalues and deduces which it got. The problem is that inside the function, the parameter has a name, so it is an lvalue whatever it was outside, and passing it on would copy.

`std::forward<T>` restores the original category: it forwards lvalues as lvalues and rvalues as rvalues.

```cpp
template<typename First, typename... Rest>
void logging(First&& first, Rest&&... rest) {
    cout << '[' << sizeof...(Rest) << "] ";
    cout << forward<First>(first) << ", ";
    logging(forward<Rest>(rest)...);
}

template<typename T> void logging(T&& t) {
    cout << "[0] " << forward<T>(t) << endl;
}
```

The pair to keep straight: `std::move` **unconditionally** casts to an rvalue, `std::forward` casts **conditionally**, according to what was deduced. Use `move` on something you own, `forward` on a forwarding-reference parameter.

## Template metaprogramming

TMP is computation performed by the compiler, on types and compile-time constants, while the program is being built.

### Manipulating types

```cpp
template<typename T>
struct removeConst {
    typedef T type;
};

template<typename T>
struct removeConst<const T> {   // partial specialization: strips the const
    typedef T type;
};

int main() {
    static_assert(is_same<int, removeConst<int>::type>::value, "Aren't the same");
    static_assert(is_same<int, removeConst<const int>::type>::value, "Aren't the same");
}
```

The whole technique is here: a primary template gives the default answer, a **partial specialization** matches the interesting shape, and the answer is a nested `type` or `value`. `std::move` and `std::forward` are implemented exactly this way, and so is everything in `<type_traits>`.

### Computing values

The factorial is the "hello world" of TMP:

```cpp
template <int N>
struct Factorial {
    static int const value = N * Factorial<N - 1>::value;
};

template <>
struct Factorial<1> {    // base case
    static int const value = 1;
};
```

`Factorial<10>::value` is a constant in the compiled binary; nothing is computed at runtime. Note that the base case at $1$ means `Factorial<0>` recurses without end, which the compiler reports as exceeding its instantiation depth; a base case at $0$ is the safer choice.

Modern C++ would write this as a `constexpr` function instead, which is readable and does the same thing.

#### Integral constants

`std::integral_constant` is the standard wrapper for a compile-time value, and the base of every trait in the library:

```cpp
template<class T, T v>
struct integral_constant {
    static constexpr T value = v;
    typedef T value_type;
    typedef integral_constant<T, v> type;
    constexpr operator T() const noexcept { return v; }
    constexpr T operator()() const noexcept { return v; }
};

template <int N>
struct Factorial : integral_constant<int, N * Factorial<N - 1>::value> {};
template<>
struct Factorial<1> : integral_constant<int, 1> {};
```

`true_type` and `false_type` are `integral_constant<bool, true>` and `<bool, false>`, which is what makes the next technique work.

### Tag dispatch

Different implementations are selected by giving them **different parameter types** derived from a trait, so ordinary overload resolution does the choosing:

```cpp
template<typename T> bool equals(T lh, T rh, true_type);    // floating point
template<typename T> bool equals(T lh, T rh, false_type);   // everything else

template<typename T>
bool equals(T lh, T rh) {
    return equals(lh, rh,
        conditional_t<is_floating_point<T>::value, true_type, false_type>{});
}

template<typename T>
bool equals(T lh, T rh, true_type) {    // floating point: needs tolerance
    return abs(lh - rh) < numeric_limits<T>::epsilon();
}

template<typename T>
bool equals(T lh, T rh, false_type) {
    return lh == rh;
}
```

The tag argument carries no data and exists only to make the two overloads distinguishable.

:::note The source's floating-point branch does not do what its comment says
It marks the `true_type` overload "// imprecision handling" and then writes `return lh == rh;`, which is exactly the exact comparison the branch exists to avoid. A tolerance comparison is written above; the right tolerance for real use is relative rather than a bare epsilon.
:::

### SFINAE

**Substitution Failure Is Not An Error**. When substituting template arguments produces an invalid type, the candidate is silently removed from the overload set instead of the compilation failing.

```cpp
template<typename T>
struct Extrema {
    using type = typename T::value_type;   // substitution: fails if T has no value_type
    type m_min, m_max;
    Extrema(const T& data)
        : m_min(*min_element(begin(data), end(data)))
        , m_max(*max_element(begin(data), end(data))) {}
};

Extrema<vector<int>> x({ 8, 3, 5, 6, 1, 3 });
```

`typename` before `T::value_type` is required, because the compiler cannot otherwise know that a dependent name is a type rather than a static member.

`std::enable_if` turns this into a switch: it has a nested `type` only when its condition is true, so a candidate whose return type mentions it disappears when the condition is false.

```cpp
template<typename T>
enable_if_t<!is_floating_point<T>::value, bool> Equals(T lh, T rh) {
    return lh == rh;
}

template<typename T>
enable_if_t<is_floating_point<T>::value, bool> Equals(T lh, T rh) {
    return abs(lh - rh) < numeric_limits<T>::epsilon();
}
```

:::note `enable_if` against `enable_if_t`
The source writes the return type as `enable_if<cond, bool>`, which is the **struct**, not the type inside it. It needs `typename enable_if<cond, bool>::type`, or the alias `enable_if_t<cond, bool>` used above. Its second overload also carries a stray `false_type` parameter left over from the tag-dispatch example, which would make the two functions non-overlapping for a different reason.
:::

The traits themselves are built from the same parts:

```cpp
template <class T>
constexpr bool is_floating_point_v = _Is_any_of_v<T, float, double, long double>;

template <class T, class... Ts>
constexpr bool _Is_any_of_v = disjunction_v<is_same<T, Ts>...>;

template <class, class>
constexpr bool is_same_v = false;      // two different types
template <class T>
constexpr bool is_same_v<T, T> = true; // partial specialization: the same type
```

`is_same` is two lines and is the whole idea: a default answer, and a partial specialization that matches the case you care about.

## Concepts

C++20's **concepts** name a set of constraints on template parameters, checked at compile time, which is SFINAE with readable syntax and readable error messages.

```cpp
struct S1 {};
struct S2 { using type = int; };

template<typename T>
concept has_type_member = requires { typename T::type; };

static_assert(!has_type_member<S1>);
static_assert(has_type_member<S2>);
```

The `requires` clause states what must be valid; a type satisfying it models the concept. The gain over `enable_if` is not capability but diagnosis: a failed concept says which requirement was not met, where a failed substitution produces the wall of text C++ templates are famous for.
