---
title: Hash Tables
type: concept
created: 2026-09-10
updated: 2026-09-10
tags: [theory, reference]
status: draft
sources: ["src:548219a39a"]
---

# Hash Tables

[[binary-search-trees|Search trees]] reach $O(\log n)$ for the dictionary operations by comparing keys and descending. A **hash table** abandons comparison entirely and **computes** where a key belongs, reaching $O(1)$ on average.

The mechanism is one step: turn the key into a number, its **hash code**, and turn that number into an index into an array.

![A hash table, keys passing through a hash function to produce indices into an array of buckets.](../../../assets/hash-tables/hash-table.png)

Two requirements make it work. There must be a way to tell whether two keys are the same, and a way to derive a number from a key. And the two must agree:

$$
a.\mathrm{equals}(b) \implies a.\mathrm{hashCode}() = b.\mathrm{hashCode}()
$$

Equal objects must hash equally, or a lookup will search the wrong bucket and fail to find something that is present. The converse does **not** hold: unequal objects may share a hash code, and that is a **collision**. Collisions are unavoidable, since there are more possible keys than array slots, so a hash table is defined as much by how it handles them as by how it hashes.

## Hash functions

Given a hash code, the index is usually just

$$
\text{index} = \text{hash code} \bmod \text{table length}
$$

What makes a good hash code is that it spreads keys **evenly** over the whole range, since clustering in the codes becomes clustering in the table.

For a value that already fits in $32$ bits, the value itself will do. For a $64$-bit value, folding the two halves together with XOR keeps the information from both:

```java
public int hashCode() {
    return (int)(value ^ (value >>> 32));
}
```

Strings need more care. Summing the characters is tempting and bad: it makes `AUS` and `USA` collide, along with every other anagram. Treating the characters as coefficients of a polynomial fixes it, because position now matters:

```java
public int hashCode() {
    int h = hash;                          // cached; strings are immutable
    if (h == 0 && value.length > 0) {
        for (int i = 0; i < value.length; i++) {
            h = 31 * h + value[i];
        }
        hash = h;
    }
    return h;
}
```

That is Java's actual `String.hashCode`. The multiplier $31$ is odd and prime, and $31h$ compiles to a shift and a subtract, so the mixing is nearly free.

### Powers of two

Java's `HashMap` always sizes its table to a power of two. That can waste up to half the allocated memory, and buys a cheaper index computation: where the table length is $2^k$, the modulo becomes a bitmask.

```java
public HashMap(int initialCapacity) {
    int capacity = 1;
    while (capacity < initialCapacity) capacity <<= 1;
    table = new Entry[capacity];
}

private int indexFor(int h) {
    return h & (table.length - 1);         // replaces (h & 0x7FFFFFFF) % length
}
```

The `& 0x7FFFFFFF` in the general form is not decoration. Java's `hashCode` may be negative, and `%` on a negative number yields a negative result, so the mask clears the sign bit before the modulo. The bitmask form needs no such guard, since it keeps only low bits.

## Collision resolution

### Separate chaining

Each slot holds a **[[linked-lists|linked list]]** of the entries that hashed there, and a collision simply appends.

![A hash table using separate chaining, colliding entries forming a linked list hanging off the shared bucket.](../../../assets/hash-tables/separate-chaining.png)

```java
public class HashMap<K, V> implements Map<K, V> {
    Node<K, V>[] table;

    static class Node<K, V> implements Map.Entry<K, V> {
        final K key;
        V value;
        Node<K, V> next;
    }
}
```

It is simple and the table can never fill up. It costs extra memory for the references, and that memory has to be dynamic.

The chance of collisions rises faster than intuition suggests. With a table of size $m$ and $n$ inserted keys, the probability that **no** two collide is

$$
\prod_{i=0}^{n-1} \frac{m-i}{m}
$$

each factor being the chance that the next key misses everything placed already. The probability of **at least one** collision is therefore

$$
1 - \prod_{i=0}^{n-1} \frac{m-i}{m}
$$

This is the birthday problem, and it grows alarmingly: collisions become likelier than not once $n$ reaches about $\sqrt{m}$.

:::warning The product is the probability of no collision
The two formulas are easy to swap. The product itself, being a product of factors below $1$, **falls** as keys are added, which is the behaviour of "still no collision" and the opposite of what a collision probability does. The collision probability is the complement, which is the second formula.
:::

### Open addressing

