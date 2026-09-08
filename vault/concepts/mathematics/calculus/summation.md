---
title: Summation
type: concept
created: 2026-08-28
updated: 2026-08-29
tags: [math]
status: draft
sources: ["src:8b090c2b35"]
---

# Summation

The **sum operator**, also called the sigma operator or summation, represents the addition of a [[sequences|sequence]] of objects. Numbers are the usual case, but anything that supports addition works.

When the terms are written out there is nothing to abbreviate:

$$
1 + 2 + 3 + 4 + 5 = 15
$$

Most sequences are instead given by a formula, and then the operator earns its place. It is written as a capital sigma $\sum$ carrying a lower and an upper bound. The lower bound is the starting index, the upper bound is the last index, and the index itself appears in the formula to stand for the current term:

$$
\sum_{i=1}^{n} i = 1 + 2 + 3 + \dots + n
$$

More generally, for a sequence whose $i$-th element is $a_i$:

$$
\sum_{i=1}^{n} a_i = a_1 + a_2 + a_3 + \dots + a_n
$$

Because a sequence is a [[functions|function]] on the naturals, the same notation sums a function evaluated at each index. Read as code, the operator is a loop: the bounds are its range and the formula is its body.

```java
int sum = 0;
for (int i = 1; i <= n; i++) {
    sum += f(i);
}
```

Either bound may be dropped when context supplies it. A missing lower bound is read as $1$, and a missing upper bound as infinity or as the length $n$ of the sequence. The index can also be described rather than counted, as in $\sum_{0 \leq i \leq 5} i$, or run over a [[sets|set]], as in $\sum_{s \in S} s$.

Summing an infinite sequence gives a [[series]], which needs the notion of convergence before it means anything.

:::example
- $\sum_{i=1}^{5} i = 1 + 2 + 3 + 4 + 5 = 15$
- $\sum_{i=1}^{5} i^2 = 1 + 4 + 9 + 16 + 25 = 55$
- $\sum_{i=1}^{5} a_i = a_1 + a_2 + a_3 + a_4 + a_5$
:::

## What the ellipsis stands for

