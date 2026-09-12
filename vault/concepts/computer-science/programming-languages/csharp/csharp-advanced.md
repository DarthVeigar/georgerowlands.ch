---
title: C# Advanced Features
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [theory, reference]
status: draft
sources: ["src:be8059d137"]
---

# C# Advanced Features

## Operator overloading

Operators are overloaded as **static** methods on the type, which is the difference from [[cpp-overloading|C++]], where they may be members with a `this`.

```csharp
public struct Rational
{
    public Rational(int n, int d) { /* ... */ }
    public int Numerator { get { /* ... */ } }
    public int Denominator { get { /* ... */ } }
    public override string ToString() { /* ... */ }

    // *= comes for free once * is defined
    public static Rational operator *(Rational lhs, Rational rhs)
    {
        return new Rational(lhs.Numerator * rhs.Numerator,
                            lhs.Denominator * rhs.Denominator);
    }

    // lossless: allows Rational r = 2;
    public static implicit operator Rational(int i)
    {
        return new Rational(i, 1);
    }

    // lossy: requires double d = (double) r;
    public static explicit operator double(Rational r)
    {
        return r.Numerator / (double) r.Denominator;
    }
}
```

Two rules worth stating. The **compound assignments** are derived from their binary operators and cannot be overloaded separately. And the choice between `implicit` and `explicit` conversion operators is by **lossiness**: implicit for a conversion that cannot lose information or throw, explicit for anything else, so that a lossy conversion has to be written down.

### Equality

Overloading `==` and `!=` obliges you to override `Equals(object)` and `GetHashCode` as well, or the type will compare one way with an operator and another way in a dictionary.

```csharp
public struct Complex : IEquatable<Complex>
{
    public Complex(double re, double im)
    {
        this.Re = re;
        this.Im = im;
    }

    public double Re { get; }
    public double Im { get; }

    public override string ToString() => string.Format("({0,5:0.0},{1,5:0.0}i)", Re, Im);

    public static Complex operator +(Complex lh, Complex rh) => new Complex(lh.Re + rh.Re, lh.Im + rh.Im);
    public static Complex operator -(Complex lh, Complex rh) => new Complex(lh.Re - rh.Re, lh.Im - rh.Im);
    public static Complex operator ++(Complex c) => new Complex(c.Re + 1, c.Im + 1);

    public static bool operator ==(Complex lh, Complex rh) => lh.Equals(rh);
    public static bool operator !=(Complex lh, Complex rh) => !lh.Equals(rh);

    public bool Equals(Complex other) => Re.Equals(other.Re) && Im.Equals(other.Im);
    public override bool Equals(object obj) => obj is Complex other && Equals(other);
    public override int GetHashCode() => HashCode.Combine(Re, Im);
}
```

`IEquatable<T>` gives a **strongly typed** `Equals` that avoids boxing when the type is a struct in a generic collection, which is why every value type that defines equality implements it. Defining `==` in terms of `Equals` rather than the other way round keeps the four in agreement by construction.

## Extension methods

Adding a method to a type you do not own is impossible, and subclassing is often not available, `string` being `sealed`. The old workaround is a static helper:

```csharp
public static class StringExtensions
{
    public static string Without(string text, char ch)
    {
        return string.Join("", text.Split(ch));
    }
}

var text = "Hxellxo";
Console.WriteLine(StringExtensions.Without(text, 'x'));   // Hello
```

An **extension method** is the same static method with `this` on the first parameter, which lets it be called as though it were an instance method:

```csharp
public static class StringExtensions
{
    public static string Without(this string text, char ch)   // `this` names the extended type
    {
        return string.Join("", text.Split(ch));
    }
}

var s = "Hexllxox";
var result = s.Without('x');          // Hello
result = "Hexllxox".Without('x');
```

It is dispatch sugar and nothing more: the compiler rewrites the call back into the static form, so there is no virtual dispatch, no access to private members, and an instance method of the same name always wins. That last rule is what makes extension methods safe to add: they cannot change the meaning of existing code.

This is the mechanism the whole of [[csharp-lambdas-and-linq|LINQ]] is built on. `Where`, `Select` and the rest are extension methods on `IEnumerable<T>`, which is why they appear on every collection without any of those types knowing about LINQ.

## `yield`

`yield return` turns a method into a lazy sequence, as `yield` does in Python:

```csharp
public static IEnumerable<int> GenerateNumbers(int num)
{
    for (var i = 0; i < num; i++)
        yield return i;
}

foreach (var a in GenerateNumbers(10))
    Console.WriteLine(a);
```

against the eager version, which builds the whole list first:

```csharp
public static IEnumerable<int> GenerateNumbers(int num)
{
    List<int> list = new List<int>();
    for (var i = 0; i < num; i++)
        list.Add(i);
    return list;
}
```

The compiler turns the first into a **state machine** implementing `IEnumerator<T>`: each `MoveNext` runs to the next `yield return` and then suspends, keeping the locals alive. Nothing runs until the first `MoveNext`, which is where [[csharp-lambdas-and-linq|LINQ's deferred execution]] comes from, and nothing is ever materialized, so an infinite sequence is expressible and `Take(10)` on it terminates.

`yield break` ends the sequence early.
