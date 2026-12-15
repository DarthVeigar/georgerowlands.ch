---
title: The C# Language
type: concept
created: 2026-09-12
updated: 2026-12-07
tags: [theory, reference]
status: draft
sources: ["src:b095f52970", "src:593394dfba"]
---

# The C# Language

> Java's shape with C++'s value types, running on a runtime that was designed for several languages at once.

## .NET

The **CLR**, the Common Language Runtime, provides exception handling, garbage collection and the compilation pipeline. Source is compiled to **CIL**, the Common Intermediate Language, plus metadata; the CIL is then compiled **just in time** to native machine code before execution, which is what makes one binary run on several platforms.

Two goals shaped it: **language interoperability**, so C# and F# and C++/CLI can call each other, and **platform independence**. The framework also ships a large standard library.

Code the CLR manages is **managed code**.

:::note `unsafe` code is still managed
The source says the parts "written using the `unsafe` keyword are called unmanaged code. These are beyond the control of the CLR."

`unsafe` relaxes one restriction: it permits raw pointers and pointer arithmetic inside the marked region. The code is still compiled to CIL, still garbage collected, still running under the CLR. **Unmanaged code** means native code that the CLR does not run at all, reached through [[csharp-reflection-and-interop#pinvoke|P/Invoke]] or COM.
:::

### Assemblies

An **assembly** is the unit of deployment, versioning and reuse: an `.exe` or `.dll` containing a **manifest** (name, version, list of modules and types), **metadata** used for dynamic loading and [[csharp-reflection-and-interop|reflection]], and the CIL of each class.

### Namespaces

Namespaces group related types, as packages do in Java, and `using` imports one. Unlike Java, a file may declare several namespaces, and the namespace structure is **not** tied to the directory layout, though matching them is conventional.

## Comments

```csharp
// a normal comment
/// a documentation comment, picked up by the XML doc generator
/* a multiline comment
   spanning several lines */
```

## Naming

Almost everything is **PascalCase**. The exceptions are `private` and `internal` fields, which are camelCase prefixed with `_`, and method parameters, which are camelCase.

## Access modifiers

| Modifier | Visible to |
| --- | --- |
| `public` | any code, in this assembly or one that references it |
| `private` | the containing class or struct only |
| `protected` | the containing class and anything deriving from it |
| `internal` | this assembly only |
| `protected internal` | anything in this assembly, or a derived class in another |

There is also `private protected`: a derived class, but only within this assembly.

:::note `readonly` and `const` are not access modifiers
The source lists them here. They control **mutability**, not visibility, and combine freely with the modifiers above.

`readonly` prevents a field from being changed after construction; it may be assigned in its declaration or in a constructor, and its value is decided at **runtime**. `const` is evaluated at **compile time** and its value is substituted at every use, so it is limited to the built-in numeric types, `bool`, `char`, `string` and enums. The practical difference is versioning: a `const` in one assembly is baked into the assemblies that reference it, so changing it requires recompiling them all.
:::

## Aliasing

A namespace or a constructed generic type can be given a shorter name:

```csharp
using Dict = System.Collections.Generic.Dictionary<int, int>;
```

(The namespace is `System.Collections.Generic`, singular, which the source spells with an `s`.)

## The type system

Every type is a **value type** or a **reference type**, and `object` is the root of both, so there is one unified hierarchy as in Java.

![The C# type hierarchy: data types split into value types, comprising simple, enum, struct and nullable types, and reference types, comprising class, interface, array and delegate types.](../../../../assets/csharp-language/type-system.png)

A variable of a **value type** contains the instance. A variable of a **reference type** contains a reference to one, so several variables can refer to the same object and `null` means none. Reference types are the class, array, delegate and interface types, `string` included.

Assignment, argument passing and returning all **copy the variable's value**, which for a value type copies the instance and for a reference type copies the reference.

The **stack** holds locals and parameters and unwinds as methods return. The **heap** holds reference-type instances and is managed by the [[csharp-resource-management|garbage collector]], which eventually reclaims anything unreachable.

Most built-in types, all the numeric ones plus `char` and `bool`, are value types, as are custom `struct` and `enum` types. Custom types are built with `struct`, `class`, `interface`, `enum` and `record`.

### Boxing and unboxing

**Boxing** wraps a value type in a heap object so it can be used where a reference is expected:

```csharp
int intOne = 3;
object obj = intOne;     // boxed: copied to the heap
```

**Unboxing** takes it back out, with a checked cast:

```csharp
int intOne = (int) obj;
```

Each boxing allocates, which is why [[csharp-collections-and-generics|generic collections]] matter: `List<int>` stores the integers directly where the pre-generics `ArrayList` boxed every one.

## Strings

### Interpolation

```csharp
Console.WriteLine($"{s.Name} is {s.Width:F2}m wide and is {(s.IsRed ? "red" : "not red")}");
```

The `$` prefix allows expressions inside `{}`, with an optional format specifier after a colon.

### Verbatim literals

`@` disables escape sequences and allows a literal to span lines:

```csharp
Console.WriteLine("\\\\server\\fileshare\\helloworld.cs");
Console.WriteLine(@"\\server\fileshare\helloworld.cs");   // the same string

string escaped = "First Line\r\nSecond Line";
string verbatim = @"First Line
Second Line";
Console.WriteLine(escaped == verbatim);   // true if the file uses CRLF line endings

Console.WriteLine(@$"c:\{pathname}");     // combined with interpolation
```

The comparison is worth noticing: whether the two strings are equal depends on the **line endings in the source file**, which is a real portability trap for verbatim multi-line literals.

## Control flow

`if`/`else if`/`else`, `while`, `do while` and `for` behave exactly as in Java.

**`foreach`** iterates anything implementing `System.Collections.IEnumerable` or `System.Collections.Generic.IEnumerable<T>`:

```csharp
foreach (char c in "beer")
    Console.WriteLine(c);
```

**`switch`** differs from Java in one important way: there is **no fall-through** unless a case is empty. A non-empty case must end with `break`, `return` or `goto case`, and deliberate fall-through is written explicitly with `goto case` or `goto default`.

### Jump statements

`break` ends the enclosing loop or switch. `continue` skips to the next iteration.

`goto` transfers to a label in the same block:

```csharp
int i = 1;
startLoop:
if (i <= 5)
{
    Console.Write(i + " ");
    i++;
    goto startLoop;
}
```

which is a `while` loop written the hard way. Its one idiomatic use in C# is `goto case` inside a switch.
