---
title: OOP Design Principles
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [theory, reference]
status: draft
sources: ["src:a1bfad328c"]
---

# OOP Design Principles

> The principles the [[creational-patterns|patterns]] are solutions to. Read these first and most of the patterns stop looking arbitrary.

## SOLID

Five design principles for code that stays maintainable, introduced by Robert C. Martin in *Agile Software Development, Principles, Patterns, and Practices*.

### Single responsibility

> A class or method should have a single purpose, and therefore only one reason to change.

![A Swiss Army knife with dozens of blades fanned out in every direction, captioned "Single Responsibility Principle: just because you can doesn't mean you should".](../../../assets/oop-design-principles/single-responsibility.png)

"One reason to change" is the operative phrase, and it is sharper than "does one thing". A class that formats a report *and* decides where to save it has two reasons to change, because the format and the storage are decided by different people at different times.

### Open/closed

> Classes should be open for extension but closed for modification.

![Two anatomical dolls with their chest cavities open, captioned "Open Closed Principle: open chest surgery is not needed when putting on a coat".](../../../assets/oop-design-principles/open-closed.png)

New behaviour arrives as new code, not as edits to old code. This prevents the situation where changing one class forces every dependent class to be adapted too. Interfaces are how it is achieved: several implementations behind one unchanging API.

### Liskov substitution

> Subtypes should be substitutable for their base types.

![A live mallard duck beside a plastic toy duck, captioned "Liskov Substitution Principle: if it looks like a duck, quacks like a duck, but needs batteries, you probably have the wrong abstraction".](../../../assets/oop-design-principles/liskov-substitution.png)

Anywhere a base type works, a subtype must work, without the caller knowing or caring. The classic violation is a subclass that throws on a method the base type promises, or that strengthens a precondition: a `Square` inheriting from `Rectangle` breaks any caller that sets width and height independently.

### Interface segregation

> Prefer fine-grained, client-specific interfaces over general-purpose ones. Clients should not depend on methods they do not use.

![A single USB plug beside a hub bristling with ports, switches and a large red button, captioned "Interface Segregation Principle: you want me to plug this in, where?".](../../../assets/oop-design-principles/interface-segregation.png)

A fat interface forces every implementer to supply methods it has no use for, which is how `UnsupportedOperationException` gets written.

:::note The source's aside about strategy
It adds "(which slightly contradicts the strategy pattern)". There is no contradiction: a [[behavioural-patterns#strategy|strategy]] interface is typically one or two methods, which is as segregated as an interface gets. The tension it may be reaching for is the opposite one, that a strategy interface must be **wide enough** for every algorithm it will ever hold, which pushes against splitting it further. That is a real trade-off, but it is a tension with the strategy pattern's own requirement, not with this principle.
:::

### Dependency inversion

> Depend on abstractions, not on concrete classes.

![A spool of solder and a soldering iron beside a wall socket with a plug in it, captioned "Dependency Inversion Principle: would you solder a lamp directly to the electrical wiring in a wall?".](../../../assets/oop-design-principles/dependency-inversion.png)

The "inversion" is that the high-level policy defines the interface and the low-level detail implements it, rather than the policy reaching down to a concrete class. The socket is specified by the building, and the lamp conforms.

## Other principles

### Favour composition over inheritance

Holding a collaborator lets behaviour change **at runtime**; inheriting fixes it at compile time. This is exactly what [[behavioural-patterns#strategy|strategy]] buys over a subclass per algorithm, and it is why inheritance hierarchies that encode variation tend to explode combinatorially.

### Program to an interface, not an implementation

Avoid naming concrete classes; declare the interface. Implementations then swap without touching the caller.

### Encapsulate what varies

Identify the parts that change and hide them behind a stable API. Everything else can then ignore them, which is what limits the blast radius of a change. Every pattern on the neighbouring pages is an instance of this one principle applied to a different axis of variation: how objects are created, how they are composed, how they behave.

### KISS

Keep it simple. Simpler code is easier to maintain and to understand, and a pattern applied where it is not needed makes the code worse, not better.
