---
title: Sequences of Functions
type: concept
created: 2026-08-28
updated: 2026-08-28
tags: [math, theory]
status: draft
sources: ["src:baba0dabb6"]
---

# Sequences of Functions

A [[sequences|sequence]] maps each natural number to a number:

$$
a: \mathbb{N} \to \mathbb{R}, \qquad n \mapsto a(n) = a_n
$$

Nothing stops the target from being a set of functions. A **sequence of functions** maps each index to a whole function:

$$
a: \mathbb{N} \to \mathbb{R}^D, \qquad n \mapsto f_n: D \to \mathbb{R}
$$

where $\mathbb{R}^D$ is the set of [[real-functions|all functions]] from $D$ to $\mathbb{R}$. Each index gives a different function, not a different value.

Fixing a point $x \in D$ and evaluating every function there recovers an ordinary sequence of numbers,

$$
(f_n(x))_{n \geq 1}
$$

so a sequence of functions carries a whole family of numerical sequences, one per point of the domain. That double indexing, by $n$ and by $x$, is where the subtlety of this page comes from.

:::example
$$
f_n: [0,1] \to \mathbb{R}, \qquad x \mapsto x^n
$$

As a list of functions this is

$$
(f_n)_{n \geq 1} = (x,\ x^2,\ x^3,\ \dots)
$$

and fixing a point turns it into numbers. At $x = \frac12$:

$$
\left(f_n\left(\tfrac{1}{2}\right)\right)_{n \geq 1} = \left(\tfrac{1}{2}, \tfrac{1}{4}, \tfrac{1}{8}, \dots\right)
$$

and at $x = 1$:

$$
(f_n(1))_{n \geq 1} = (1, 1, 1, \dots)
$$

The same sequence of functions produces a null sequence at one point and a constant sequence at another.
:::

## Pointwise convergence

If $(f_n(x))$ converges for every $x \in D$, collecting the limits defines a new function:

$$
f(x) = \lim_{n \to \infty} f_n(x)
$$

$(f_n)$ **converges pointwise** to $f$ on $D$ when this holds at every point. Spelled out, for every $x \in D$ and every $\varepsilon > 0$ there is an $N = N(x, \varepsilon)$ such that for all $n \geq N$:

$$
|f_n(x) - f(x)| < \varepsilon
$$

The index $N$ may depend on the point as well as on the tolerance, which is the whole character of pointwise convergence. Each point converges at its own rate, and no rate is shared.

:::example A discontinuous limit of continuous functions
Take $f_n(x) = x^n$ on $[0,1]$ again.

