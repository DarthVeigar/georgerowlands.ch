---
title: C++ Standard Library
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [theory, reference]
status: draft
sources: ["src:b5ee7645b1"]
---

# C++ Standard Library

> Containers, iterators and algorithms, designed so that the algorithms do not know what the containers are.

## `numeric_limits`

A uniform way to ask what an arithmetic type can hold:

```cpp
cout << boolalpha;
cout << "Minimum value for int: " << numeric_limits<int>::min() << '\n';
cout << "Maximum value for int: " << numeric_limits<int>::max() << '\n';
cout << "int is signed: "         << numeric_limits<int>::is_signed << '\n';
cout << "Non-sign bits in int: "  << numeric_limits<int>::digits << '\n';
cout << "int has infinity: "      << numeric_limits<int>::has_infinity << '\n';
```

This is the typed replacement for C's `<limits.h>` macros, and it is usable from a template where `INT_MAX` is not.

Note that `min()` means the smallest **positive** value for floating-point types and the most negative value for integers, which is a genuine trap; `lowest()` is the one that means "most negative" for both.

## The chrono library

Time as typed quantities rather than numbers. Three clocks: `system_clock` is wall time and can jump when the system clock is adjusted, `steady_clock` never goes backwards and is the one to measure durations with, and `high_resolution_clock` is an alias for whichever of those the implementation prefers.

```cpp
using Clock = chrono::steady_clock;
Clock::time_point start = Clock::now();
Clock::duration d = Clock::now() - start;

int64_t ns = chrono::duration_cast<chrono::nanoseconds>(d).count();

using ms_t = chrono::duration<double, milli>;   // a duration type of your own
double ms = chrono::duration_cast<ms_t>(d).count();
```

A `duration` carries its unit in its type, so a millisecond count cannot be added to a nanosecond count by accident: the conversion is required and `duration_cast` is where it is written.

:::note Two things fixed
The source writes `chrono::nanoseconds(d).count()`, which constructs rather than converts and does not compile for an arbitrary duration; `duration_cast` is needed. It also uses `system_clock` for a measurement, where `steady_clock` is the correct choice.
:::

## `pair` and `tuple`

```cpp
pair<int, double> id;
int i = id.first;
double d = id.second;
id = make_pair(3, 5.5);

tuple<int, double, string> tup(1, 2.2, "three");
auto val = get<0>(tup);                              // read
get<1>(tup) = 1.5;                                   // write
size_t s = tuple_size<decltype(tup)>::value;         // 3, at compile time
tup = make_tuple(2, 3.3, "four");
```

