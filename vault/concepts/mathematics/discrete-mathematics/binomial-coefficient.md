---
title: Binomial Coefficient
type: concept
created: 2026-07-03
updated: 2026-12-30
tags: [math, probability]
status: draft
sources: ["src:f1c19b0adb"]
---

# Binomial coefficient

The **binomial coefficient** counts how many ways you can choose $k$ objects from $n$ distinct objects when order does not matter. It shows up all over mathematics, especially in [[combinatorics]] and probability. Written $\binom{n}{k}$ and read "$n$ choose $k$", it is defined from the [[factorial]] as

$$
\binom{n}{k} = \frac{n!}{k!\,(n-k)!}
$$

for non-negative integers with $0 \leq k \leq n$. This page collects its boundary values, its symmetry, and the three places it appears most: counting subsets, expanding powers of a sum, and Pascal's triangle.

## Boundary values and symmetry

Choosing none or all of the objects can be done in exactly one way, and the formula agrees. With $0! = 1$,

$$
\binom{n}{0} = \frac{n!}{0!\,n!} = 1 \qquad \binom{n}{n} = \frac{n!}{n!\,0!} = 1
$$

There is also a **symmetry**: choosing which $k$ objects to keep is the same as choosing which $n-k$ to leave out, so

$$
\binom{n}{k} = \binom{n}{n-k}
$$

When computing by hand it pays to cancel the larger factorial first rather than expanding everything, and to use the symmetry to make $k$ small.

:::example
$$
\begin{align*}
\binom{5}{2} &= \frac{5!}{2!\,3!} = \frac{5 \cdot 4}{2 \cdot 1} = 10 \\
\binom{12}{5} &= \frac{12!}{5!\,7!} = 792 \\
\binom{7}{1} &= \frac{7!}{1!\,6!} = 7
\end{align*}
$$

The $\binom{5}{2}$ line shows the cancellation: the $3!$ in the denominator kills all but the top two factors of $5!$, leaving $\tfrac{5 \cdot 4}{2 \cdot 1}$.
:::

## Counting subsets

The binomial coefficient is the number of $k$-element **subsets** of an $n$-element set: pick $k$ objects with no replacement and without regard to order. This is exactly the "combinations without repetition" count derived in [[combinatorics]], and it is why calculators label the key **nCr** ("$n$ choose $r$"). Reading $\binom{n}{k}$ as "the number of size-$k$ selections" is usually more useful than the factorial formula itself.

:::theorem Vandermonde's identity
Splitting a selection across two groups gives **Vandermonde's identity**:

$$
\sum_{i=0}^{k} \binom{m}{i}\binom{n}{k-i} = \binom{m+n}{k}
$$
:::

:::proof
Read the right side as choosing $k$ people from a room of $m$ women and $n$ men. Every such choice takes some $i$ of the women and the remaining $k-i$ of the men, and summing over all possible $i$ counts each selection exactly once, which is the left side.
:::

## The binomial theorem

The coefficients also appear when expanding a power of a sum, a **binomial term** $(x+y)^n$ for $n \in \mathbb{N}$. The **binomial theorem** states

$$
(x + y)^n = \sum_{k=0}^{n} \binom{n}{k} x^{n-k} y^{k}
$$

The reason is the counting reading again: expanding the product $(x+y)(x+y)\cdots(x+y)$ means picking either $x$ or $y$ from each of the $n$ factors, and the number of ways to pick $y$ exactly $k$ times (and $x$ the rest) is $\binom{n}{k}$, which becomes the coefficient of $x^{n-k}y^{k}$.

:::example
$$
\begin{align*}
(x+y)^3 &= \binom{3}{0}x^3 + \binom{3}{1}x^2 y + \binom{3}{2}x y^2 + \binom{3}{3}y^3 \\
&= x^3 + 3x^2 y + 3x y^2 + y^3
\end{align*}
$$

The coefficients $1, 3, 3, 1$ are row $n = 3$ of Pascal's triangle below.
:::

## Pascal's triangle

**Pascal's triangle** lays the binomial coefficients out in a grid where row $n$ and position $k$ hold $\binom{n}{k}$. It turns the factorial formula into pure addition.

![Pascal's triangle: the binomial coefficients on the left, their computed values on the right.|560](../../../assets/binomial-coefficient/pascals-triangle.png)

Building it is simple. Every element on the outer edge is $1$ (those are the $\binom{n}{0}$ and $\binom{n}{n}$ boundary values), and every interior entry is the sum of the two entries directly above it.

![Each interior entry is the sum of the two above it, and the edges are all 1.|240](../../../assets/binomial-coefficient/pascals-triangle-animated.gif)

That "sum of the two above" rule is a genuine identity, **Pascal's rule**:

$$
\binom{n+1}{k+1} = \binom{n}{k} + \binom{n}{k+1}
$$

It has a clean counting proof: to choose $k+1$ objects from $n+1$, look at whether one marked object is in your selection. If it is, choose the remaining $k$ from the other $n$ ($\binom{n}{k}$ ways). If it is not, choose all $k+1$ from the other $n$ ($\binom{n}{k+1}$ ways). Those cases are exclusive and exhaustive, so they add.

:::example Pascal's rule on the triangle
Take the middle entry of row $n = 2$, which is $\binom{2}{1}$, and check it against the two entries above it:

$$
\begin{align*}
\binom{2}{1} &= \binom{1}{0} + \binom{1}{1} \\
\frac{2!}{1!\,1!} &= \frac{1!}{0!\,1!} + \frac{1!}{1!\,0!} \\
2 &= 1 + 1
\end{align*}
$$
:::
