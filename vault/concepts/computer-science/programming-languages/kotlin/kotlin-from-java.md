---
title: Kotlin from Java
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [theory, reference]
status: draft
sources: ["src:f01b60ffa1"]
---

# Kotlin from Java

> The same bytecode, with the ceremony removed.

## Kotlin and the JVM

Kotlin was created by JetBrains, first announced in 2011, as a more modern, concise and safer alternative to Java. Google made it the preferred language for Android development in 2019.

It was designed to be **fully interoperable** with Java: Kotlin can use Java classes, methods and libraries, and Java can use Kotlin's. That works because the Kotlin compiler emits `.class` files of ordinary JVM bytecode, exactly as `javac` does. There is no bridge and no runtime translation — a Kotlin class is a JVM class.

## Entry point

Java's `main` must take the program arguments, in one of two spellings:

```java
public static void main(String args[]) {
    System.out.println("Hello World!");
}
```

```java
public static void main(String... args) {
    System.out.println("Hello World!");
}
```

Kotlin's may declare them or not, as in C, and omitting them simply ignores them:

```kotlin
fun main() {
    println("Hello world!")
}
```

```kotlin
fun main(args: Array<String>) {
    println("Hello world!")
}
```

`Array<String>` is Kotlin's array type, with a great deal of functionality Java's arrays lack — `map`, `filter`, `first` and the rest. It is not a wrapper object: on the JVM `Array<String>` **is** a `String[]`, and the extra methods are extension functions the compiler resolves statically, so there is no allocation and no indirection.

## Semicolons

Mandatory in Java, optional in Kotlin — needed only to separate two statements on one line:

```kotlin
val a = 0
val x = 5; val y = 10; println(x + y)
```

```java
final var a = 0;
final var x = 5; final var y = 10; System.out.println(x + y);
```

## Standard output

Java implicitly imports `java.lang`, which is where `System` lives, so printing is `System.out.println()`. Kotlin implicitly imports `kotlin`, `kotlin.io` and several others **as well as** `java.lang`, and `kotlin.io` provides `println()`, which on the JVM does call `System.out.println()`.

```kotlin
println("hello world!")
```

```java
System.out.println("hello world!");
```

`System.out.println()` still works in Kotlin. There is no reason to write it.

## `val` and `var`

Java gained type inference in Java 10 with `var`. Kotlin uses `var` for a **mutable** variable, with the type inferred or written after a colon, and `val` for a **read-only** one, which is what `final var` says in Java.

```kotlin
var a = 1
var b            // does not compile
var c: Int
c = 4
var d: Int = 5
val e = 10
e = 15           // does not compile
```

```java
var a = 1;
var b;           // also does not compile
int c;
c = 4;
int d = 5;
final int e = 10;
e = 15;          // also fails
```

`var b` fails for a reason worth naming — the source asks "how much memory???" — and it is not about memory. A declaration with no initializer gives the compiler nothing to infer the type **from**, which is why `var c: Int` on the next line is fine. Java's `var` fails for exactly the same reason. `var c: Int` followed by an assignment works because Kotlin tracks definite assignment: a local must be assigned before it is read, and the compiler checks it.

:::warning `final` in Kotlin
`final` exists in Kotlin but not for variables — `val` is that. It applies to classes and members, and it is the **default**: a Kotlin class is final unless declared `open`, which is the reverse of Java. `final` is only ever written on an override, to stop the chain going further:

```kotlin
open class Base { open fun f() {} }
open class Middle : Base() { final override fun f() {} }   // no further overriding
```
:::

`val` is also worth being precise about: it makes the **reference** read-only, not the object. A `val` holding a `MutableList` can still have items added to it — the same distinction as [[javascript-language#let-and-const|`const` in JavaScript]] and [[csharp-classes|`readonly` in C#]].

:::note
The source's comparison ends here, after `val` and `var`. Null safety, which is the largest difference between the two languages, is not covered.
:::
