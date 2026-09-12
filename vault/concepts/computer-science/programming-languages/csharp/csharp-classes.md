---
title: C# Classes and Methods
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [theory, reference]
status: draft
sources: ["src:593394dfba", "src:46c96ab8bd"]
---

# C# Classes and Methods

> Properties instead of getters, five ways to pass a parameter, and nothing virtual unless you say so.

```csharp
class Hello
{
    private string name;                              // private field, camelCase
    private void Greet() { /* ... */ }
    public static void Main(string[] args) { /* ... */ }
    static Hello() { /* static constructor */ }
}
```

**Static fields** are initialized before the static constructor runs and belong to the type, not to any instance.

A **static constructor** runs once per type, before the first instance is created or any static member is touched. It cannot be called and cannot take parameters, because the runtime decides when it happens.

## Properties

A **property** looks like a field from outside and contains logic like a method inside. With only a `get`, it is read-only.

```csharp
public class Stock
{
    decimal currentPrice;              // the private backing field

    public decimal CurrentPrice        // the public property
    {
        get { return currentPrice; }
        set { currentPrice = value; }
    }
}

Stock msft = new Stock();
msft.CurrentPrice = 30;
msft.CurrentPrice -= 3;                // get, then set
Console.WriteLine(msft.CurrentPrice);  // 27
```

`value` is the implicit parameter of the setter. Compound assignment works because it expands to a `get` followed by a `set`.

**Automatic properties** let the compiler generate the backing field:

```csharp
class Data
{
    public string CreateDate { get; set; } = DateTime.Now.ToString();   // with an initial value
}
```

The reason to use a property even when it does nothing is **binary compatibility**: changing a public field into a property later changes the assembly's interface, where adding logic inside an existing property does not.

## Abstract classes

An abstract class cannot be instantiated. Abstract methods have no body and are implicitly virtual, so a concrete subclass must override them.

```csharp
abstract class Stream
{
    public abstract void Write(char ch);

    public void WriteString(string s)
    {
        foreach (char ch in s)
            Write(ch);
    }
}

class File : Stream
{
    public override void Write(char ch) { /* ... */ }
}
```

