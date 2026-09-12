---
title: C++ Pointers and Memory
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [theory, reference]
status: draft
sources: ["src:5086d9ce27"]
---

# C++ Pointers and Memory

> Everything [[c-pointers-and-memory|C's pointers]] do, plus references, plus the idiom that makes manual `delete` unnecessary.

## `new` and `delete`

`new` allocates on the heap and `delete` releases, as `malloc` and `free` do in C.

:::note They are not the same as `malloc` and `free`
The source calls `new` and `delete` "equivalent to malloc and free **system calls** in C". Two things.

`malloc` and `free` are **library functions**, not system calls; they manage a pool obtained from the kernel and only occasionally ask for more.

And `new` does strictly more than `malloc`: it allocates **and runs the constructor**, and `delete` runs the **destructor** and then releases. That is why the two families must never be mixed, and why `new[]` must be matched with `delete[]` rather than `delete`.
:::

## RAII

**Resource Acquisition Is Initialization** is the idiom the rest of this page is about, and arguably the central idea of C++.

Acquire a resource in a **constructor** and release it in the **destructor** of a stack-allocated object. The language then guarantees the destructor runs when the object leaves scope, by any route: falling off the end, an early `return`, or an exception propagating through. So the release cannot be forgotten and cannot be skipped.

This is what C++ has instead of `finally` or `defer`, and it applies to every resource, not just memory: file handles, locks, sockets, database transactions.

## Raw pointers

Raw pointers work exactly as in C. In modern C++ they are used only in small scopes, loop bodies and helper functions where performance is critical and **ownership is not in question**. Anything that owns memory should be a smart pointer; a raw pointer should mean "I am looking at this, I am not responsible for it".

`void*` and `const` work as in C.

## References

A **reference** is another name for an existing object. Once bound, either name reaches the same object.

```cpp
#include <iostream>
using namespace std;

int main() {
   int i;
   int& r = i;

   i = 5;
   cout << "Value of i : " << i << endl;            // 5
   cout << "Value of i reference : " << r << endl;  // 5

   r = 3;
   cout << "Value of i : " << i << endl;            // 3
   cout << "Value of i reference : " << r << endl;  // 3

   return 0;
}
```

Three differences from pointers, and they are the reason references exist:

- **there is no null reference.** A reference can always be assumed to name a real object;
- **a reference cannot be rebound.** Assigning to it assigns to the object it names, as the `r = 3` above shows. A pointer can be pointed elsewhere at any time;
- **a reference must be initialized** where it is created. A pointer can be left for later.

So a reference is what to use when something must be present and must not change identity, which covers most function parameters.

## Passing parameters

- **by value**, `void foo(int x)`. Everything is copied, pointers included, which copies the pointer and not what it points at.
- **by pointer**, `void foo(Point* p)`. Conventionally reserved for **out-parameters**, because the `&` at the call site makes the modification visible to a reader.
- **by reference**, `void foo(Person& p)` or `void foo(const Person& p)`. Nothing is copied. `const&` is the default choice for anything non-trivial.

The rule of thumb is to pass by value when the object is no bigger than a couple of pointers and cheap to copy, and by `const&` otherwise.

## Returning values

- **by value**, `double sqrt(double x)` or `Point move(const Point& p, int dx, int dy)`. A temporary is created and returned, which for a large object is a real cost, mitigated by **copy elision**: the compiler is allowed, and since C++17 in many cases required, to construct the result directly in the caller's storage rather than copying it. [[cpp-copy-and-move|Move semantics]] handle the rest.
- **by pointer or reference**, `Point* factory(int x, int y)` or `Point& factory(int x, int y)`. The referent must **outlive the call**, which returning a local does not, and is the same dangling-reference bug as in C.

## Smart pointers

A smart pointer is a stack object holding a heap pointer, whose destructor deletes it. RAII applied to memory. It overloads `->` and `*`, so it is used exactly like the raw pointer it wraps.

`reset()` releases the currently owned object, destroying it, which is how to free early rather than waiting for scope exit. Note that `unique_ptr::release()` is a **different** function: it hands the raw pointer back and gives up ownership **without** destroying anything, which makes the caller responsible again.

:::note Only `unique_ptr` is pointer-sized
The source says smart pointers "have the same size as the encapsulated pointer, either four bytes or eight bytes".

That is true of `unique_ptr` with a stateless deleter, which is the point of it: it compiles to the same code as a raw pointer with a `delete` at the end of scope, and costs nothing. A `shared_ptr` holds **two** pointers, one to the object and one to the control block, so it is twice the size, and its copies and destructions are atomic reference-count operations. That difference is why `unique_ptr` is the default and `shared_ptr` is used when ownership genuinely is shared.
:::

### `unique_ptr`

Sole ownership. It cannot be copied or passed by value, only **moved**, which transfers ownership and leaves the source empty.

```cpp
#include <iostream>
#include <memory>
using namespace std;

class Point {
    double m_x, m_y;
public:
    Point(double x = 0, double y = 0) : m_x(x), m_y(y) {}
};

unique_ptr<Point> PointFactory(const double x, const double y)
{
    return make_unique<Point>(x, y);
}

int main()
{
    auto up1 = make_unique<Point>(1, 2);

    unique_ptr<Point> up2 = move(up1);   // ownership transferred; up1 is now empty

    auto up3 = PointFactory(1, 2);       // returned by value, moved out
    return 0;
}
```

Returning a `unique_ptr` by value is the idiomatic factory: the type states in the signature that the caller now owns the object, which a raw pointer return does not.

:::note Prefer `make_unique` to `new`
The source writes `Point* p = new Point(1, 2); unique_ptr<Point> up1(p);`, which works and leaves `p` as a raw pointer to an object somebody else now owns, ready to be used by accident. `make_unique` never exposes the raw pointer, and it is exception-safe in argument lists where the two-step version is not.
:::

### `shared_ptr`

Reference-counted shared ownership. Copies share one object and one **control block** holding the count; each copy increments it, each destruction decrements it, and the last one out destroys the object and the block.

![A shared_ptr holding two pointers, one to the managed object and one to a control block containing the strong and weak reference counts, with several shared_ptr instances pointing at the same pair.](../../../../assets/cpp-pointers-and-memory/shared-pointer.png)

```cpp
#include <iostream>
#include <memory>
using namespace std;

struct Some {
    int x;
};

void nothing(shared_ptr<Some> p) {   // by value: the count goes up for the call
    p->x = 20;
}

int main() {
    auto one = make_shared<Some>();
    shared_ptr<Some> two;            // empty

    one->x = 10;
    cout << "x: " << one->x << endl;                                    // 10

    nothing(one);
    cout << "x: " << one->x << " RefCount: " << one.use_count() << endl; // 20, count 1

    two = one;
    cout << boolalpha << (one.get() == two.get()) << endl;              // true
    cout << "RefCount: " << one.use_count() << endl;                    // 2

    return 0;
}
```

`use_count` is $1$ after `nothing` returns, because the parameter has been destroyed, and $2$ after the assignment. Passing a `shared_ptr` by value like this is a common inefficiency: it costs two atomic operations for a function that only reads, and taking `const Some&` or `Some*` would cost nothing.

:::note Prefer `make_shared`
`make_shared<Some>()` allocates the object and its control block in **one** allocation, where `shared_ptr<Some>(new Some())` needs two. It is also exception-safe.
:::

### `weak_ptr`

A non-owning observer of an object owned by `shared_ptr`s. It does not affect the count, and it must be converted with `lock()` before use, which returns an empty `shared_ptr` if the object is gone.

Its essential use is **breaking reference cycles**. Two `shared_ptr`s pointing at each other keep each other's count above zero forever, so neither is ever destroyed: a leak that reference counting cannot detect, and the reason a tracing garbage collector exists in other languages.

```cpp
#include <memory>
#include <vector>

struct TreeNode {
    std::weak_ptr<TreeNode> parent;                     // does not own
    std::vector<std::shared_ptr<TreeNode>> children;    // owns
};

int main() {
    std::shared_ptr<TreeNode> root(new TreeNode);

    for (size_t i = 0; i < 100; ++i) {
        std::shared_ptr<TreeNode> child(new TreeNode);
        root->children.push_back(child);
        child->parent = root;
    }

    root.reset();   // destroys the root and, in turn, every child
}
```

Ownership points **down** the tree and observation points **up**. If `parent` were a `shared_ptr`, each child would keep its parent alive and the parent would keep its children alive, and `root.reset()` would free nothing at all.
