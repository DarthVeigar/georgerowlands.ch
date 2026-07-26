---
title: Factorial
type: concept
created: 2026-07-03
updated: 2026-07-26
tags: [math]
status: draft
sources: ["src:0cead778c7"]
---

# Factorial

The **factorial** of a non-negative integer $n$, written $n!$, is the product of all positive integers up to and including $n$. It counts the number of ways to arrange $n$ distinct objects in order, which is why it is the backbone of [[combinatorics]] and the [[binomial-coefficient]]. For $n \geq 1$,

$$
n! = n \cdot (n-1) \cdot (n-2) \cdots 2 \cdot 1 = \prod_{x=1}^{n} x
$$

Two base cases anchor the definition: $1! = 1$ and, by convention, $0! = 1$.

The definition is naturally **recursive**: peeling off the largest factor leaves a smaller factorial,

$$
n! = n \cdot (n-1)!
$$

This one line is the engine behind most factorial identities, and it is also what forces the value of $0!$.

:::example
| $n$ | $n!$ |
| --- | --- |
| $0$ | $1$ |
| $1$ | $1$ |
| $2$ | $2 \cdot 1 = 2$ |
| $3$ | $3 \cdot 2 \cdot 1 = 6$ |
| $4$ | $4 \cdot 3 \cdot 2 \cdot 1 = 24$ |
| $5$ | $5 \cdot 4 \cdot 3 \cdot 2 \cdot 1 = 120$ |

Each row is the row above times its own $n$, exactly the recurrence $n! = n \cdot (n-1)!$ at work. The growth is explosive: $10! = 3{,}628{,}800$ already.
:::

## Why 0! = 1

Setting $0! = 1$ is not an arbitrary patch, it is the only value that keeps the recurrence consistent, and it is what the counting interpretation demands.

:::proof Why $0! = 1$
Apply the recurrence $n! = n \cdot (n-1)!$ at $n = 1$:

$$
1! = 1 \cdot 0!
$$

Since $1! = 1$, this forces $0! = 1$. Any other value breaks the chain: if $0!$ were $0$, then $1!$ would be $0$, and the recurrence would drag every larger factorial to $0$ as well.

The combinatorial reading agrees. There is exactly **one** way to arrange zero objects, the empty arrangement, so counting arrangements ($n!$) must give $1$ at $n = 0$. Equivalently, $0!$ is an empty product, and an empty product is defined to be $1$ (the multiplicative identity), just as an empty sum is $0$.
:::

## Asymptotics

The product form is exact but useless at scale: $n!$ is expensive to compute, impossible to compare against another factorial without computing both, and not something you can differentiate or cancel. [[stirlings-approximation|Stirling's approximation]] replaces it with a smooth closed form,

$$
n! \approx \sqrt{2\pi n}\left(\frac{n}{e}\right)^n
$$

whose relative error is already under $1\%$ by $n = 10$. That page derives the shape from a Riemann sum and explains where the odd-looking $\sqrt{2\pi}$ comes from.
