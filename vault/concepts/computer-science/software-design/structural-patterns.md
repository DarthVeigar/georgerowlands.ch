---
title: Structural Patterns
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [theory, reference]
status: draft
sources: ["src:473ab37f19", "src:7066c36ee7"]
---

# Structural Patterns

> How objects are put together, rather than how they are made or how they behave.

Both patterns here are about **composing objects at runtime** instead of building a class hierarchy at compile time, which is [[oop-design-principles#favour-composition-over-inheritance|favour composition over inheritance]] in two different shapes.

## Composite

The **composite** pattern represents recursive, tree-like structures where individual objects and compositions of objects are treated **uniformly**.

The filesystem is the standard example: there are files and folders, folders contain files and other folders, and operations like delete or move apply to either without the caller caring which it has.

```plantuml
@startuml
interface ComponentInterface{
    +execute()
}
class Leaf{
    +execute()
}
class Composite{
    -children: Component[]
    +add()
    +remove()
    +getChildren()
    +execute()
}

ComponentInterface <--o Composite
ComponentInterface <|-- Leaf
ComponentInterface <|-- Composite
@enduml
```

The structure is a [[trees|tree]] with the recursion expressed in the type system: `Composite` both **implements** `Component` and **holds** `Component`s, so a composite can contain composites to any depth. `Composite.execute()` delegates to its children; `Leaf.execute()` does the actual work.

### Where the managing methods go

`add`, `remove` and `getChildren` only make sense on a composite, and there are two places to declare them.

**On the composite (the "safe" version).** Clear separation, and the methods exist only where they are usable. The cost is that a caller holding a `Component` has to **downcast** to add anything to it.

**On the component (the "transparent" version).** Every node has a uniform interface and no casting is needed. The cost is that leaves must implement methods that make no sense for them, usually by throwing, which is a direct violation of [[oop-design-principles#liskov-substitution|Liskov substitution]] and of [[oop-design-principles#interface-segregation|interface segregation]].

There is no third option, and which one is right depends on whether the client code is more damaged by casts or by methods that throw.

### Preventing cycles

A tree stops being a tree if a node appears in two composites, or if a composite ends up containing one of its own ancestors. Neither is prevented by the structure, so it must be checked on insertion. A flag on the component catches the first case and a reachability search catches the second:

```java
public void addFigure(Figure f) {
    if (f.contained)
        throw new IllegalArgumentException();
    if (contains(f, this)) {
        throw new IllegalArgumentException();
    }
    figures.add(f);
    f.contained = true;
}

private boolean contains(Figure g1, GroupFigure g2) {
    if (g1 == g2) {
        return true;
    } else if (g1 instanceof GroupFigure) {
        for (Figure f : ((GroupFigure) g1).figures) {
            if (contains(f, g2))
                return true;
        }
    }
    return false;
}
```

The second check is the interesting one, and it reads backwards at first: it asks whether **this composite** is reachable from the figure being added. If it is, adding the figure would close a cycle.

## Decorator

The **decorator** pattern adds responsibilities to an object without a class per combination.

The alternative it replaces is a subclass for every possible mix of features, which grows as the **product** of the options: four condiments give sixteen beverage classes. A decorator wraps an object, adds its own behaviour, and delegates the rest, so features **stack** additively instead.

```plantuml
@startuml
class Component {
  +operationA()
  +operationB()
}
class IDecorator {
  Component wrappedObj
  +operationA()
  +operationB()
}
class ConcreteDecoratorA{
  Object newState
  +operationA()
  +operationB()
}
class ConcreteDecoratorB{
  +operationA()
  +operationB()
  +newBehavior()
}
class ConcreteComponent {
  +operationA()
  +operationB()
}

Component <|-- IDecorator
Component <|-- ConcreteComponent
IDecorator <|-- ConcreteDecoratorA
IDecorator <|-- ConcreteDecoratorB
Component <-- IDecorator
@enduml
```

Two relationships between `IDecorator` and `Component` carry the whole pattern, and both are needed: a decorator **is a** component, so it can go anywhere one can, and it **has a** component, so it can delegate. That is what lets decorators be nested inside each other arbitrarily.

Inside an operation, a decorator can do work before the delegation, after it, or both.

```java
public abstract class Beverage {
    String description = "Unknown Beverage";

    public String getDescription() {
        return description;
    }

    public abstract double cost();
}

public abstract class CondimentDecorator extends Beverage {
    public abstract String getDescription();
}

public class Espresso extends Beverage {
    public Espresso() {
        description = "Espresso";
    }

    public double cost() {
        return 1.99;
    }
}

public class Milk extends CondimentDecorator {
    Beverage beverage;

    public Milk(Beverage beverage) {
        this.beverage = beverage;
    }

    public String getDescription() {
        return beverage.getDescription() + ", Milk";
    }

    public double cost() {
        return .10 + beverage.cost();
    }
}
```

`new Milk(new Milk(new Espresso()))` costs $2.19$ and describes itself as "Espresso, Milk, Milk", with no class for double-milk espresso ever written. Both methods show the shape: compute this decorator's contribution, then ask the wrapped object for the rest.

Java's own `java.io` streams are the canonical deployment: `new BufferedReader(new InputStreamReader(System.in))` is two decorators over a stream.

:::note The price of it
The pattern's cost is a cloud of small objects and a stack trace that goes through every layer, and the fact that a decorated object is **not** identity-equal to the thing it wraps, so any code comparing with `==` or relying on the concrete type breaks.
:::
