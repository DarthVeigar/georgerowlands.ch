---
title: Bloom Filters
type: concept
created: 2026-09-11
updated: 2026-09-11
tags: [theory, probability, math]
status: draft
sources: ["src:80c3c9be36"]
---

# Bloom Filters

> Given a set $S$ and a [[data-streams|stream]] of elements, decide for each arrival whether it belongs to $S$.

A spam filter checking senders against a blocklist is the standard example; so is a crawler checking whether a URL has been fetched, or a deduplication pass checking whether a document has been seen.

A [[hash-tables|hash table]] answers this exactly, and needs enough memory to hold $S$. The whole difficulty is that $S$ does not fit.

## A bit array

The first idea keeps the hash table's indexing and throws away its contents. Allocate a bit array $B$ of $n$ bits, all $0$. For each $s \in S$, set

$$
B[h(s)] = 1
$$

To test an element $e$, check whether $B[h(e)] = 1$.

This is dramatically smaller than a hash table, because it stores one bit per slot instead of a key and a value. What it gives up is precision, and the asymmetry of that loss is the entire point:

- if $B[h(e)] = 0$, then $e$ was definitely never inserted, because inserting it would have set that bit. **No false negatives.**
- if $B[h(e)] = 1$, then $e$ may be in $S$, or some other element may have collided onto the same bit. **False positives are possible.**

The structure is therefore one-sided: a negative answer is certain, a positive answer is a maybe.

## Adding hash functions

A single hash function collides often, and the fix is $k$ **independent** hash functions $h_1, \ldots, h_k$ over one shared bit array.

To insert $s$, set $B[h_i(s)] = 1$ for every $i$. To test $e$, check all $k$ positions: if **any** is $0$, then $e \notin S$ with certainty; only if all $k$ are $1$ is $e$ reported as present.

That is a **Bloom filter**. The array is shared, not one per hash function, which is easy to misread: $k$ functions write into the same $n$ bits.

Requiring $k$ simultaneous collisions rather than one is what suppresses the error. The bits are cheap, and demanding agreement from several of them is what makes a false positive unlikely.

:::warning A Bloom filter has no false negatives, and never did
The source describes the filter as reducing the **false negative** rate, and marks both its open questions as asking for the probability of a false negative. That probability is zero, by construction, and the source's own next sentence says so: if any of the $k$ bits is $0$ then the element is certainly absent.

The quantity the extra hash functions reduce is the **false positive** rate. The distinction is not a quibble: it is the only reason the structure is usable. A Bloom filter is always deployed as a cheap **pre-filter**, where a negative is trusted outright and a positive is passed to an exact but expensive check. That division of labour only works because negatives are certain.
:::

## Sizing it

With $m$ elements inserted into $n$ bits using $k$ hash functions, a given bit stays $0$ only if all $km$ insertions missed it:

$$
\Pr[\text{bit is } 0] = \left(1 - \frac{1}{n}\right)^{km} \approx e^{-km/n}
$$

A false positive needs all $k$ of a query's bits to be set, so

$$
\Pr[\text{false positive}] \approx \left(1 - e^{-km/n}\right)^{k}
$$

That expression is not monotone in $k$, which is the interesting part. Too few hash functions and each test is easy to pass by accident; too many and the array saturates, since every insertion sets $k$ bits. The optimum sits between, at

$$
k = \frac{n}{m}\ln 2
$$

which fills almost exactly half the array with $1$s. A useful consequence for sizing: about $10$ bits per element gives a false positive rate near $1\%$, and each extra bit per element cuts it by roughly a further factor.

:::note Written here, not in the source
The source poses the false positive analysis and how to choose $k$ as open questions and does not answer them. The derivation above is added because the structure cannot be sized without it. The source's own questions remain worth going through together, since they ask for the same thing from first principles.
:::

One property is worth knowing before deploying one: **elements cannot be removed**. Clearing a bit would clear it for every element that shares it, reintroducing false negatives and destroying the one guarantee the structure offers. Deletion needs a counting Bloom filter, which stores a small counter per slot instead of a bit, at several times the space.
