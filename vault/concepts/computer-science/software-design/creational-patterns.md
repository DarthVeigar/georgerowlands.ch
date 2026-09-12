---
title: Creational Patterns
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [theory, reference]
status: draft
sources: ["src:0621e57536", "src:ae7a308920", "src:80dfb1a61b"]
---

# Creational Patterns

> Their intent is to hide **how** objects are created, so the client does not depend on it.

Every one of these is [[oop-design-principles#encapsulate-what-varies|encapsulating what varies]], applied to the one axis of object construction. The moment a class writes `new ConcreteThing()`, it is coupled to that class; these patterns are the ways out.

## Factory method

The **factory method** delegates instantiation to a method, either overridden in subclasses or declared static.

The trade-off between the two is worth being explicit about. A static factory method needs no instance to call, which is convenient. But a static method **cannot be overridden**, so the behaviour is fixed and subclasses cannot vary it, which forfeits the point of the pattern.

```plantuml
@startuml
class Creator{
    +someOperation()
    +createProduct(): Product
}
interface ProductInterface{
}
class ConcreteProduct{
}
class ConcreteCreator{
    +createProduct(): Product
}

Creator <|-- ConcreteCreator
Creator --> ProductInterface
ProductInterface <|-- ConcreteProduct
@enduml
```

The `Creator` calls `createProduct()` without knowing what it will get back; `ConcreteCreator` decides. Note which way the dependency runs: the base class depends only on the product **interface**, which is [[oop-design-principles#dependency-inversion|dependency inversion]].

![A pizza store class diagram: an abstract PizzaStore with an abstract createPizza(), subclassed by NYPizzaStore and ChicagoPizzaStore which each instantiate their own regional Pizza subclasses, with clients depending only on the abstract Pizza type.](../../../assets/creational-patterns/factory-method-example.png)

## Abstract factory

The **abstract factory** delegates the creation of whole **families** of objects to another object.

The difference from the factory method is the word *family*. A factory method produces one product and varies by subclassing the creator; an abstract factory produces several related products and varies by swapping the factory object, which guarantees the products are mutually consistent.

![The abstract factory structure: an AbstractFactory interface declaring createProductA and createProductB, two concrete factories each implementing both for their own variant, two abstract product interfaces with two concrete implementations each, and a Client holding only the AbstractFactory.](../../../assets/creational-patterns/abstract-factory-structure.png)

A practical question the structure leaves open: where does the concrete factory live so that everything can reach it? Often in a class of its own:

```java
public class CurrentFactory {
    private CurrentFactory() { }          // prevents instantiation
    private static Factory fac = null;
    public static Factory getFactory() { return fac; }
    public static void setFactory(Factory f) {
        if (f == null) throw new NullPointerException();
        fac = f;
    }
}
```

which is a [[creational-patterns#singleton|singleton]] in all but name, and inherits its problems: global mutable state, and no thread-safety on `setFactory`.

![The pizza ingredient factory: a PizzaIngredientFactory interface with createDough, createSauce, createCheese and more, implemented by a New York and a Chicago factory, each producing its own family of Dough, Sauce, Cheese and Clams implementations.](../../../assets/creational-patterns/abstract-factory-example.png)

The ingredient example shows why the family matters: a New York factory must not hand out Chicago dough with New York sauce, and having one object own every choice is what makes that impossible.

:::note The source names the wrong pattern
Its abstract factory section opens "The **factory method** pattern delegates the instantiation of object families to another object." It is the abstract factory that does; the sentence appears to be copied from the section above.
:::

## Singleton

The **singleton** ensures a class has exactly one instance, reached through a global access point. Configuration objects are the standard example.

The recipe is three restrictions:

- make the class `final`, so it cannot be subclassed;
- make the constructor `private`, so nothing else can instantiate it;
- add a static accessor that creates the instance on first use and returns it thereafter.

It should also either refuse to clone or return `this`, or the uniqueness is gone.

### Eager and lazy

**Eager** creates the instance when the class is first loaded, which may allocate something never used:

```java
public final class Singleton {
    private Singleton() {}
    private static Singleton instance = new Singleton();
    public static Singleton getInstance() {
        return instance;
    }
}
```

**Lazy** creates it on first access, which is cheaper and introduces a race: two threads can both find `instance == null`. Hence `synchronized`:

```java
public final class Singleton {
    private Singleton() {}
    private static Singleton instance = null;
    public static synchronized Singleton getInstance() {
        if (instance == null) instance = new Singleton();
        return instance;
    }
}
```

This is correct and pays for synchronization on **every** call, forever, to guard an initialization that happens once. The standard repair is [[java-memory-model#double-checked-locking|double-checked locking]], and the `volatile` there is not optional.

:::note The source's eager listing does not compile
It is written as `public static Singleton getInstance(){}` followed by `return instance;`, so the empty braces close the method immediately and the return statement is stranded outside it. Fixed above.
:::

### The holder idiom

Better than either: let the classloader do the work.

```java
public class Singleton {
    private Singleton() {}

    private static class LazyHolder {
        static final Singleton INSTANCE = new Singleton();
    }

    public static Singleton getInstance() {
        return LazyHolder.INSTANCE;
    }
}
```

`LazyHolder` is not loaded until `getInstance` first refers to it, so the instance is created lazily; and class initialization is **already** thread-safe by specification, so there is no lock and no cost after the first call. The one requirement is that the constructor must not throw, since a failed class initialization cannot be retried.

### The enum singleton

```java
public enum SingletonDriver implements Driver {
    INSTANCE;

    public String toString() { return "Singleton"; }
    public void playSong(File file) { /* ... */ }
}
```

Simple, thread-safe, and **serialization-proof for free**, which is the one that matters. Its limits: it cannot be extended to multiple instances later, and its fields are not serialized.

### Serialization

Deserializing a serialized singleton produces a **second** instance, which defeats the whole pattern. The fix is `readResolve`, which the deserialization machinery calls to substitute the object it returns:

```java
public final class Singleton implements Serializable {
    private Singleton() {}
    private static Singleton instance = null;
    public static synchronized Singleton getInstance() {
        if (instance == null) instance = new Singleton();
        return instance;
    }
    private Object readResolve() {
        return getInstance();
    }
}
```

The enum version needs none of this, because the language guarantees it.

:::warning The garbage collection advice is backwards
The source observes that a singleton's static instance is never reclaimed and recommends holding it in a `WeakReference` or `SoftReference`.

The observation is right and the conclusion is not, for most singletons. Never being reclaimed is the **point**: a configuration object that vanished under memory pressure and came back as a fresh instance would violate the one guarantee the pattern makes, and any state accumulated on it would be silently lost. Weak or soft references are appropriate for a **cache**, which is a different pattern with a different contract.

The real lesson in the observation is that a singleton is global state with the lifetime of the process, which is the standard argument against reaching for one.
:::

## Prototype

The **prototype** pattern creates new objects by copying existing ones, which matters when construction is expensive or when the exact class to construct is not known statically.

```plantuml
@startuml
interface PrototypeInterface{
    clone()
}

class ConcretePrototype{
    clone()
}

class SubClassPrototype{
    clone()
}

PrototypeInterface <|-- ConcretePrototype
ConcretePrototype <|-- SubClassPrototype
@enduml
```

### Cloning with `Object.clone()`

Java's built-in route:

```java
class Object {
    protected Object clone() throws CloneNotSupportedException { /* ... */ }
}
```

`protected` means it cannot be called on a variable of static type `Object`, only on a type that overrides it with wider visibility. Calling it does three things:

1. it checks that the class implements `Cloneable`, a **marker** interface with no methods, and throws `CloneNotSupportedException` if not;
2. it allocates a new instance the size of the original, **without calling any constructor**;
3. it copies the original's memory byte for byte into it.

Step three is the trap. Copying bytes copies **references**, so an object-valued field ends up pointed at the same object in both copies: a **shallow** copy. A deep copy means overriding `clone` and cloning each object-valued field yourself.

Two further wrinkles. When overriding, the return type may be narrowed from `Object` to the actual class, which spares callers a cast. And `final` fields can only be copied, never reassigned, so a class with a `final` field that needs a different value in the copy cannot use `clone` at all.

### Copy constructors

A constructor taking an instance of its own type and initializing the new object from it. Verbose, and it has none of `clone`'s problems: constructors run, `final` fields can be set, and the depth of the copy is written out explicitly rather than inherited.

### Cloning by serialization

If every class involved is `Serializable`, writing an object to a byte array and reading it back produces a **deep** copy for free:

```java
Object clone() {
    ByteArrayOutputStream baos = new ByteArrayOutputStream();
    ObjectOutputStream oos = new ObjectOutputStream(baos);
    oos.writeObject(this);
    oos.close();
    byte buf[] = baos.toByteArray();
    ByteArrayInputStream bais = new ByteArrayInputStream(buf);
    ObjectInputStream ois = new ObjectInputStream(bais);
    Object c = ois.readObject();
    return c;
}
```

Deep by construction, slow, and it silently requires the entire reachable object graph to be serializable.
