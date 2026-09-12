---
title: The JavaScript Language
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [theory, reference]
status: draft
sources: ["src:377edd3939", "src:f99775706a", "src:68a71f40ea", "src:3c5ebd3b67"]
---

# The JavaScript Language

> Bindings, `this`, prototypes and modules — the four places JavaScript surprises people who arrive from elsewhere.

## `let` and `const`

Before ES6 there were two scopes: **global** and **function**. `var` belongs to the second, which is why the first example below leaks:

```javascript
{
  var x = 2;
}
// x CAN be used here
{
  let y = 2;
}
// y can NOT be used here
```

`let` and `const` are **block** scoped, and the block is any `{ ... }`, including a loop body or an `if`.

`const` is the misleading one. It makes the **binding** constant, not the value. A `const` object can have its properties changed, added to and deleted; what it cannot do is be reassigned:

```javascript
const car = { type: "Fiat", model: "500", color: "white" };
car.color = "red";                                   // fine
car.owner = "Johnson";                               // fine
car = { type: "Volvo", model: "EX60", color: "red" }; // TypeError
```

`Object.freeze(car)` is the separate thing that makes the properties immutable, and it is shallow.

The second difference is **hoisting**. All three declarations are hoisted to the top of their scope, but only `var` is initialized to `undefined` when it is. A `let` or `const` exists but cannot be touched between the top of the block and its declaration, a window called the **temporal dead zone**:

```javascript
console.log(a);   // undefined
var a = 1;

console.log(b);   // ReferenceError: Cannot access 'b' before initialization
let b = 1;
```

The error is the improvement. The `var` version silently reads a value that was never written.

## Arrow functions

An arrow function is shorter, and it treats `this` differently:

```javascript
function callMe(name) {
  console.log(name);
}

const callMe = function (name) {
  console.log(name);
};

const callMe = (name) => {
  console.log(name);
};
```

A single expression body has an implicit return, and a single parameter needs no parentheses, so `x => x * 2` is a whole function.

## `this`

`this` in a normal function is decided **by how the function is called**, not by where it is written. Four rules, in order of precedence:

| Call | `this` is |
| --- | --- |
| `new Foo()` | the newly created object |
| `foo.call(obj)`, `foo.apply(obj)`, `foo.bind(obj)` | the given object |
| `obj.foo()` | `obj`, the object left of the dot |
| `foo()` | `undefined` in strict mode, the global object otherwise |

Which is why detaching a method breaks it:

```javascript
const counter = {
  count: 0,
  increment() { this.count++; }
};

counter.increment();                  // fine, `this` is counter
const inc = counter.increment;
inc();                                // TypeError: this is undefined

setTimeout(counter.increment, 100);   // the same bug, harder to see
```

The dot is doing the work, and passing the function anywhere loses it.

`bind` is the explicit fix. It returns a **new** function with `this` permanently fixed, and cannot be re-bound:

```javascript
const bound = counter.increment.bind(counter);
setTimeout(bound, 100);               // works
```

`call` and `apply` fix `this` and invoke immediately, differing only in how the remaining arguments are passed — `call(obj, a, b)` separately, `apply(obj, [a, b])` as an array.

An **arrow function has no `this` of its own.** It closes over the `this` of the scope it was written in, which is decided once, lexically, and cannot be changed by `call`, `apply` or `bind`. That is why arrows are the usual answer for callbacks:

```javascript
const timer = {
  seconds: 0,
  start() {
    setInterval(() => { this.seconds++; }, 1000);   // `this` is still timer
  }
};
```

and the wrong choice for a method on an object literal, where there is no enclosing `this` to inherit:

```javascript
const broken = {
  count: 0,
  increment: () => { this.count++; }   // `this` is the module or global scope
};
```

The same reason makes arrows unusable as constructors and as anything that needs `arguments`.

## Objects, classes and prototypes

Every object has a hidden link to another object, its **prototype**. When a property is not found on an object, the lookup follows that link, and then the next, until it reaches `null`. That chain is the whole of JavaScript's inheritance.

```javascript
const animal = { eats: true };
const rabbit = Object.create(animal);   // rabbit's prototype is animal
rabbit.jumps = true;

console.log(rabbit.jumps);  // true,  own property
console.log(rabbit.eats);   // true,  found on the prototype
console.log(rabbit.hasOwnProperty("eats"));  // false
```

Two things follow that catch people out. **Writes never travel up the chain**: assigning to `rabbit.eats` creates an own property on `rabbit` and leaves `animal` alone. And the chain is **live**: adding a property to `animal` afterwards makes it visible on `rabbit` immediately, because nothing was copied.

`class` is syntax over exactly this:

```javascript
class Human {
  species = "human";
}

class Person extends Human {
  name = "Max";
  printMyName = () => {
    console.log(this.name);
  };
}

const person = new Person();
person.printMyName();         // Max
console.log(person.species);  // human
```

`extends` sets `Person.prototype`'s prototype to `Human.prototype`; `new` creates an object whose prototype is `Person.prototype` and runs the constructor with `this` bound to it. There is no separate class machinery underneath.

One detail in that example is worth naming, because it is a real difference and not a style choice. `printMyName` is a **class field** holding an arrow function, so each instance gets its own copy, with `this` lexically fixed. Written as a method:

```javascript
class Person extends Human {
  printMyName() { console.log(this.name); }
}
```

there is a **single** function living on `Person.prototype`, shared by every instance, and `this` is decided by the call — so `const f = person.printMyName; f()` breaks, where the field version survives. The field trades memory per instance for a method that can be passed around.

## Modules

Code is split across files, and `export` and `import` are what connect them. There are two kinds of export, **default** and **named**:

```javascript
export default function parse(input) { /* ... */ }
export const someData = 42;
export function helper() { /* ... */ }
```

A file may have **one** default export and any number of named ones, and may mix them. The default is imported under a name of the importer's choosing; named exports must be imported by their own names:

```javascript
import someNameOfYourChoice from "./path/to/file.js";
import { someData, helper } from "./path/to/file.js";
import { someData as data } from "./path/to/file.js";
import * as upToYou from "./path/to/file.js";          // one namespace object
```

The last form bundles everything into an object, accessed as `upToYou.someData`.

Imports are **hoisted and static**: the specifier must be a literal, so the dependency graph is known before any code runs. That is what makes bundlers able to tree-shake, and it is why a conditional import needs the separate `import()` function, which returns a [[javascript-async|promise]].