`WriteString` is the point of the pattern: a concrete method in the base class written in terms of the abstract one, which is [[behavioural-patterns#template-method|template method]].

:::note The source's loop calls `Write(s)`
It writes `foreach (char ch in s) Write(s);`, passing the whole string to a method taking a `char`. It should be `Write(ch)`, the loop variable.
:::

## Parameters

Arguments are passed **by value** by default: the method receives a copy.

```csharp
static void Foo(int p)
{
    p = p + 1;
    Console.WriteLine(p);   // 9
}

static void Main()
{
    int x = 8;
    Foo(x);
    Console.WriteLine(x);   // still 8
}
```

For a reference type, what is copied is the **reference**, so the method can mutate the object but cannot make the caller's variable point elsewhere:

```csharp
static void Foo(StringBuilder fooSB)
{
    fooSB.Append("test");   // affects the caller's object
    fooSB = null;           // affects only this copy of the reference
}

static void Main()
{
    StringBuilder sb = new StringBuilder();
    Foo(sb);
    Console.WriteLine(sb.ToString());   // test
}
```

That distinction, "pass by value of a reference", is the one Java has too and the one most often described wrongly.

### `ref`

Passes by reference. The modifier is required at **both** the declaration and the call, which is deliberate: the call site shows that the variable may change.

```csharp
static void Foo(ref int p) { p = p + 1; }

int x = 8;
Foo(ref x);
Console.WriteLine(x);   // 9
```

### `out`

Like `ref`, with the assignment obligations reversed:

1. it **need not** be assigned before the call;
2. it **must** be assigned before the method returns.

The usual use is returning several values.

```csharp
static void Split(string name, out string firstNames, out string lastName)
{
    int i = name.LastIndexOf(' ');
    firstNames = name.Substring(0, i);
    lastName = name.Substring(i + 1);
}

Split("Stevie Ray Vaughan", out string a, out string b);
Console.WriteLine(a);   // Stevie Ray
Console.WriteLine(b);   // Vaughan

Split("Stevie Ray Vaughan", out string first, out _);   // _ discards the second
```

### `in`

Like `ref`, except the method **cannot** modify the value. The point is performance: a large `struct` can be passed without copying while still being protected from change.

### `params`

On the last parameter, accepts any number of arguments of that type:

```csharp
static int Sum(params int[] ints)
{
    int sum = 0;
    for (int i = 0; i < ints.Length; i++)
        sum += ints[i];
    return sum;
}

int total = Sum(1, 2, 3, 4);   // 10
```

### Optional and named

```csharp
void Foo(int x = 23) { Console.WriteLine(x); }

void Bar(int x, int y) { Console.WriteLine(x + ", " + y); }
Bar(x: 1, y: 2);   // 1, 2
```

Named arguments pair well with optional ones, letting a caller skip to the parameter it cares about. The catch is the same as with `const`: default values are baked into the **caller's** assembly, so changing one requires recompiling everything that calls it.

### `ref` locals and `ref` returns

A local that aliases an array element or a field rather than copying it:

```csharp
int[] numbers = { 0, 1, 2, 3, 4 };
ref int numRef = ref numbers[2];
numRef *= 10;
Console.WriteLine(numRef);      // 20
Console.WriteLine(numbers[2]);  // 20
```

A method can return one, which is a **ref return**:

```csharp
static string x = "Old Value";
static ref string GetX() => ref x;

static void Main()
{
    ref string xRef = ref GetX();
    xRef = "New Value";
    Console.WriteLine(x);   // New Value
}
```

Omitting `ref` on the calling side silently reverts to an ordinary value, which is easy to do and produces code that compiles and does nothing.

## Expression-bodied members

A member that is a single expression can drop the braces and the `return`:

```csharp
int Foo(int x) { return x * 2; }
int Foo(int x) => x * 2;                          // the same
void Foo(int x) => Console.WriteLine(x);          // works for void too
```

## Interfaces

An interface declares signatures and, since C# 8, may carry default implementations. It may contain methods, properties, indexers and events, and **not** fields, constants, constructors, destructors, operators or nested types. Members are implicitly public and abstract. Interfaces may extend other interfaces, and a class or struct may implement any number of them.

```csharp
public interface IList : ICollection, IEnumerable
{
    int Add(object value);                                        // method
    bool Contains(object value);
    bool IsReadOnly { get; }                                      // property
    object this[int index] { get; set; }                          // indexer
    void Log(string t) { Console.WriteLine(Prefix + t); }         // default implementation
    static string Prefix = "";                                    // static field
}
```

The last two are recent additions and they change what an interface is for: a default implementation lets a new member be added to a published interface without breaking every existing implementer, which was previously impossible.

## Inheritance

As in Java: constructors are not inherited, a class has exactly **one** base class, and a class with no explicit base derives from `object`.

```csharp
class B : A
{
    int b;
    public B() { /* ... */ }
    public void G() { /* ... */ }
}
```

### Overriding

Only **`virtual`** methods can be overridden, and the override must say `override`. Properties and indexers can be virtual too; static methods cannot.

```csharp
class A
{
    public void F() { }              // cannot be overridden
    public virtual void G() { }      // can be
}

class B : A
{
    public override void G() { }     // overrides A.G
}
```

This is the C++ default rather than the Java one: nothing is polymorphic unless declared so. The reason given is performance and versioning, since a base class that did not intend a method to be overridden cannot have that assumption broken by a derived class it has never seen.

### Hiding

Declaring a member with the same name as a non-virtual inherited one **hides** it. The compiler warns unless `new` says it was intended:

```csharp
public class MyParent
{
    public void Show() => Console.WriteLine("This is my parent class.");
}

public class MyChild : MyParent
{
    public new void Show() => Console.WriteLine("This is my child class.");
}

MyChild obj = new MyChild();
obj.Show();                // This is my child class.
((MyParent)obj).Show();    // This is my parent class.
MyParent par = obj;
par.Show();                // This is my parent class.
```

The difference from overriding is visible in those last two lines: hiding is resolved by the **static** type of the expression, overriding by the **dynamic** type of the object. Which is why `new` is a warning worth heeding rather than silencing: it usually means `virtual` and `override` were meant.
