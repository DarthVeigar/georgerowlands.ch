---
title: JavaScript Arrays and Collections
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [theory, reference]
status: draft
sources: ["src:a5ec36d942"]
---

# JavaScript Arrays and Collections

> The method catalogue, and the single question to ask of each one: does it mutate, or does it return something new?

## Arrays

A JavaScript array has no fixed length, so it behaves like Java's `ArrayList` rather than a C array. It is also an **object**, with integer-ish string keys, which is where several of its oddities come from; engines optimize the dense case into a real contiguous buffer and fall back to a dictionary when they cannot.

```javascript
const cars = ["Saab", "Volvo", "BMW"];
cars = [];          // TypeError: the binding is const
cars[0] = "Mini";   // fine: the contents are not

cars.push("Saab", "Mercedes");   // append, returns the new length
console.log(cars.length);        // 5
cars.pop();                      // removes and returns the last element

const person = ["John", "Doe", 46];   // elements need not share a type

const numbers = new Array(1, 2, 3, 4, 5);   // the [] literal is preferred
numbers[20] = 21;
```

That last line makes the array **sparse**. Indexes 5 to 19 are not elements at all: reading one gives `undefined`, but the slot does not exist, `5 in numbers` is `false`, and `forEach`, `map` and `filter` skip them while `length` still reports $21$. Sparse arrays are best avoided rather than reasoned about.

`new Array` has one further trap the literal does not: with a **single** numeric argument it sets the length instead of holding one element, so `new Array(5)` is five empty slots.

### Checking for an array

`typeof` is no help, because an array is an object:

```javascript
const cars = ["Saab", "Volvo", "BMW"];
console.log(typeof cars);           // "object"
console.log(Array.isArray(cars));   // true
console.log(cars instanceof Array); // true
```

`Array.isArray` is the one to use. `instanceof` checks against the `Array` of the **current** realm, so it returns `false` for an array that came from an iframe or a worker.

### Mutating or not

Worth having as a table, since it is the property that actually causes bugs:

| Mutates in place | Returns a new value |
| --- | --- |
| `push`, `pop`, `shift`, `unshift` | `concat`, `slice`, `join` |
| `sort`, `reverse`, `splice`, `fill` | `map`, `filter`, `reduce` |

`sort` and `reverse` are the two that catch people, because they look like queries and are not.

### Sorting

`sort()` converts each element to a string and sorts by UTF-16 code unit, which is right for lowercase ASCII words and wrong for everything else, numbers included:

```javascript
const cars = ["Saab", "Volvo", "BMW"];
console.log(cars.sort());    // ['BMW', 'Saab', 'Volvo']
console.log(cars);           // ['BMW', 'Saab', 'Volvo'] — the array itself changed

const numbers = [3, 20, 100];
console.log(numbers.sort());    // [100, 20, 3]   "100" < "20" < "3"
console.log(numbers.reverse()); // [3, 20, 100]
```

The **compare function** takes the control back. It receives two elements and returns a number whose **sign** is what matters: negative puts `a` first, positive puts `b` first, zero leaves their relative order alone.

```javascript
const numbers = [3, 20, 100];
console.log(numbers.sort((a, b) => a - b));   // [3, 20, 100]
```

`undefined` elements are moved to the end without being passed to the comparator at all. And since ES2019 the sort is required to be **stable**, so "returns 0 keeps the original order" is a guarantee rather than an implementation detail — which is what makes sorting twice, by secondary key then primary, work.

### Searching and filtering

`indexOf` and `lastIndexOf` look for a **value**, returning $-1$ when it is absent, and take an optional index to start from:

```javascript
const beasts = ["ant", "bison", "camel", "duck", "bison"];

console.log(beasts.indexOf("bison"));      // 1
console.log(beasts.indexOf("bison", 2));   // 4, searching from index 2
console.log(beasts.lastIndexOf("bison"));  // 4
```

:::note
When the index is not needed, `includes()` says it directly, and unlike `indexOf` it finds `NaN`:

```javascript
console.log(beasts.includes("ant"));       // true
console.log(beasts.indexOf("ant") !== -1); // true
console.log([NaN].includes(NaN));          // true
console.log([NaN].indexOf(NaN));           // -1
```
:::

`findIndex` and `findLastIndex` take a **predicate** instead of a value, and `find` returns the element rather than its position, or `undefined`:

```javascript
const firstBIndex = beasts.findIndex(b => b.toLowerCase().startsWith("b"));
console.log(firstBIndex);   // 1

const array = [5, 12, 8, 130, 44];
console.log(array.find(e => e % 2 === 0));   // 12
console.log(array.some(e => e % 2 === 0));   // true
console.log(array.every(e => e % 2 === 0));  // false
```