The alternative keeps everything in the array and, on a collision, **probes** for a free slot. No extra memory and no references, and the table can genuinely fill up.

**Linear probing** tries the next slot, wrapping at the end. After $k$ collisions the index is

$$
\text{index} = (x \bmod m + k) \bmod m
$$

```java
public void add(T elem) {
    int i = (elem.hashCode() & 0x7FFFFFFF) % size;
    while (array[i] != null) i = (i + 1) % size;
    array[i] = elem;
}
```

Its weakness is **clustering**. Runs of occupied slots form, and any key hashing anywhere into a run lands at its end and makes it longer, so clusters grow and attract more traffic in a feedback loop. For a cluster of size $k$ in a table of size $n$, the chance of hitting and extending it is about $\frac{k+2}{n}$.

**Double hashing** breaks the feedback by giving each key its own **step size**, from a second hash function:

$$
\text{index} = (x \bmod m + k \cdot \text{step}) \bmod m
$$

Two keys that collide initially now diverge, so they do not walk the same path and no cluster forms.

The step must be chosen carefully or the probe sequence fails to cover the table. A step of $0$ never moves, and a step sharing a factor with $m$ visits only a fraction of the slots before cycling. The condition is that the step be coprime with the table size:

$$
\gcd(\text{step}, m) = 1 \quad \text{and} \quad 0 < \text{step} < m
$$

Two arrangements make that automatic. With $m$ a power of two, any **odd** step is coprime with it:

```java
int step = 1 + 2 * ((elem.hashCode() & 0x7FFFFFFF) % (m / 2));
```

With $m$ **prime**, every step below $m$ is coprime with it:

```java
int step = 1 + (elem.hashCode() & 0x7FFFFFFF) % (m - 2);
```

### Removing under open addressing

Deletion cannot simply write `null`. A probe sequence stops at the first empty slot, so blanking a slot in the middle of a run cuts off everything probed past it, and keys still in the table become unfindable.

The fix is a **sentinel**, a marker meaning "occupied once, empty now". A search passes through it and keeps probing; an insertion may reuse it.

```java
public class HashTable<T> {
    private final Object[] arr;
    private static final Object SENTINEL = new Object();

    public void remove(Object o) {
        int i = (o.hashCode() & 0x7FFFFFFF) % arr.length;
        int probes = 0;
        while (arr[i] != null && !o.equals(arr[i]) && probes != arr.length) {
            i = (i + 1) % arr.length;
            probes++;
        }
        if (o.equals(arr[i])) arr[i] = SENTINEL;
    }
}
```

The `probes` counter is what stops the loop spinning forever on a table with no empty slot left.

## Load factor

The single number describing how full a table is:

$$
\lambda = \frac{\text{entries}}{\text{table size}}
$$

For **separate chaining** there is no upper limit, since chains stretch as far as needed, and $\lambda$ is the average chain length. A successful search walks about half a chain, so it costs $O(1 + \tfrac{\lambda}{2})$; an unsuccessful one walks the whole chain, at $O(1 + \lambda)$. Keeping $\lambda < 1$ keeps both near constant.

For **open addressing** $\lambda \leq 1$ is a hard ceiling, and performance degrades well before it: probe sequences lengthen sharply as the last slots fill. The usual thresholds are $\lambda < 0.75$ for linear probing and $\lambda < 0.9$ for double hashing.

When the threshold is crossed, the table is **rehashed**: a larger table is allocated and every entry reinserted. Reinserted, not copied, because the index depends on the table size and every key belongs somewhere new. Rehashing is $O(n)$ but happens rarely enough that the amortized cost per insertion stays constant.

### Probing faster

The modulo in the probe loop is a division, which is slow relative to everything else in the loop. Three ways around it:

```java
i = (i + step) & (size - 1);              // table size a power of two
i = i + step; if (i >= size) i -= size;   // detect the wrap manually
i = i - step; if (i < 0) i += size;       // probe backwards; comparing against 0 is cheapest
```

:::note An unverified figure from the source
The source also gives the probability of needing at least three probe steps, on a cluster of size $k$ in a table of size $n$, as $\frac{k-2}{n}$. That expression is negative for $k < 2$, so it cannot be a probability as written, and no derivation is given. It is recorded here as stated and has not been checked.
:::

When the buckets are machines rather than array slots, the modular mapping stops working, because the divisor changes whenever a machine joins or leaves. [[consistent-hashing]] is the replacement.
