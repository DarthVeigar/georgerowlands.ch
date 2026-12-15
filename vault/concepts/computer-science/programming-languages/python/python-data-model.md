---
title: The Python Data Model
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [theory, reference]
status: draft
hidden: true
sources: ["src:da2e5164d3"]
---

# The Python Data Model

> Notes from the first two chapters of *Fluent Python* by Luciano Ramalho.

## The data model

Python's **data model** is the set of hooks — the special, magic or **dunder** methods — that let your own classes behave like the built-in ones. It is there to be used: implementing the right handful of dunders is what makes a class work with `len()`, `for`, `in`, `[]`, `sorted()` and the rest, without any of those knowing about it.

The rule for calling them: **don't**. Use the built-in function — `len(obj)`, `iter(obj)`, `str(obj)` — rather than `obj.__len__()`. The built-in may have a faster path, and for some types it does exactly that.

A worked example, which is the book's:

```python
import collections

Card = collections.namedtuple('Card', ['rank', 'suit'])

class FrenchDeck:
    RANKS = [str(n) for n in range(2, 11)] + list('JQKA')
    SUIT_VALUES = {'Spades': 3, 'Hearts': 2, 'Diamonds': 1, 'Clubs': 0}

    def __init__(self):
        # cartesian product of ranks and suits using listcomps
        self._cards = [Card(rank, suit) for suit in self.SUIT_VALUES
                                        for rank in self.RANKS]

    def __len__(self):
        return len(self._cards)

    def __getitem__(self, position):
        return self._cards[position]

    def card_value(self, card):
        rank_value = self.RANKS.index(card.rank)
        return rank_value * len(self.SUIT_VALUES) + self.SUIT_VALUES[card.suit]

deck = FrenchDeck()
sorted_deck = sorted(deck, key=deck.card_value)
```

Two methods, and the class is already a sequence: `len(deck)` works, `deck[0]` works, slicing works, `for card in deck` works, `card in deck` works, `random.choice(deck)` works, and `sorted` works. None of that was written. `__getitem__` alone makes the object iterable, because the fallback protocol calls it with $0, 1, 2, \dots$ until `IndexError`.

`card_value` is the ordering: the rank's position in `RANKS`, times the number of suits, plus the suit's own value. Multiplying by the suit count is what makes rank dominate and suit break the tie.

`collections.namedtuple` is the shortest way to a class that is nothing but a few attributes — and for anything with behaviour or defaults, `typing.NamedTuple` and `dataclasses.dataclass` are the modern versions of the same idea.

### `__repr__` and `__str__`

`__repr__` is for **developers**, and should look like something that could reconstruct the object; `__str__` is for **end users**, and is what `print` shows. If only one is written, write `__repr__` — `str()` falls back to it, and the reverse is not true.

### Truthiness

A custom object is **truthy** by default. `bool(x)` calls `__bool__` if it exists, otherwise `__len__`, treating $0$ as false, and if neither exists the answer is `True`. So an empty collection is falsy only because it said how long it is.

### `ABC`

Abstract Base Class: `collections.abc` defines what a `Sequence`, a `Mapping` or an `Iterable` *is*, in terms of the dunders each requires.

:::note An implementation detail
For NumPy and for the built-in types implemented in C, `__len__` does not run any Python: it reads the `ob_size` field of the `PyVarObject` struct directly, which is why `len()` is $O(1)$ and a function call cheaper than a method lookup would be. Not important to know, and a good illustration of why `len(x)` is preferred over `x.__len__()`.
:::

## Sequences

### Comprehensions and generator expressions

A **list comprehension** is more readable than the equivalent `for` loop and generally faster than `map` and `filter` with a lambda, since it avoids a function call per element. Its one job is to build a list; using one for its side effects is a misuse.

A **generator expression** yields items one at a time instead of building the list, and can be passed to a function without parentheses of its own:

```python
tuple(ord(symbol) for symbol in symbols)
```

For anything large, this is the difference between constant and linear memory.

### Tuples

Tuples are **immutable**, and that is a statement about the tuple, not about what it holds — a tuple containing a list can still change underneath you, and such a tuple is not hashable.

They are also not merely immutable lists. A tuple is often a **record**: position is meaning, and the absence of field names is the only thing separating it from a `namedtuple`.

### Unpacking

```python
a, b = b, a                  # swap, with no temporary
_, b = (1, 2)                # discard
head, *tail = [1, 2, 3, 4]   # head = 1, tail = [2, 3, 4]
return a, b                  # several return values
```

`*` grabs the excess, and may appear in any one position — `first, *middle, last` works too.

**Pattern matching** (`match`/`case`) generalizes this to structure and type, and is clear for simple shapes; complex patterns get hard to read quickly.

### `deque`

`collections.deque` is the right structure for a queue: adding and removing at **either** end is $O(1)$, where a list has to shift every element to remove from the front.

Passing `maxlen` makes it a **bounded** queue that discards from the opposite end when it is full, which is a ring buffer in one argument.

(It is described as a doubly linked list, and is one of **blocks** rather than of elements: CPython links fixed-size arrays of pointers, which is what keeps indexing near the ends fast.)

### Slices

A slice is an **object**. `slice(1, 5, 2)` can be given a name, stored, and passed around, which is how a fixed-format record is parsed readably.

Slices also assign, which mutates a list in place:

```python
l[2:5] = [20, 30]   # replaces three elements with two
del l[5:7]
```

The right-hand side must be an iterable, so `l[2:5] = 100` is an error where `l[2:5] = [100]` is not.

### `array` and `bisect`

`array.array` stores a large number of numbers far more compactly than a list does, because it holds the raw values rather than pointers to boxed objects — at the price of a single type for the whole array.

`bisect` does binary search and ordered insertion into an already-sorted sequence, which is the cheap way to keep a list sorted without re-sorting it.

**Memory views** are a zero-copy view over another object's buffer, letting a slice be read or written without copying — the source records "seem complicated and I don't really understand them yet", and they are mostly needed when handling large binary data.

:::note
The source's notes end at the heading `## Chapter 3: Dictionaries and Sets`, with nothing under it.
:::