`some` is the version for when only the existence matters, and `every` its universal counterpart. Both short-circuit.

`filter` calls the predicate once per element and collects those for which it returns true, into a **new** array:

```javascript
const words = ["spray", "limit", "elite", "exuberant", "destruction", "present"];

console.log(words.filter(w => w.length > 6));            // ['exuberant', 'destruction', 'present']
console.log(words.filter((w, index) => index % 2 === 0)); // ['spray', 'elite', 'destruction']
```

The second argument of the callback is the index, available to all of these.

### The ends

`shift` and `unshift` are `pop` and `push` at the front:

```javascript
const cars = ["Saab", "Volvo", "BMW"];
console.log(cars.shift());               // "Saab" — the removed element
console.log(cars);                       // ['Volvo', 'BMW']
console.log(cars.unshift("Saab", "Mini")); // 4 — the new length
console.log(cars);                       // ['Saab', 'Mini', 'Volvo', 'BMW']
```

Their **return values** are the removed element and the new length, not the array; the source prints the resulting arrays as though they were returned. The front operations also cost $O(n)$, since every remaining index shifts.

### Combining

```javascript
const elements = ["Fire", "Air", "Water"];
console.log(elements.join());      // "Fire,Air,Water"
console.log(elements.join("-"));   // "Fire-Air-Water"

const array1 = ["a", "b", "c"];
const array2 = ["d", "e", "f"];
console.log(array1.concat(array2)); // ['a','b','c','d','e','f']
console.log(array1);                // unaffected
```

`join` uses a comma when no separator is given, and renders `null` and `undefined` as empty strings.

### Slicing and splicing

`slice(start, end)` returns a **shallow copy** of a portion, with `end` exclusive. A negative index counts from the back, `-1` being the last element:

```javascript
const animals = ["ant", "bison", "camel", "duck", "elephant"];

console.log(animals.slice(2));      // ['camel', 'duck', 'elephant']
console.log(animals.slice(2, 4));   // ['camel', 'duck']
console.log(animals.slice(-2));     // ['duck', 'elephant']
console.log(animals.slice(2, -1));  // ['camel', 'duck']
console.log(animals.slice());       // a full shallow copy
```

`splice(start, deleteCount, ...items)` does the same indexing but **in place**, and inserting, replacing and removing are all the same call with different arguments:

```javascript
const months = ["Jan", "March", "April", "June"];

months.splice(1, 0, "Feb");    // insert at 1, delete nothing
console.log(months);           // ['Jan', 'Feb', 'March', 'April', 'June']

months.splice(4, 1, "May");    // replace 1 element at 4
console.log(months);           // ['Jan', 'Feb', 'March', 'April', 'May']

months.splice(2, 1);           // remove 1 element at 2
console.log(months);           // ['Jan', 'Feb', 'April', 'May']
```

It returns the removed elements. `toSpliced`, `toSorted` and `toReversed` are the non-mutating versions added in ES2023.

### `map`, `reduce` and `forEach`

`map` applies a function to every element and collects the results:

```javascript
const arr = [1, 4, 9, 16];

console.log(arr.map(x => x * 2));   // [2, 8, 18, 32]

const square = x => x * x;
console.log(arr.map(square));       // [1, 16, 81, 256]
```

`reduce` collapses an array to a single value, left to right. The callback's first argument is the **accumulator**, carrying the result so far; the optional second argument of `reduce` is its initial value, and without one the first **element** becomes the accumulator and the first iteration is skipped:

```javascript
const arr = [1, 2, 3, 4];

let iterations = 0;
const sumWithInitial = arr.reduce((acc, value) => {
  iterations++;
  return acc + value;
}, 0);
console.log(sumWithInitial);   // 10
console.log(iterations);       // 4

iterations = 0;
const sumWithoutInitial = arr.reduce((acc, value) => {
  iterations++;
  return acc + value;
});
console.log(sumWithoutInitial); // 10
console.log(iterations);        // 3

const sumEvenIndexes = arr.reduce(
  (acc, value, index) => (index % 2 === 0 ? acc + value : acc), 0);
console.log(sumEvenIndexes);    // 4, from 1 + 3
```

The two counts, $4$ and $3$, are the initial value's whole visible effect. Omitting it on an **empty** array is the case that throws, which is the reason to supply one.

`reduceRight` goes the other way, without the cost of a `reverse` first.

`forEach` runs a function for its effects, and its return value is always `undefined`:

