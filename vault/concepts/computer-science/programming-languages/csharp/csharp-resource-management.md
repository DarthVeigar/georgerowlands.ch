---
title: C# Resource Management
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [theory, reference]
status: draft
sources: ["src:8473c89307", "src:13e1fbb4f7"]
---

# C# Resource Management

> The garbage collector handles memory. Everything else is yours.

## Garbage collection

Memory is reclaimed by the CLR's garbage collector, in two phases:

- **detection**, or mark: trace from the roots to find every object still reachable from managed code;
- **reclamation**, or sweep: finalize the unreachable ones, free them, and reclaim the memory.

The .NET collector is **tracing**, following references to decide reachability rather than counting them; **compacting**, moving surviving objects together so the free space is contiguous; **stop the world**, pausing threads while it works; and **mark and sweep**, the two phases above.

Compacting is the property with the most consequences. It means allocation is a pointer bump rather than a free-list search, which makes allocation extremely cheap, and it means **object addresses change**, which is why a pointer handed to unmanaged code must be pinned.

Tracing is also why reference cycles are not a problem here, where they are for the reference counting in [[cpp-pointers-and-memory#weak_ptr|`shared_ptr`]]: an unreachable cycle is simply not reached from the roots.

When a collection happens is not specified. `GC.Collect()` forces one and is almost always the wrong thing to call.

## Finalizers and `IDisposable`

Before an object's memory is reclaimed, the collector calls its **finalizer**, written with C++ destructor syntax:

| | Finalizer | `Dispose()` |
| --- | --- | --- |
| When | non-deterministic, whenever the GC runs | deterministic, when you call it |
| Called by | the garbage collector | the user, usually via `using` |
| For | memory, or as a safety net | file handles, locks, sockets, OS resources |

A finalizer cannot be relied on for a scarce resource, because nothing says when it runs; it may be minutes, and a process that exits may never run it at all. It also runs on the **finalizer thread**, concurrently with the rest of the program, and an object with a finalizer survives one extra collection, so it costs something to have one.

`IDisposable` provides the deterministic half, and the two are combined in the **dispose pattern**:

```csharp
public class OSHandle : IDisposable
{
    private IntPtr handle;
    private bool disposed;

    public OSHandle(IntPtr h) { handle = h; disposed = false; }

    public void Dispose()
    {
        Dispose(true);
        GC.SuppressFinalize(this);   // no need for the safety net now
    }

    ~OSHandle()
    {
        Dispose(false);              // the safety net
    }

    protected virtual void Dispose(bool disposing)
    {
        if (disposed) return;

        if (disposing)
        {
            // safe to touch other managed objects here; dispose them
        }

        // release unmanaged resources here, on both paths
        disposed = true;
    }
}
```

The `disposing` flag is the whole trick. When `Dispose()` called it, other managed objects are still alive and can be disposed in turn. When the **finalizer** called it, they may already have been collected, so touching them is unsafe, and only the unmanaged handle may be released.

`GC.SuppressFinalize` then tells the collector the finalizer is unnecessary, which saves the object its extra collection.

:::note The source's version has two errors
Its `Dispose(bool)` ends with `base.Dispose(disposing);`, but the class is `sealed` and derives from `object`, which has no such method. That call belongs only in a derived class's override, and a `sealed` class should not have a virtual `Dispose(bool)` at all.

It also assigns `handle = h` without declaring the field. Both are fixed above, and the class is unsealed so the `virtual` makes sense.
:::

## `using`

`using` is what makes `Dispose` get called, and it is exactly Java's try-with-resources: the object is disposed at the end of the block, including on an exception.

```csharp
using (var stream = new FileStream("test.txt", FileMode.Create))
{
    Console.WriteLine(stream.CanRead);   // true
    Console.WriteLine(stream.CanWrite);  // true
    Console.WriteLine(stream.CanSeek);   // true
    stream.WriteByte(201);
    stream.WriteByte(210);
    stream.Position = 0;
    Console.WriteLine(stream.ReadByte()); // 201
}
```

C# 8 adds a declaration form with no block, disposing at the end of the enclosing scope:

```csharp
using var stream = new FileStream("test.txt", FileMode.Create);
```

## File I/O

Text through a reader and a writer:

```csharp
using (var writer = new StreamWriter("text.txt"))
{
    writer.WriteLine("First line.");
    writer.WriteLine("Last line.");
}

using (var reader = new StreamReader("text.txt"))
{
    string line;
    while ((line = reader.ReadLine()) != null)
        Console.WriteLine(line);
}
```

`ReadLine` returning `null` at end of file is the loop condition, which is the same shape as [[c-file-io|`fgets` in C]] and avoids the equivalent of the `while (!eof())` bug.

For whole files, the `File` helpers are shorter:

```csharp
var lines = File.ReadLines(filename, Encoding.UTF8);
foreach (var line in lines)
{
    var tokens = line.Split('\t');
    personList.Add(new Person(tokens[0], tokens[1]));
}
```

`File.ReadLines` is lazy, yielding lines as they are read, where `File.ReadAllLines` reads the whole file into an array first. On a large file that is the difference between constant and linear memory.
