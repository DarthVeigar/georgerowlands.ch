---
title: C# Collections and Generics
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [theory, reference]
status: draft
sources: ["src:45c5f979d0"]
---

# C# Collections and Generics

> Arrays with two kinds of second dimension, and indices that count from the end.

The collection interfaces and classes live in `System.Collections` and `System.Collections.Generic`.

![The C# collection hierarchy: IEnumerable at the root, with ICollection, IList and IDictionary beneath it, and the concrete List, Dictionary, HashSet, Queue and Stack implementing them.](../../../../assets/csharp-collections-and-generics/collection-hierarchy.png)

## Arrays

```csharp
char[] vowels = new char[5];                        // five default values
char[] vowels = new char[] { 'a','e','i','o','u' };
char[] vowels = { 'a','e','i','o','u' };            // simplified
```

Whether the element type is a value type or a reference type matters for both layout and initialization: a `char[5]` contains five `char`s set to their default, a `string[5]` contains five **null references** and no strings at all. The second needs a second pass to fill, and dereferencing before that is a `NullReferenceException`.

### Rectangular against jagged

C# has two multi-dimensional array forms, and they are genuinely different types.

**Rectangular** arrays use one set of brackets with commas. They are a single contiguous block, so every row has the same length:

```csharp
int[,] a = new int[4, 6];
int[,] b = new int[,]
{
    { 0, 1, 2 },
    { 3, 4, 5 },
    { 6, 7, 8 }
};
int[,,] c = new int[2, 4, 2];
```

**Jagged** arrays use successive brackets and are arrays of array **references**, so each inner array is separate, may have its own length, and starts out **null**:

```csharp
int[][] a = new int[2][];
a[0] = new int[] { 1, 2, 3, 4 };
a[1] = new int[] { 4, 5, 6 };
```

Rectangular is denser and has one bounds check per access; jagged allows ragged rows and is, counter-intuitively, often faster on the CLR because indexing it is two ordinary array accesses rather than a multiplication.

```csharp
int[][] jaggedMatrix =
{
    new int[] { 0, 1, 2 },
    new int[] { 3, 4, 5 },
    new int[] { 6, 7, 8, 9 }
};
```

## Indices and ranges

`^` counts from the **end**, so `^1` is the last element:

```csharp
char[] vowels = { 'a','e','i','o','u' };
char last = vowels[^1];        // 'u'
char secondToLast = vowels[^2];  // 'o'

Index first = 0;
Index end = ^1;
char firstElement = vowels[first];  // 'a'
char lastElement = vowels[end];     // 'u'
```

`..` slices, with the **end exclusive**:

```csharp
char[] firstTwo = vowels[..2];    // 'a', 'e'
char[] lastThree = vowels[2..];   // 'i', 'o', 'u'
char[] middleOne = vowels[2..3];  // 'i'
char[] lastTwo = vowels[^2..];    // 'o', 'u'

Range firstTwoRange = 0..2;
char[] again = vowels[firstTwoRange];
```

`Index` and `Range` being first-class types is what lets them be stored and passed, and what lets a user-defined type accept them in its own indexer.

## Indexers

An **indexer** gives a type the `[]` syntax:

```csharp
class Sentence
{
    string[] words = "The quick brown fox".Split();

    public string this[int wordNum]
    {
        get { return words[wordNum]; }
        set { words[wordNum] = value; }
    }

    public override string ToString() => string.Join(" ", words);
}

Sentence s = new Sentence();
Console.WriteLine(s[3]);   // fox
s[3] = "kangaroo";
Console.WriteLine(s[3]);   // kangaroo
Console.WriteLine(s);      // The quick brown kangaroo
```

An indexer can also take `Index` and `Range`, which is what makes `^` and `..` work on a custom type:

```csharp
public string this[Index index] => words[index];
public string[] this[Range range] => words[range];

Console.WriteLine(s[^1]);            // fox
string[] firstTwoWords = s[..2];     // The, quick
```

:::note The source's `Console.WriteLine(s)` prints the type name
Its `Sentence` has no `ToString()` override, so printing the object produces `Sentence`, not the sentence. The override is added above.
:::

## Generics

Generics are type parameters, as in Java, with one large difference: C# generics are **reified**. The type argument survives to runtime, so `List<int>` really stores integers with no boxing, and `typeof(T)` works inside a generic method. Java erases them.

```csharp
class Buffer<TElement, TPriority>
{
    private TElement[] data;
    private TPriority[] prio;
    public void Put(TElement x, TPriority prio) { /* ... */ }
    public void Get(out TElement x, out TPriority prio) { /* ... */ }
}

var a = new Buffer<int, int>();
a.Put(100, 0);
a.Get(out int elem, out int prio);
```

### Constraints

`where` restricts what a type argument may be, which is what makes the parameter usable for anything beyond assignment:

```csharp
static void Sort<T>(T[] a) where T : IComparable
{
    for (int i = 0; i < a.Length - 1; i++)
        for (int j = i + 1; j < a.Length; j++)
            if (a[j].CompareTo(a[i]) < 0)
            {
                T x = a[i];
                a[i] = a[j];
                a[j] = x;
            }
}

int[] a = { 3, 7, 2, 5 };
Sort(a);
```

Without the constraint, `CompareTo` would not compile: the compiler knows nothing about `T` beyond it being an `object`. Other constraints are `where T : class`, `where T : struct`, `where T : new()` for a public parameterless constructor, and naming a base class.

:::note Two slips in the source's `Sort`
Its loop condition reads `i < a.Length 1`, missing the minus sign, and the method has two extra closing braces. The algorithm is a selection sort and is otherwise correct.
:::
