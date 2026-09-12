---
title: C++ Containers and Strings
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [theory, reference]
status: draft
sources: ["src:65a274cffb", "src:15f4f82173"]
---

# C++ Containers and Strings

> C's arrays still work. There are better options.

## C arrays and the heap

Arrays work as in [[c-arrays-and-strings|C]]. Large arrays go on the heap rather than the stack, and the heap is also the only way to size one at **runtime**, since a C array's length is part of its type.

```cpp
void create(int height) {
    int** triangle = new int*[height];        // array of pointers, on the heap
    for (int i = 0; i < height; i++) {
        triangle[i] = new int[i + 1];         // row i, on the heap
        triangle[i][0] = 1;
        for (int j = 1; j < i; j++) {
            triangle[i][j] = triangle[i - 1][j - 1] + triangle[i - 1][j];
        }
        triangle[i][i] = 1;
    }
    // and who releases all of that?
}
```

Nobody does: the function returns and every row leaks. Writing the matching `delete[]` loop is possible and is exactly the kind of thing that gets forgotten on an early return or an exception, which is what [[cpp-pointers-and-memory#raii|RAII]] exists for.

```cpp
void create(int height) {
    auto triangle = make_unique<unique_ptr<int[]>[]>(height);
    for (int i = 0; i < height; i++) {
        triangle[i] = make_unique<int[]>(i + 1);
        triangle[i][0] = 1;
        for (int j = 1; j < i; j++) {
            triangle[i][j] = triangle[i - 1][j - 1] + triangle[i - 1][j];
        }
        triangle[i][i] = 1;
    }
    // released automatically, in the right order, even on an exception
}
```

:::note Compile time, not runtime
The source says the heap lets you "dynamically allocate the length of the array instead of having to define it at **runtime**". The constraint being escaped is that a C array's length must be known at **compile** time.
:::

### Pointer arithmetic

Works as in C:

```cpp
int iArray[20];                                    // uninitialized
const int size = sizeof(iArray) / sizeof(*iArray); // 20
int* pArr = iArray;
for (int i = 0; i < size; i++) {
    *pArr = i + 1;             // same as iArray[i] = i + 1
    cout << *pArr++ << ' ';
}
cout << endl;
```

The `sizeof(array)/sizeof(*array)` idiom is the only way to recover a C array's length, and it silently gives the wrong answer the moment the array has decayed to a pointer, which is one more reason to use the class below.

## `std::array`

A thin wrapper over a C array of fixed length, with the length in the type and no decay:

```cpp
#include <iostream>
#include <array>
#include <string>
using namespace std;

int main() {
    constexpr size_t size = 4;
    array<string, size> names = { "adam", "berta", "carlo", "doris" };
    int i = 0;
    for (const auto& s : names) {   // it has iterators, so range-for works
        cout << i++ << ": " << s << endl;
    }
}
```

Same layout and same cost as the C array, with `size()`, bounds-checked `at()`, iterators and assignability added. There is no reason to prefer the raw array.

## `std::vector`

A dynamically sized array on the heap, the equivalent of Java's `ArrayList` and the default container in C++.

```cpp
#include <iostream>
#include <vector>
#include <memory>
#include <string>
using namespace std;

int main() {
    vector<string> vnames = { "adam", "berta", "carlo", "doris" };

    vector<shared_ptr<string>> vsp;
    vsp.reserve(vnames.size());   // one allocation instead of several

    for (const auto& s : vnames) {
        vsp.push_back(make_shared<string>(s + ':' + to_string(s.length())));
    }

    for (size_t i = 0; i < vnames.size(); i++) {
        cout << vnames[i] << endl;
        cout << *vsp[i] << endl;
    }
    return 0;
}
```

`reserve` is the detail worth taking from this. A vector grows by allocating a larger block and **moving everything into it**, so filling one without reserving does $O(\log n)$ reallocations and moves every element several times. Reserving the final size when it is known makes it one allocation and no moves.

Note also the distinction `reserve` does **not** change: it sets **capacity**, not **size**. The vector still contains nothing afterwards, which is why the loop still uses `push_back`.

## Structured bindings

:::info The source's open question
Its last section is headed "Binding of values" with the note "??? not sure it is called this jsut splitting no?".

The feature is **structured bindings**, C++17. It unpacks a tuple, pair, array or plain struct into named variables in one declaration:

```cpp
auto [key, value] = *m.begin();             // a map entry
auto [min, max] = minmax_element(begin(v), end(v));

for (const auto& [key, value] : myMap) {    // the common use
    cout << key << " = " << value << endl;
}
```

`auto&` binds them as references to the original members, so they can be modified; `auto` copies. The names are not variables in the ordinary sense but aliases for the members, which is why they cannot be `static` or captured by a lambda in C++17.
:::

## `std::string`

A real string class, used much as in Java, with the C string always reachable underneath:

```cpp
#include <iostream>
#include <string>
using namespace std;

int main() {
    auto name = "George"s;                             // the s suffix makes a std::string
    cout << "size: " << name.size() << endl;           // 6
    cout << "length: " << name.length() << endl;       // 6, the same function
    cout << "name[2]: " << name[2] << endl;            // o
    cout << "c_str: " << name.c_str() << endl;         // a null-terminated const char*
    cout << "substr: " << name.substr(1, 3) << endl;   // eor
}
```

`size()` and `length()` are the same function under two names, kept for compatibility with the container interface and with earlier string classes. `substr(pos, count)` takes a **count**, not an end index, which is the opposite of Java's convention.

## `std::string_view`

A non-owning view of a character sequence: a pointer and a length, nothing else. Passing one costs two words and no allocation, where passing a `std::string` by value copies the characters and taking `const std::string&` forces the caller to have a `std::string` in the first place.

So `void f(std::string_view s)` accepts a `std::string`, a string literal and a `char*` buffer without any of them being converted. The catch is the non-owning part: a `string_view` into a temporary dangles the moment the temporary dies, so it is a parameter type, not a member type.

## String literal types

```cpp
#include <iostream>
using namespace std;

int main() {
    cout << "1 byte: "     << "abcd"   << endl;
    cout << "2 byte wide: " << L"abcd"  << endl;
    cout << "UTF-8: "      << u8"abcd" << endl;
    cout << "UTF-16: "     << u"abcd"  << endl;
    cout << "UTF-32: "     << U"abcd"  << endl;
}
```

```
1 byte: abcd
2 byte wide: 00007FF776D1AC50
UTF-8: abcd
UTF-16: 00007FF776D1AC50
UTF-32: 00007FF776D1AC90
```

Three of the five print an **address**, and the reason is worth understanding rather than working around. `std::cout` is a `char` stream: it has an `operator<<` overload for `const char*` that prints characters, and none for `const wchar_t*`, `const char16_t*` or `const char32_t*`. With no matching overload, the pointer converts to `const void*`, and that overload prints the address.

Printing wide text needs `std::wcout`, and printing UTF-16 or UTF-32 needs a conversion, which is a large part of why UTF-8 in a plain `char` string is the usual choice in modern C++.

## Raw string literals

Escaping backslashes and quotes is tiresome in regular expressions and file paths. `R"delim( ... )delim"` takes everything between the parentheses literally:

```cpp
#include <iostream>
#include <string>
using namespace std;

int main() {
    string text = R"---(This is very "funny"
  I can write whatever I want \\\\\\)---";

    cout << text << endl;
}
```

```
This is very "funny"
  I can write whatever I want \\\\\\
```

The delimiter between `R"` and `(` is arbitrary and may be empty, `R"(...)"`; it exists so that a string containing `)"` can still be written, by choosing a delimiter the text does not contain. Newlines and leading whitespace inside are preserved exactly, which is why the second line keeps its indentation.