- at $x = 0$: every term is $0$,
- at $x \in (0,1)$: $x^n \to 0$, a [[monotone-convergence#geometric-sequences|geometric sequence]] with ratio below one,
- at $x = 1$: every term is $1$.

So the pointwise limit function is

$$
f(x) = \begin{cases} 0 & x \in [0,1) \\ 1 & x = 1 \end{cases}
$$

Every $f_n$ is a polynomial and so [[continuous-functions|continuous]] everywhere, and the limit is discontinuous at $x = 1$. **Pointwise convergence does not preserve continuity.**

The mechanism is visible in the rates. Near $x = 1$ the convergence to $0$ is arbitrarily slow: at $x = 0.99$ it takes hundreds of terms to get small, at $x = 0.9999$ tens of thousands. Continuity is lost in the gap between those rates, because no single $N$ serves the whole interval.
:::

## Uniform convergence

Removing the dependence of $N$ on $x$ gives a stronger notion. $(f_n)$ **converges uniformly** to $f$ on $D$ when for every $\varepsilon > 0$ there is an $N = N(\varepsilon)$ such that for all $n \geq N$ and **all** $x \in D$:

$$
|f_n(x) - f(x)| < \varepsilon
$$

The formulas differ only in the order of the quantifiers, and that reordering is the entire content:

- **pointwise**: $\forall x \in D,\ \forall \varepsilon > 0,\ \exists N = N(x,\varepsilon),\ \forall n \geq N$
- **uniform**: $\forall \varepsilon > 0,\ \exists N = N(\varepsilon),\ \forall n \geq N,\ \forall x \in D$

Pulling $\exists N$ out in front of $\forall x$ forces one index to work for the whole domain at once. Uniform convergence is a single global deadline after which every point is close, where pointwise convergence lets each point have its own deadline.

$$
\text{uniform convergence} \implies \text{pointwise convergence}
$$

and the implication does not reverse, as $x^n$ shows.

An equivalent formulation replaces the quantifier over $x$ with a supremum, which is often the practical test:

$$
\lim_{n \to \infty} \ \sup_{x \in D} |f_n(x) - f(x)| = 0
$$

The worst error anywhere on the domain, not the error at a chosen point, is what must vanish.

There is also a Cauchy criterion, which decides uniform convergence without knowing the limit. $(f_n)$ converges uniformly on $D$ if and only if for every $\varepsilon > 0$ there is an $N$ with

$$
|f_n(x) - f_m(x)| < \varepsilon \qquad \text{for all } m, n \geq N \text{ and all } x \in D
$$

This is the [[cauchy-sequences|Cauchy criterion]] with the bound required to hold uniformly over the domain.

:::example Why $x^n$ fails to converge uniformly
Suppose the convergence were uniform and take $\varepsilon = \frac12$. There would be an $N$ with $|x^n - f(x)| < \frac12$ for all $n \geq N$ and all $x \in [0,1]$.

Fix any such $n$ and look near $x = 1$. Since $f(x) = 0$ for $x < 1$, the error there is just $x^n$, and $x^n$ can be pushed as close to $1$ as desired by taking $x$ close enough to $1$. Concretely, for any $\varepsilon < 1$ choose

$$
x = \left(1 - \frac{\varepsilon}{2}\right)^{1/n}
$$

which lies in $(0,1)$, and then

$$
|x^n - f(x)| = x^n = 1 - \frac{\varepsilon}{2}
$$

which is not below $\varepsilon$ for small $\varepsilon$. Whatever $n$ is chosen, a point defeating it exists. In supremum terms,

$$
\sup_{x \in [0,1]} |f_n(x) - f(x)| = 1 \qquad \text{for every } n
$$

so the worst-case error never shrinks at all, even though the error at each fixed point does.
:::

## Uniform convergence preserves continuity

If every $f_n$ is continuous and $(f_n) \to f$ uniformly, then $f$ is continuous.

This is the payoff, and the reason uniform convergence is defined. The $x^n$ example is the contrapositive in action: its limit is discontinuous, so the convergence cannot have been uniform, which the calculation above confirms independently.

The reason is that a single $N$ serving the whole domain lets the error be split three ways. The distance from $f(x)$ to $f(x_0)$ can be routed through $f_n$, using uniformity at both endpoints and continuity of the single function $f_n$ in the middle, with each piece under $\frac{\varepsilon}{3}$. Pointwise convergence cannot do this, because the $N$ that works at $x_0$ need not work at the nearby $x$.

:::example Uniform convergence with a shrinking offset
$$
f_n: \mathbb{R} \to \mathbb{R}, \qquad x \mapsto x + \frac{1}{n}
$$

At every point the offset vanishes, so the pointwise limit is $f(x) = x$.

The convergence is also uniform, and the supremum test shows it in one line because the error does not depend on $x$ at all:

$$
\sup_{x \in \mathbb{R}} |f_n(x) - x| = \sup_{x \in \mathbb{R}} \left|x + \frac{1}{n} - x\right| = \frac{1}{n} \longrightarrow 0
$$

Each $f_n$ is continuous, the convergence is uniform, and the limit $f(x) = x$ is continuous, as the theorem requires. The contrast with $x^n$ is exactly that the error here is the same everywhere, so one $N$ covers the whole real line.
:::
