---
title: C# Delegates and Events
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [theory, reference]
status: draft
sources: ["src:4066c6e6e2"]
---

# C# Delegates and Events

> A delegate is an object that knows how to call a method. An event is a delegate that only the owner may raise.

## Delegates

A **delegate type** names a method signature: a return type and parameter types. An instance of it holds a method to call.

```csharp
delegate int Transformer(int x);

class Test
{
    static void Main()
    {
        Transformer t = Square;     // create the delegate instance
        int result = t(3);          // invoke it; t.Invoke(3) is the same
        Console.WriteLine(result);  // 9
    }

    static int Square(int x) => x * x;
}
```

This is C#'s type-safe function pointer, and it is what makes higher-order functions possible:

```csharp
public delegate int Transformer(int x);

class Util
{
    public static void Transform(int[] values, Transformer t)
    {
        for (int i = 0; i < values.Length; i++)
            values[i] = t(values[i]);
    }
}

int[] values = { 1, 2, 3 };
Util.Transform(values, Square);   // 1 4 9
```

`Util.Transform` does not know what `t` does, which is [[behavioural-patterns#strategy|strategy]] expressed as a language feature.

## Multicast delegates

**Every** delegate instance can hold a list of methods rather than one. `+` and `+=` add, `-` and `-=` remove, and invoking calls them in the order they were added:

```csharp
SomeDelegate d = SomeMethod1;
d += SomeMethod2;
d();            // both run

d -= SomeMethod1;
d();            // only SomeMethod2
```

Two consequences. A multicast delegate with a **return value** discards all but the last one, which is why event handlers return `void`. And a delegate with no targets is `null`, so invoking it without checking throws, which is what the `?.Invoke` below is for.

## Generic delegates

```csharp
public delegate T Transformer<T>(T arg);
```

Parameterizing the delegate means a handful of general types cover almost every signature, and the library provides them so that custom delegate declarations are rarely needed.

### `Action`

Any parameters, **no** return value:

```csharp
delegate void Action();
delegate void Action<in T1>(T1 arg);
delegate void Action<in T1, in T2>(T1 arg1, T2 arg2);
```

```csharp
Action<string> act = ShowMessage;
act("C# language");

static void ShowMessage(string message) => Console.WriteLine(message);
```

### `Func`

Any parameters **and** a return value, which is always the **last** type argument:

```csharp
delegate TResult Func<out TResult>();
delegate TResult Func<in T1, out TResult>(T1 arg);
delegate TResult Func<in T1, in T2, out TResult>(T1 arg1, T2 arg2);
```

```csharp
Func<string, string> convertMethod = UppercaseString;
Console.WriteLine(convertMethod("Dakota"));   // DAKOTA

private string UppercaseString(string inputString) => inputString.ToUpper();
```

The `in` and `out` are **variance** annotations: `in` marks a contravariant parameter, so a `Action<object>` can be used where an `Action<string>` is wanted, and `out` marks a covariant result, so a `Func<string>` works where a `Func<object>` is wanted. It is the same reasoning as Java's wildcards, decided once on the delegate rather than at each use.

### `Predicate`

One parameter, returning `bool`:

```csharp
bool GreaterThan10(int x) => x > 10;

var listOfNumbers = new int[] { 1, 2, 25, 3, 11 }.ToList();
var firstMatch = listOfNumbers.Find(GreaterThan10);      // 25
var allMatches = listOfNumbers.FindAll(GreaterThan10);   // 25, 11
```

`Predicate<T>` predates `Func<T, bool>` and means the same thing; new code generally uses `Func`, which is what [[csharp-lambdas-and-linq|LINQ]] takes.

:::note An expression-bodied member does not take `return`
The source writes `bool GreaterThan10(int x) => return x > 10;`. The `=>` form takes an **expression**, and the return is implied.
:::

## Events

Using a plain delegate field for notification creates two roles: a **broadcaster** owning the field and deciding when to invoke it, and **subscribers** adding and removing handlers with `+=` and `-=`. This is [[behavioural-patterns#observer|observer]].

The problem with a public delegate field is that a subscriber could also **invoke** it, or assign over the whole list with `=` and silently unsubscribe everyone else. The `event` keyword fixes exactly that: outside the declaring type, only `+=` and `-=` are permitted.

```csharp
using System;

public class PriceChangedEventArgs : EventArgs
{
    public readonly decimal LastPrice;
    public readonly decimal NewPrice;

    public PriceChangedEventArgs(decimal lastPrice, decimal newPrice)
    {
        LastPrice = lastPrice;
        NewPrice = newPrice;
    }
}

public delegate void PriceChangedEvent(object source, PriceChangedEventArgs args);

public class Stock
{
    string symbol;
    decimal price;

    public Stock(string symbol) => this.symbol = symbol;

    public event PriceChangedEvent PriceChanged;

    protected virtual void OnPriceChanged(PriceChangedEventArgs e)
    {
        PriceChanged?.Invoke(this, e);
    }

    public decimal Price
    {
        get => price;
        set
        {
            if (price == value) return;     // no event if nothing changed
            decimal oldPrice = price;
            price = value;
            OnPriceChanged(new PriceChangedEventArgs(oldPrice, price));
        }
    }
}

class Test
{
    static void Main()
    {
        Stock stock = new Stock("THPW");
        stock.Price = 27.10M;                       // no subscribers yet

        stock.PriceChanged += stock_PriceChanged;
        stock.Price = 31.59M;                       // raises the event
    }

    static void stock_PriceChanged(object sender, PriceChangedEventArgs e)
    {
        if ((e.NewPrice - e.LastPrice) / e.LastPrice > 0.1M)
            Console.WriteLine("Alert, 10% stock price increase!");
    }
}
```

Four conventions in that listing, all of them standard and all worth copying:

- the handler signature is `(object sender, TEventArgs e)`, with the sender first so one handler can serve several sources;
- the argument type derives from `EventArgs`;
- raising goes through a `protected virtual On...` method, so a derived class can intercept it;
- `?.Invoke` handles the null delegate, which is what a field with no subscribers is. Capturing the field into a local first is the thread-safe version, and `?.` does that for you.

The `if (price == value) return;` guard is the other habit worth taking: raising an event when nothing changed is how [[behavioural-patterns#observer|update cascades]] start.
