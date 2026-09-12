---
title: Java Records
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [theory, reference]
status: draft
sources: ["src:54dc86313d"]
---

# Java Records

> A whole immutable data class, declared on one line.

[Record classes](https://docs.oracle.com/en/java/javase/18/language/records.html) arrived in JDK 14 as a new kind of type declaration, for passing immutable data around. The class they replace is this:

```java
public final class Rectangle {
    private final double length;
    private final double width;

    public Rectangle(double length, double width) {
        this.length = length;
        this.width = width;
    }

    double length() { return this.length; }
    double width()  { return this.width; }

    // equals() and hashCode(): two objects are equal if they are of the
    // same type and their field values are equal
    public boolean equals(Object other) { /* ... */ }
    public int hashCode() { /* ... */ }

    // toString() returning every field with its name
    public String toString() { /* ... */ }
}
```

and the record equivalent is:

```java
record Rectangle(double length, double width) {}
```

A record is a **name** and a list of **components**. Declaring it generates:

- a `private final` field per component;
- a public accessor per component, named after it — `length()`, **not** `getLength()`;
- a public **canonical constructor** initializing every component;
- `equals` and `hashCode`, where two records are equal if they have the same type and equal components;
- `toString`, including every component with its name: `Rectangle[length=12.0, width=10.0]`.

The generated `toString` uses the **class** name, capitalized as declared, and renders a `double` with its decimal point — the source gives `"rectangle[length=12, width=10]"`, which is neither.

## Restrictions

- a record **cannot extend a class**, because it already extends `java.lang.Record`, exactly as an enum extends `java.lang.Enum`;
- it cannot declare **instance fields** beyond the components;
- it cannot extend another record, and cannot be abstract, because every record is implicitly `final`;
- its components are implicitly final and cannot be made mutable.

Together these are the point rather than a limitation: a record is a **transparent carrier for its components**, and that transparency is what lets the compiler generate `equals`, `hashCode` and `toString` correctly, and what lets the deconstruction patterns of `switch` take a record apart.

What remains available:

- a record may be declared **inside a class**, where it is implicitly `static`;
- records may be **generic**;
- records may **implement interfaces**;
- the body may hold static methods, static fields, static initializers, constructors, instance methods and nested types;
- records and their individual components may be **annotated**.

Immutability is shallow, in the same way [[javascript-language#let-and-const|`const` is in JavaScript]]: a record holding a `List` holds the same list object forever, and the list's contents may still change. A defensive copy in the constructor is the fix where it matters.

## Canonical and compact constructors

The canonical constructor can be written out, which is how validation is added:

```java
record Rectangle(double length, double width) {
    public Rectangle(double length, double width) {
        if (length <= 0 || width <= 0) {
            throw new IllegalArgumentException(
                String.format("Invalid dimensions: %f, %f", length, width));
        }
        this.length = length;
        this.width = width;
    }
}
```

Restating the component list is tedious and easy to get wrong, so the **compact constructor** derives its signature from the components and assigns them for you at the end:

```java
record Rectangle(double length, double width) {
    public Rectangle {
        if (length <= 0 || width <= 0) {
            throw new IllegalArgumentException(
                String.format("Invalid dimensions: %f, %f", length, width));
        }
    }
}
```

There is no parameter list and no assignment, and the parameters may be **reassigned** in the body — `length = Math.abs(length);` normalizes the value that is then stored. Writing `this.length = ...` in a compact constructor is a compile error, since the assignment is the compiler's job.

Additional constructors are allowed and must delegate to the canonical one with `this(...)`, so validation can never be bypassed.
