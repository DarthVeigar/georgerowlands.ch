---
title: C++ Stream I/O
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [theory, reference]
status: draft
sources: ["src:d01c2380a3"]
---

# C++ Stream I/O

> `printf` with the format string replaced by the type system.

## Standard streams

Where C uses `scanf` and `printf`, C++ uses byte streams: objects of `istream` for input and `ostream` for output.

Four are provided:

| Object | Purpose |
| --- | --- |
| `cin` | standard input |
| `cout` | standard output |
| `cerr` | standard error, unbuffered |
| `clog` | standard error, buffered |

`cerr` being unbuffered is the same reasoning as in [[c-file-io#buffering|C]]: an error message must appear even if the program dies immediately afterwards.

## Formatted and unformatted

**Formatted** I/O uses `<<` and `>>`, which convert between objects and their text representation. The overload is chosen by the **type** of the operand, which is the entire advantage over `printf`: there is no format string to get out of step with the arguments, and a user-defined type participates by providing [[cpp-overloading#the-output-operator|its own output operator]].

**Unformatted** I/O uses `read()` and `write()`, which move bytes.

```cpp
#include <iostream>
using namespace std;

int main() {
    constexpr int nColumns = 4;
    cout << "ASCII table" << endl << endl;
    for (int i = 32; i < 128; i++) {
        cout.width(3);
        cout.fill('0');
        cout << i << " = 0x";
        cout.setf(ios::hex, ios::basefield);
        cout.setf(ios::uppercase);
        cout << i << ": ";
        cout.setf(ios::dec, ios::basefield);
        cout << (char)i << '\t';
        if (i % nColumns == nColumns - 1)
            cout << endl;
    }
}
```

Note `width` behaves unlike the other settings: it applies to the **next** output only and then resets, where `fill` and the format flags persist until changed.

Reading booleans as words rather than digits:

```cpp
cin.setf(ios::boolalpha);
cin >> boolValue;
```

Error handling on input:

```cpp
if (cin.good()) {            // or just: if (cin)
    cout << "Input is: " << i << endl;
} else {
    cin.clear();             // reset the error state
    getline(cin, s);         // consume the offending line
    stringstream ss(s);
    cout << "No number was entered, instead the strings: ";
    while (ss >> s) {
        cout << "[" << s << "]";
    }
    cout << endl;
}
```

`clear()` resets the state; without it, every subsequent read on the stream fails immediately. Consuming the bad input afterwards is separate and equally necessary, or the next read hits the same characters again.

## Manipulators

Manipulators set the same flags with far less noise:

```cpp
// before
cout.setf(ios::hex, ios::basefield);
cout.setf(ios::uppercase);
cout << i << endl;

// after
cout << hex << uppercase << i << endl;
```

They work because they are **functions**, and `ostream` has an `operator<<` overload taking a function pointer, which it calls on itself. `endl` is exactly that:

```cpp
ostream& endl(ostream& os) {
    os.put('\n');
    os.flush();
    return os;
}
```

Which also explains the usual advice to prefer `'\n'`: `endl` flushes, and flushing after every line in a loop is a real cost. Use `endl` when the output must appear now, `'\n'` otherwise.

| Manipulator | Effect |
| --- | --- |
| `setw(int)` | field width for the next output |
| `setfill(char)` | padding character |
| `setprecision(int)` | significant digits for floating point |
| `setbase(int)` | numeric base |
| `showpos` / `noshowpos` | show or hide a `+` on positive numbers |
| `showbase` | print the base prefix, `0x` or `0` |
| `uppercase` / `nouppercase` | case of letters in numeric output |
| `fixed` / `scientific` | floating-point notation |
| `hex` / `dec` / `oct` | base 16, 10, 8; the same as `setbase(16)`, `setbase(10)`, `setbase(8)` |
| `left` / `right` | alignment within the field width |

:::note `oct` is base 8
The source's list gives `oct` as "i.e. setbase(10)", repeating the entry for `dec`.
:::

## The stream hierarchy

![The iostream class hierarchy: ios_base at the root, then basic_ios, with istream and ostream deriving from it, iostream from both, and the file and string stream classes deriving from those.](../../../../assets/cpp-stream-io/stream-hierarchy.png)

The shape to notice is that `iostream` inherits from both `istream` and `ostream`, which is a real [[cpp-inheritance#the-diamond-problem|diamond]] in the standard library, resolved with virtual inheritance from `basic_ios`.

## Stream state

A stream carries an `iostate`, readable with `rdstate()`, made of three bits:

- **`eofbit`**: the end of input has been reached;
- **`failbit`**: a logical error, such as reading an `int` when the input says `hello`. Reaching end of file also sets it;
- **`badbit`**: something went wrong at a lower level, a hardware or operating system failure.

Zero means all is well. The four query functions and the two conversions are defined in terms of the bits:

| Function | True when |
| --- | --- |
| `good()` | none of the three bits is set |
| `fail()` | `failbit` **or** `badbit` is set |
| `bad()` | `badbit` is set |
| `eof()` | `eofbit` is set |
| `operator bool` | `!fail()` |
| `operator!` | `fail()` |

The two consequences that catch people: `if (stream)` tests `!fail()`, **not** `good()`, so a stream that has hit end of file but read successfully still tests true; and `eof()` alone is almost never the right condition, for the reason below.

## File I/O

### Unformatted

Very close to the C interface:

| Function | Effect |
| --- | --- |
| `peek()` | returns the next character without consuming it, or `EOF` |
| `get()` | returns the next character |
| `read(char* s, streamsize n)` | reads `n` characters |
| `getline(istream&, string&)` | reads up to a newline into a string |
| `ignore()` | reads and discards a character |
| `gcount()` | how many characters the last unformatted read extracted |
| `unget()` | pushes the last character back |
| `put()` | writes a character |
| `write()` | writes `n` characters |

```cpp
#include <iostream>
#include <fstream>
#include <string>
using namespace std;

int main() {
    ifstream inData;
    string fileName;
    cout << "Enter the file name: ";
    cin >> fileName;
    inData.open(fileName, ios::in);
    if (!inData) {
        cerr << "Couldn't open file!" << endl;
        return 1;
    }

    char c;
    while (inData.get(c)) {        // the read is the loop condition
        cout << c;
    }
    inData.close();
    return 0;
}
```

:::warning `while (!stream.eof())` reads one time too many
The source writes

```cpp
while (!inData.eof()) {
    cout << static_cast<char>(inData.get());
}
```

`eofbit` is set **by** a read that hits the end, not before it. So on the last iteration the test passes, `get()` fails and returns `EOF`, and that value is printed as a character before the loop notices.

The fix is to make the read itself the condition, `while (inData.get(c))`, which is true only if a character was actually extracted. The identical mistake in C is `while (!feof(f))`, and it is the same reason `while (getline(in, line))` is the idiom for lines.

The source also declares `void main()`, which is not valid C++; `main` returns `int`.
:::

### Formatted

```cpp
#include <fstream>
#include <iostream>
using namespace std;

int main() {
    fstream inOutFile("fstream.txt", ios::out | ios::trunc);   // create, empty
    inOutFile.close();

    inOutFile.open("fstream.txt", ios::in | ios::out);          // reopen for both

    for (int j = 1; j <= 20; ++j)
        inOutFile << j << ' ';
    inOutFile << endl;

    inOutFile.seekg(0);                    // back to the start

    int i;
    while (inOutFile >> i) {
        cout << i << ' ';
    }

    inOutFile.clear();                     // clear eofbit before seeking again
    inOutFile.seekg(25);

    while (inOutFile.get() != ' ');        // skip to the next separator

    while (inOutFile >> i) {
        cout << i << ' ';
    }
}
```

The `clear()` before the second `seekg` is not optional: reading to the end set `eofbit`, and a stream in a failed state ignores every subsequent operation including the seek.

### Binary files

```cpp
#include <iostream>
#include <iomanip>
#include <fstream>
#include <sstream>
#include <string>

using namespace std;

struct S {
    int value;
    char text[32];      // a fixed-size buffer, not a std::string
};

int main() {
    constexpr int size = 10;
    S array[size];

    for (int i = 0; i < size; i++) {
        stringstream strs;
        array[i].value = i;
        strs << setw(2) << setfill('0') << (i + 1) << "._Array-Element";
        string t = strs.str();
        snprintf(array[i].text, sizeof(array[i].text), "%s", t.c_str());
    }

    ofstream ofs("output.dat", ios::out | ios::binary);
    if (!ofs) { cerr << "Couldn't open file!" << endl; return 1; }
    ofs.write(reinterpret_cast<char*>(array), size * sizeof(S));
    ofs.close();

    ifstream ifs("output.dat", ios::in | ios::binary);
    if (!ifs) { cerr << "Couldn't open file!" << endl; return 1; }
    for (S& s : array) {
        ifs.read(reinterpret_cast<char*>(&s), sizeof(S));
        cout << s.text << " = " << s.value << endl;
    }
    ifs.close();
}
```

:::warning The source writes a `std::string` to a binary file, which cannot work
Its `struct S` has a `std::string text;` member and it writes the struct with

```cpp
ofs.write((char*) array, size * sizeof(S));
```

commenting it "tricky". It is not tricky, it is broken. A `std::string` does not contain its characters; for anything longer than the small-string buffer it contains a **pointer** to heap memory, a size and a capacity. Writing `sizeof(S)` bytes writes the pointer value, and reading it back in another run, or another process, or after that memory is freed, gives a pointer into nothing. The program then either prints garbage or crashes in the `string` destructor.

More generally, `write`-ing a struct only works for a **trivially copyable** type: no pointers, no virtual functions, no members that manage resources. `static_assert(std::is_trivially_copyable_v<S>)` makes the compiler check. The version above uses a fixed-size `char` array, which is trivially copyable and therefore safe to write; serializing real objects needs a serialization library or field-by-field code.
:::