```javascript
const arr = [1, 2, 3, 4];

arr.forEach((element, index) => console.log(`${index}: ${element}`));

arr.forEach(element => element += 1);
console.log(arr);   // [1, 2, 3, 4] — unchanged

const animals = [{ name: "ant" }, { name: "bison" }, { name: "camel" }];
animals.forEach(animal => animal.name = animal.name.toUpperCase());
console.log(animals);   // names now in CAPS
```

`forEach` does not modify the array, but the callback can, and the two examples are the difference between reassigning a parameter — which is a local variable — and mutating the object it points at. `forEach` also cannot be stopped: there is no `break`, and `return` only ends that one call. A `for ... of` loop is the answer when the loop must stop early.

## Sets and maps

`Set` is the built-in with [[sets|set semantics]]: unique elements, in **insertion order**, which makes iteration deterministic.

Equality is **SameValueZero**, which agrees with `===` except that `NaN` equals itself. `+0` and `-0` are the same value under it, as the name says; the source states the opposite. That is the one point where it differs from `Object.is`.

The specification requires better than $O(n)$ average access, without saying how, so an engine may use a [[hash-tables|hash table]] with $O(1)$ lookup, a [[binary-search-trees|search tree]] with $O(\log n)$, or anything else fast enough.

```javascript
const mySet = new Set();

mySet.add(1);             // { 1 }
mySet.add(5);             // { 1, 5 }
mySet.add(5);             // already present
mySet.add("some text");   // any type

const obj = { a: 1, b: 2 };
mySet.add(obj);
mySet.add(obj);              // already present
mySet.add({ a: 1, b: 2 });   // a different object, so it is added

mySet.has(1);               // true
mySet.has(obj);             // true
mySet.has({ a: 1, b: 2 });  // false — a different reference

mySet.size;      // 5
mySet.delete(5);
mySet.size;      // 4

mySet.forEach(e => console.log(e));
```

Objects compare by **reference**, which is the line worth remembering: two structurally identical objects are two elements.

Set operations — union, intersection, difference — had to be written by hand until ES2025 added `union`, `intersection`, `difference`, `symmetricDifference`, `isSubsetOf`, `isSupersetOf` and `isDisjointFrom` as methods.

`values()`, `keys()` and `entries()` all return [[iterator|iterators]]. On a `Set` the first two are the same thing and `entries()` yields each element paired with itself, which exists only so a `Set` and a `Map` can be iterated by the same code.

`Map` is the key-value counterpart, under the same complexity requirement, and there `keys()`, `values()` and `entries()` each mean something distinct. Both can be built from any iterable:

```javascript
const myMap = new Map([
  ["a", 1],
  ["b", 2],
  ["c", 3],
]);

console.log(myMap.get("a"));   // 1
myMap.set("a", 97);
console.log(myMap.get("a"));   // 97

console.log(myMap.size);       // 3
myMap.delete("b");
console.log(myMap.size);       // 2

for (const [key, value] of myMap) {
  console.log(`${key}: ${value}`);
}
```

A `Map` is iterable directly, so `myMap.entries()` in the loop is optional. Its advantages over a plain object are that **any** value may be a key rather than only strings and symbols, the insertion order is kept, `size` is $O(1)$, and there is no prototype chain to collide with.

:::warning Properties on a map are not entries
A `Map` is still an object, so assigning a property works and is visible, but it goes nowhere near the map's contents:

```javascript
const myMap = new Map();
myMap["bla"] = "blaa";

console.log(myMap.has("bla"));      // false
console.log(myMap.delete("bla"));   // false
console.log(myMap.size);            // 0
```

`set` and `get` are the only way in and out.
:::

### Weak collections

`WeakSet` holds only objects, and holds them **weakly**: an object referenced by nothing but the `WeakSet` can be garbage collected, and disappears from it when it is. `WeakMap` is the same for keys, and collecting a key drops its value with it.

Because entries can vanish at any moment, these are deliberately not iterable and have no `size`; exposing either would let a program observe when the collector ran.

The use is associating data with an object you do not own, without keeping it alive. Guarding a recursive walk against cycles is the example the source gives:

```javascript
function execRecursively(fn, subject, _refs = new WeakSet()) {
  if (_refs.has(subject)) return;   // avoid infinite recursion

  fn(subject);
  if (typeof subject === "object") {
    _refs.add(subject);
    for (const key in subject) {
      execRecursively(fn, subject[key], _refs);
    }
    _refs.delete(subject);
  }
}
```

The `delete` on the way out makes this a guard against the **current path** rather than against revisiting, so a shared subtree is still processed once per path that reaches it.
