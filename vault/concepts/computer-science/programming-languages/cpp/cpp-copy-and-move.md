---
title: C++ Copy and Move Semantics
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [theory, reference]
status: draft
sources: ["src:9990194fa6"]
---

# C++ Copy and Move Semantics

> Copying a large object to hand it back is wasted work when the source is about to be destroyed anyway. Moving is the language admitting that.

```cpp
string factory() {
    string t = "text";
    return t;          // historically a copy
}
string s = factory();  // and another
s = factory();         // and another
```

Making this cheap is what the rest of the page is for, and it starts with a classification of expressions.

## Value categories

Every expression in C++ has a **value category**, and the two that matter first are:

- **lvalues** have an identity: you can take their address and they usually last a while. In `int x = 3;`, `x` is an lvalue.
- **rvalues** are transient: temporaries, destroyed once they have been used, with no address to take. In `int z = x + y;`, `x + y` is an rvalue, and so is the literal `3`, which is why `&3` does not compile.

Rvalues divide further:

**prvalues**, pure rvalues, which are freshly computed values:

- literals: `42`, `true`, `nullptr`;
- arithmetic and comparison expressions: `a + b`, `a < b`;
- function calls returning by value: `str.substr(1, 2)`.

**xvalues**, eXpiring values, which have identity but are about to end: a call returning an rvalue reference, and member access or array indexing on an rvalue.

The two axes are identity and movability. Expressions with identity, lvalues and xvalues together, are **glvalues**; expressions that can be moved from, xvalues and prvalues together, are **rvalues**.

![The expression category lattice: expression splits into glvalue and rvalue, with lvalue under glvalue only, prvalue under rvalue only, and xvalue in the overlap of both.](../../../../assets/cpp-copy-and-move/value-categories.png)

## Rvalue references

`T&&` binds to an rvalue and **extends its lifetime**, so a temporary can be kept and worked on:

```cpp
#include <iostream>
#include <string>
using namespace std;

int main()
{
    string s1 = "Test";
    // string&& r1 = s1;          // no: s1 is an lvalue
    const string& r2 = s1 + s1;   // a const lvalue reference may bind an rvalue; lifetime extended
    string&& r3 = s1 + s1;        // an rvalue reference binds it; lifetime extended
    r3 += "Test";                 // and it is mutable
}
```

The point is not the lifetime extension but what the type **says**: a parameter of type `T&&` can only be given something the caller is finished with, so the function is free to take its contents apart.

```cpp
#include <iostream>
#include <string>
using namespace std;

string foo(string&& s) {   // s is an rvalue reference, but inside the function s is an lvalue
    s += "456";
    return move(s);        // without move this is a copy
}

int main()
{
    string s = "Test";
    string f = foo(s + "abc");
    // string t = foo(s);   // no: s is an lvalue
    cout << s << endl;      // Test
    cout << f << endl;      // Testabc456
}
```

The subtlety in the middle is the one everybody trips on: **a named rvalue reference is an lvalue**. `s` inside `foo` has a name, so it has identity, so using it copies. `std::move` is what turns it back into an rvalue, and `std::move` does nothing else: it is a cast, it moves nothing, and the move happens in whatever constructor or assignment receives the result.

## Copying and moving

A class that owns a resource needs to say what happens when it is copied and when it is moved. The **rule of five**: if you write any of the destructor, copy constructor, copy assignment, move constructor or move assignment, you probably need all five.

- the **copy constructor** makes an independent duplicate, which for an owned pointer means a **deep** copy, allocating its own;
- the **move constructor** steals the source's resources and leaves the source in a valid but empty state, so its destructor does no harm;
- the two **assignment operators** do the same for an already-constructed target, which additionally means releasing what the target already owned.