`get<N>` takes the index as a **template** argument, because the return type depends on it and so must be known at compile time. [[cpp-containers-and-strings#structured-bindings|Structured bindings]] are the readable way to take one apart.

## `optional`, `any` and `variant`

Three ways of holding "not exactly one known type".

**`optional<T>`** holds a `T` or nothing, which is the honest return type for a function that may fail:

```cpp
optional<string> create(bool b) {
    if (b)
        return "Godzilla";
    return {};              // same as nullopt
}

auto opt = create(true);
if (opt)                                            // or opt.has_value()
    cout << "value set to " << opt.value() << '\n';
cout << create(false).value_or("nothing") << '\n';  // "nothing"
```

`value_or` is on the `optional`, supplying a fallback when it is empty.

:::note The source's example does not compile
It writes `opt.value().value_or("nothing")` on an `optional<vector<char>>`. `value()` yields the contained object, a `vector<char>`, which has no `value_or` and no `operator<<`. `value_or` belongs to the `optional` itself, as above.
:::

**`any`** holds a value of any single type, recovered with a checked cast:

```cpp
any a = 1;
auto a0 = make_any<std::string>("Hello, std::any!\n");
cout << a.type().name() << ": " << any_cast<int>(a) << '\n';
```

`any_cast` to the wrong type throws `bad_any_cast`. This is the escape hatch, and reaching for it usually means the design wanted a variant or an interface.

**`variant`** is a type-safe union: it holds exactly one of a fixed list of types and **remembers which**:

```cpp
variant<int, float> v, w;
v = 12;
int i = get<int>(v);
w = get<int>(v);
w = get<0>(v);       // by index instead of by type
w = v;
// get<double>(v);   // error: not one of the alternatives
// get<3>(v);        // error: no such index
try {
    get<float>(w);   // w currently holds an int
}
catch (bad_variant_access&) {}
```

That remembering is the entire difference from a [[cpp-types-and-variables#unions|raw union]], and it is why reading the wrong alternative throws rather than being undefined behaviour.

## Containers

A **container** stores objects and manages their memory. The library's containers all present the same vocabulary, which is what lets the algorithms be written once.

Every `Container<T>` provides the types:

- `value_type`, the element type `T`;
- `reference` and `const_reference`;
- `iterator` and `const_iterator`;
- `size_type`.

and the operations:

- default, copy and move constructors, and a destructor;
- `begin()` and `end()`, with `cbegin()` and `cend()` for read-only iteration;
- `size()`, `max_size()`, `empty()`.

### `bitset`

A fixed-size sequence of $N$ bits:

```cpp
constexpr bitset<4> b1;
constexpr bitset<4> b2{0xA};                                  // 1010
bitset<4> b3{"0011"};
bitset<8> b4{"ABBA", /*length*/ 4, /*zero*/ 'A', /*one*/ 'B'}; // 0000 0110
```

### Sequence containers

**`vector`**, covered on [[cpp-containers-and-strings]], is the default: contiguous, cache-friendly, $O(1)$ at the back.

```cpp
vector<int> vec = {1, 2, 3};
vec.push_back(5);
vec[1] = 10;
cout << vec.front() << endl;       // 1
cout << vec.capacity() << endl;    // at least 4
vec.pop_back();
```

**`forward_list`** is singly linked, **`list`** doubly linked, and **`deque`** is a double-ended queue with $O(1)$ insertion at both ends:

```cpp
std::deque<int> d = {7, 5, 16, 8};
d.push_front(13);
d.pop_back();                      // takes no argument
for (int n : d) {
    std::cout << n << ' ';         // 13 7 5 16
}
```

The choice between them is almost always `vector`. A linked list wins only when there are many insertions in the middle **and** the position is already known, and even then contiguity often wins on modern hardware.

:::note `pop_back` takes no argument
The source writes `d.pop_back(25);`. `pop_back` removes the last element and returns nothing; there is no value to pass and none returned. That split, `back()` to look and `pop_back()` to remove, is deliberate: a `pop` that returned the element could not be exception-safe.
:::

### Associative containers

**`set`** holds unique sorted keys, with $O(\log n)$ lookup, insertion and removal, normally a red-black tree. **`multiset`** allows duplicate keys.

```cpp
set<string> mySet;
mySet.insert("first");
mySet.insert("second");
mySet.insert("third");
mySet.insert("first");              // already present, ignored
cout << "Set Size = " << mySet.size() << endl;   // 3
mySet.erase("third");
```

**`map`** holds sorted key-value pairs with unique keys; **`multimap`** allows duplicate keys.

```cpp
map<string, int> m { {"CPU", 10}, {"GPU", 15}, {"RAM", 20} };

for (const auto& [key, value] : m) {
    cout << '[' << key << "] = " << value << "; ";
}

m.erase("GPU");
m.insert({"HDD", 50});     // one pair argument
m["SSD"] = 60;             // or subscript, which inserts if absent
```

:::note Two things about `map`
`insert` takes a **single** pair, not two arguments; the source writes `m.insert("HDD", 50)`.

And `operator[]` on a map **inserts a default-constructed value** if the key is absent, which makes `if (m["key"] == 0)` quietly grow the map. `find` or `contains` is the way to ask without modifying.
:::

The **unordered** variants, `unordered_set`, `unordered_multiset`, `unordered_map` and `unordered_multimap`, are hash tables: $O(1)$ average lookup, no ordering, and no iteration order worth relying on.

:::note "Multiple keys with equivalent values"
The source describes `multiset` and `multimap` as allowing "multiple keys with equivalent **values**". It is equivalent **keys** that are allowed; the values were never constrained.
:::

## Iterators

An iterator generalizes a pointer: `begin()` and `cbegin()` give one positioned at the first element, `end()` and `cend()` one positioned **past** the last, which is what makes `while (it != end)` the loop condition and what lets an empty range be expressed at all.

```cpp
template<class Iter> void print(Iter it, Iter end) {
    while (it != end) {
        cout << *it++ << ' ';
    }
    cout << endl;
}
```

:::note Iterators are not pointers
The source says "in C++ all they are are pointers". A raw pointer **is** a valid iterator into a C array, which is the design's elegance, but a `std::list<T>::iterator` is a class wrapping a node pointer, and a `std::map` iterator walks a tree. They are objects that *support the operations* a pointer supports, which is what the algorithms require, and nothing more.
:::

### Iterator adaptors

**Move iterators** turn dereferencing into an rvalue, so elements are [[cpp-copy-and-move|moved]] rather than copied:

```cpp
vector<string> source = { "Move", "iterators", "in", "C++" };
vector<string> destination(make_move_iterator(begin(source)),
                           make_move_iterator(end(source)));
```

**Insert iterators** turn assignment into insertion. `back_insert_iterator` calls `push_back`, `front_insert_iterator` calls `push_front`:

```cpp
vector<int> v{1, 2, 3, 4, 5};
deque<int> d;
copy(v.begin(), v.end(), front_inserter(d));
for (int n : d)
    cout << n << ' ';      // 5 4 3 2 1
```

The reversal is not an error: each element is pushed to the front in turn. These adaptors exist because `copy` writes through an iterator and does not resize anything, so copying into an empty container without one writes past the end.

**Reverse iterators** walk backwards, with `rbegin()` and `rend()`:

```cpp
vector<int> v{1, 2, 3, 4, 5};
for (vector<int>::reverse_iterator it = v.rbegin(); it != v.rend(); ++it)
{
    cout << *it;           // 54321
}
```

**Stream iterators** make a stream look like a range:

```cpp
copy(v.begin(), v.end(), ostream_iterator<int>(cout, " "));
copy_if(v.begin(), v.end(), ostream_iterator<int>(cout, " "),
        [](int x) { return x % 2 != 0; });
```

## Algorithms

`<algorithm>` works on **iterator ranges**, not on containers, which is why one implementation of `find` serves every container and every array. Where a container provides its own version of an algorithm, `map::find` against `std::find`, the member is the one to use: it exploits the structure and is $O(\log n)$ where the generic one is $O(n)$.

**Searching and counting**

- `find(first, last, value)`, `find_if(first, last, pred)`, `find_if_not` return an iterator to the first match, or `last` if there is none.
- `search(first, last, s_first, s_last)` finds the first occurrence of one range inside another.
- `search_n(first, last, count, value)` finds the first run of `count` consecutive elements equal to `value`.
- `count`, `count_if` count matches.
- `mismatch` finds the first position where two ranges differ; `equal` tests whether they are the same.

**Extremes and ordering**

- `min(a, b)`, `max(a, b)` on two values; `min_element(first, last)`, `max_element` over a range.
- `nth_element(first, nth, last)` partially sorts so that the element at `nth` is the one that would be there in a fully sorted range, with everything before it no greater and everything after no smaller. The median in linear time: `nth_element(v.begin(), v.begin() + v.size()/2, v.end())`.
- `lexicographical_compare` compares two ranges as a dictionary would.

**Modifying**

- `copy(first, last, d_first)`, `copy_if`.
- `swap(a, b)` exchanges two values; `iter_swap(a, b)` exchanges what two iterators point at. Selection sort is one line with it:

```cpp
template<class ForwardIt>
void selection_sort(ForwardIt begin, ForwardIt end) {
    for (ForwardIt i = begin; i != end; ++i)
        iter_swap(i, std::min_element(i, end));
}
```

- `fill(first, last, value)`, `fill_n(first, count, value)`.
- `generate(first, last, gen)`, `generate_n` assign values produced by a callable.
- `replace(first, last, old, new)`, `replace_if`, and the `replace_copy` variants that write to a second range.
- `remove`, `remove_if`, `remove_copy`, `remove_copy_if`.
- `transform(first1, last1, d_first, op)` applies a function to each element and writes the results elsewhere, preserving order. This is `map` from functional programming.

:::warning `remove` does not remove anything
It cannot: an algorithm has only iterators and no way to change a container's size. `remove` shuffles the surviving elements to the front and returns an iterator to the new logical end, leaving the tail in an unspecified state.

Actually shortening the container takes the **erase-remove idiom**:

```cpp
v.erase(std::remove(v.begin(), v.end(), value), v.end());
```

C++20 adds `std::erase(v, value)` which does both. The source lists `remove` as working "just like replace", which hides this.
:::

## Exceptions

`throw` and `try`/`catch` as in Java, with two differences that matter.

Exceptions should be caught **by `const` reference**: by value slices a derived exception down to the base type, and by non-const reference gains nothing.

And C++ has no checked exceptions. Rather than declaring what a function throws, you declare when it throws **nothing**, with `noexcept`, which lets the compiler omit unwinding machinery and lets the library choose faster paths, notably using a move constructor during vector reallocation only if it is `noexcept`.

```cpp
try {
    throw runtime_error("example");
} catch (const runtime_error& e) {
    cout << "std::runtime_error: " << e.what() << endl;
} catch (...) {
    cout << "unknown exception" << endl;
}
```

`catch (...)` catches everything, and having caught it you know nothing about it, so it belongs at the outermost level and usually rethrows.
