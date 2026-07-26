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

## Stirling's approximation

Factorials are expensive to compute and hard to compare for large $n$. **Stirling's approximation** gives a smooth, closed-form estimate:

$$
n! \approx \sqrt{2\pi n}\left(\frac{n}{e}\right)^n
$$

The relative error shrinks as $n$ grows (already under $1\%$ by $n = 10$), which makes it the standard tool for the asymptotics of counting problems and probabilities. Its best-known use is exactly that: replacing the three factorials in a binomial coefficient by this formula is the first step of the [[central-limit-theorem|de Moivre-Laplace theorem]]. Stirling has the name, but de Moivre found an early form of the approximation first, while working on that very problem.

:::note Where the formula comes from
The factorial extends from integers to a continuous function, the **gamma function**, via the integral

$$
n! = \Gamma(n+1) = \int_{0}^{\infty} t^{n} e^{-t}\, dt
$$

Writing the integrand as $e^{\,n\ln t - t}$, the exponent peaks sharply at $t = n$. Approximating the peak by a Gaussian (Laplace's method) and integrating that Gaussian is exactly where the $\sqrt{2\pi n}$ and the $(n/e)^n$ fall out. So Stirling is a calculus statement: it is the leading term of the gamma integral evaluated around its maximum.
:::