```cpp
#include <iostream>
#include <string>
using namespace std;

class Person
{
private:
    string last_name;
    string first_name;
    int* age;

    void invalidate() {
        this->last_name = "";
        this->first_name = "";
        this->age = nullptr;
    }

public:
    explicit Person(const string& last_name_param = "", const string& first_name_param = "", int age_param = 0)
        : last_name(last_name_param), first_name(first_name_param), age(new int(age_param))
    {}

    // copy constructor: deep copy, or both objects would delete the same int
    Person(const Person& source)
        : last_name(source.last_name), first_name(source.first_name), age(new int(*source.age))
    {
        cout << "Copy constructor called" << endl;
    }

    // move constructor: steal the pointer, blank the source
    Person(Person&& source) noexcept
        : last_name(move(source.last_name)), first_name(move(source.first_name)), age(source.age)
    {
        cout << "Move constructor called" << endl;
        source.age = nullptr;
    }

    ~Person() {
        delete age;     // delete on nullptr is safe, which is why invalidate works
    }

    // copy assignment
    Person& operator=(const Person& source) {
        cout << "Copy assignment operator called" << endl;
        if (this == &source)
            return *this;

        last_name = source.last_name;
        first_name = source.first_name;
        delete age;                                     // release what we had
        age = source.age ? new int(*source.age) : nullptr;
        return *this;
    }

    // move assignment
    Person& operator=(Person&& source) noexcept {
        cout << "Move assignment operator called" << endl;
        if (this == &source)
            return *this;

        last_name = move(source.last_name);
        first_name = move(source.first_name);
        delete age;                                     // release what we had
        age = source.age;
        source.age = nullptr;
        return *this;
    }

    void print_info() const {
        cout << "Person object at : " << this
             << " [ Last_name : " << last_name
             << ", First_name : " << first_name
             << ", age : " << (age ? to_string(*age) : "moved-from")
             << ", age address : " << age
             << " ]" << endl;
    }
};

int main()
{
    cout << "Testing copy constructor" << endl;
    Person p1("John", "Snow", 25);
    p1.print_info();
    Person p2(p1);
    p2.print_info();

    cout << "Testing move constructor" << endl;
    Person p3(move(p2));     // move() only makes p2 an rvalue; the constructor does the work
    p3.print_info();
    // p2 is now valid but empty

    cout << "Testing copy assignment" << endl;
    Person p4;
    p4 = p3;
    p4.print_info();

    cout << "Testing move assignment" << endl;
    Person p5;
    p5 = move(p4);
    p5.print_info();
}
```

The give-away in the output is the **age address**: the copy has a new one, the move keeps the source's.

:::warning Three bugs in the source's version
**The assignment operators return `void`.** Assignment must return `T&` for `a = b = c` to work and for the object to be usable in any expression context. Returning `void` silently forbids both.

**The move assignment leaks.** It writes `this->age = source.get_age();` without first deleting the `int` the target already owned. Every move-assignment to a live object loses one allocation.

**The copy assignment crashes on a moved-from source.** It calls `set_age(*source.get_age())`, which dereferences the source's pointer, and `invalidate()` sets that pointer to `nullptr`. It also dereferences the *target's* pointer, which is null if the target was itself moved from. Both paths are guarded above.

Its move constructor also copies the two `string` members rather than moving them, which gives up most of the saving the move was for.
:::

:::note The copy is a copy for a reason
`age` is a raw `int*`, so the copy constructor must allocate a new one. If both objects held the same pointer, both destructors would `delete` it, and the second is undefined behaviour. That is the **double free** that the rule of five exists to prevent, and the reason a class that owns a raw pointer is a class that has to write all five.

The alternative, and the modern answer, is not to own a raw pointer at all: make the member a `std::unique_ptr<int>` and the compiler-generated move operations become correct, the copy operations become correctly deleted, and none of the five needs writing.
:::

## Copy elision

The compiler is permitted, and since C++17 in many cases required, to construct a returned object **directly in the caller's storage**, so no copy or move happens at all. That is why the factory at the top of the page is not as expensive as it looks, and why `return t;` should be written plainly rather than as `return std::move(t);`, which defeats the elision by turning a named object into an expression the compiler can no longer elide.