The right-hand sides above, $1 + 2 + 3 + \dots + n$ and $a_1 + a_2 + \dots + a_n$, are not definitions. Addition is a **binary** operation, taking exactly two arguments, and there is no operation in arithmetic that adds $n$ things at once. The ellipsis is an instruction to keep applying the binary one, in the same informal way it [[sequences#enumeration|continues a list of terms]].

What makes the notation precise is a definition by recursion on the upper bound:

$$
\sum_{i=1}^{0} a_i = 0,
\qquad\qquad
\sum_{i=1}^{n+1} a_i = \left(\sum_{i=1}^{n} a_i\right) + a_{n+1}
$$

Every sum of $n$ terms is then produced by $n$ applications of ordinary addition and nothing else, and [[mathematical-induction|induction]] is what turns those two lines into a definition for every $n$ at once.

Two things follow that are otherwise stated as conventions.

The **empty sum** is $0$ because that is the base case, not because an exception was declared for it. The **single-element sum** is then forced rather than assumed:

$$
\sum_{i=1}^{1} a_i = \sum_{i=1}^{0} a_i + a_1 = 0 + a_1 = a_1
$$

The recursion also brackets in one particular way, from the left, and the ellipsis form hides that choice. Associativity is what makes hiding it harmless, since every other bracketing of the same terms gives the same value. Without associativity the notation would be ambiguous rather than merely informal.

The recursion reaches every finite $n$ and no infinite bound, however far it is iterated. That is exactly why $\sum_{n=1}^{\infty} a_n$ is not covered by anything on this page: it is not a longer sum of the same kind but a different object, defined as a limit of these finite ones on [[convergent-series]].

## Nested sums

Sums nest, which is how multi-dimensional collections are added up. Summing over two indices reaches every pair:

$$
\sum_{i=1}^{n} \sum_{j=1}^{m} a_{i,j} = a_{1,1} + a_{1,2} + \dots + a_{n,m}
$$

As with nested loops, the inner sum runs to completion for every value of the outer index.

```java
int sum = 0;
for (int i = 1; i <= n; i++) {
    for (int j = 1; j <= m; j++) {
        sum += f(i, j);
    }
}
```

:::example
- $\sum_{i=1}^{2} \sum_{j=1}^{2} i \cdot j = 1 \cdot 1 + 1 \cdot 2 + 2 \cdot 1 + 2 \cdot 2 = 1 + 2 + 2 + 4 = 9$
- $\sum_{i=1}^{2} \sum_{j=1}^{2} (i + j) = (1+1) + (1+2) + (2+1) + (2+2) = 2 + 3 + 3 + 4 = 12$
:::

## Properties

Every property of the sum operator is inherited from the arithmetic underneath it, so each line below is a rule about addition and multiplication dressed in sigma notation:

$$
\begin{align*}
\sum_{i=l}^{u} C \cdot f(i) &= C \cdot \sum_{i=l}^{u} f(i) & \text{distributivity of multiplication} \\
\sum_{i=l}^{u} \big(f(i) + g(i)\big) &= \sum_{i=l}^{u} f(i) + \sum_{i=l}^{u} g(i) & \text{commutativity of addition} \\
\sum_{i=l}^{u} f(i) &= \sum_{i=l+k}^{u+k} f(i-k) & \text{shifting the index} \\
\sum_{i=l}^{u} f(i) &= \sum_{i=l}^{m} f(i) + \sum_{i=m+1}^{u} f(i) & \text{splitting the sum} \\
\sum_{i=l}^{u} f(i) &= \sum_{i=l}^{u} f(u+l-i) & \text{reversing the order} \\
\sum_{i=k_0}^{k_1} \sum_{j=l_0}^{l_1} f(i,j) &= \sum_{j=l_0}^{l_1} \sum_{i=k_0}^{k_1} f(i,j) & \text{commutativity of addition}
\end{align*}
$$

The first two are what make a sum linear, and they are used constantly. Shifting and reversing are the manipulations that turn one sum into another one already known.

Splitting holds at the edges as well as in the middle, and that is the empty sum earning its base case. Taking $m = l - 1$ leaves $\sum_{i=l}^{l-1} f(i)$ on the left of the split, which is empty and therefore $0$, so the identity reduces to $\sum_{i=l}^{u} f(i)$ rather than needing $l \leq m < u$ imposed as a side condition.

Swapping the order of a finite double sum is free, and stays free only while the sum is finite: the same exchange for infinite sums needs a convergence hypothesis, which is the content of Fubini's theorem on [[double-series]].

## Finding closed forms

A closed form replaces the loop with a formula, so the sum can be evaluated in one step rather than $n$ of them:

$$
\sum_{i=1}^{n} i = 1 + 2 + 3 + \dots + n = \frac{n(n+1)}{2}
$$

$$
\sum_{i=1}^{n} i^2 = 1^2 + 2^2 + 3^2 + \dots + n^2 = \frac{n(n+1)(2n+1)}{6}
$$

$$
\sum_{i=1}^{n} 2^i = 2 + 4 + 8 + \dots + 2^n = 2^{n+1} - 2
$$

Starting at $0$ instead of $1$ adds the term $2^0 = 1$, giving $2^{n+1} - 1$.

The general geometric sum covers the last case and every other constant ratio:

$$
\sum_{k=0}^{n} ar^k = a + ar + ar^2 + \dots + ar^n =
\begin{cases}
a(n+1) & \text{if } r = 1 \\[4pt]
\dfrac{a(r^{n+1} - 1)}{r - 1} & \text{if } r \neq 1
\end{cases}
$$

The split into two cases is forced by the denominator, which vanishes at $r = 1$. At that ratio every term is $a$ and the sum is just $a$ counted $n+1$ times.

These closed forms are where a sum stops being a loop and starts being an object that can be compared, bounded, or taken to a limit, which is what the [[convergent-series|convergence tests]] rely on.
