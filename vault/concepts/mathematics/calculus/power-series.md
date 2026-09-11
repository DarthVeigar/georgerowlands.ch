---
title: Power Series
type: concept
created: 2026-08-28
updated: 2026-08-28
tags: [math, theory]
status: draft
sources: ["src:4d2a408523"]
---

# Power Series

A **power series** carries a variable rather than fixed terms, which turns a [[convergent-series|series]] into a function. For $z \in \mathbb{C}$ or $z \in \mathbb{R}$:

$$
\sum_{n=0}^{\infty} c_n z^n = c_0 + c_1 z + c_2 z^2 + c_3 z^3 + \dots = p(z)
$$

with coefficients $c_n$ in $\mathbb{C}$ or $\mathbb{R}$. Read this way a power series is a polynomial of infinite degree, and that is close to how it behaves inside its region of convergence.

Two series already met are power series in disguise. The [[convergence-tests#exponential-series|exponential series]] has $c_n = \frac{1}{n!}$, and the geometric series $\sum_{n=0}^{\infty} z^n$ has every $c_n = 1$.

## Radius of convergence

A power series converges on a disc around the origin, or an interval in the real case. The **radius of convergence**, written $r$, is the size of that region:

$$
|z| < r \implies \text{converges}
\qquad\qquad
|z| > r \implies \text{diverges}
$$

Nothing is claimed at $|z| = r$. The boundary has to be examined separately for each series, and the answer there can differ from point to point.

The radius is determined by the coefficients alone, through the [[convergence-tests#root-test|root test]]:

$$
r = \begin{cases}
0 & \text{if } \left\{|c_n|^{\frac{1}{n}} : n \in \mathbb{N}\right\} \text{ is unbounded} \\[6pt]
\infty & \text{if } \limsup_{n \to \infty} |c_n|^{\frac{1}{n}} = 0 \\[6pt]
\dfrac{1}{\limsup_{n \to \infty} |c_n|^{\frac{1}{n}}} & \text{otherwise}
\end{cases}
$$

The two edge cases are the extremes. Unbounded roots mean the series converges nowhere except at $z = 0$, and roots tending to zero mean it converges everywhere, which is the case of the exponential series.

:::proof
Apply the root test to the terms $a_n = c_n z^n$ and pull the constant $|z|$ out of the root:

$$
\begin{align*}
\limsup_{n \to \infty} |a_n|^{\frac{1}{n}} &= \limsup_{n \to \infty} |c_n z^n|^{\frac{1}{n}} \\
&= \limsup_{n \to \infty} |c_n|^{\frac{1}{n}} |z| \\
&= |z| \cdot \limsup_{n \to \infty} |c_n|^{\frac{1}{n}}
\end{align*}
$$

The root test gives absolute convergence when this is below $1$, which rearranges to

$$
|z| < \frac{1}{\limsup_{n \to \infty} |c_n|^{\frac{1}{n}}}
$$

and divergence when it exceeds $1$, that is when $|z|$ exceeds the same quantity. So that quantity is exactly the radius $r$.
:::

:::example Reading a radius off the coefficients
$$
\sum_{n=1}^{\infty} \left(\frac{5n + 2n^3}{2n + 6n^3}\right)^n
$$

The coefficients are $c_n = \left(\frac{5n+2n^3}{2n+6n^3}\right)^n$, and the $n$-th root undoes the outer power, leaving a rational function whose limit is the ratio of leading coefficients:

$$
\limsup_{n \to \infty} |c_n|^{\frac{1}{n}} = \limsup_{n \to \infty} \frac{5n + 2n^3}{2n + 6n^3} = \frac{2}{6} = \frac{1}{3}
$$

It is the $n$-th roots that tend to $\frac13$ here, not the coefficients themselves, which tend to $0$. The radius is

$$
r = \frac{1}{\frac{1}{3}} = 3
$$

so the series converges for $|z| < 3$ and diverges for $|z| > 3$. Evaluated at $z = 1$, which is what the series above literally is, the point sits well inside the disc, so it converges.
:::

## Differentiating term by term

Convergence of a sequence of functions does not by itself preserve much. As [[sequences-of-functions]] shows, a pointwise limit of differentiable functions need not be differentiable at all, and uniform convergence buys continuity but still not differentiability: for that the **derivatives** have to converge uniformly too.

Power series are the happy exception, and this is the main reason they are worth singling out. If

$$
f(x) = \sum_{n=0}^{\infty} c_n (x - x_0)^n
$$

has radius of convergence $r > 0$, then on the open interval $(x_0 - r,\, x_0 + r)$:

- $f$ is continuous and **infinitely differentiable**, so $f \in C^\infty$;
- the series may be differentiated **term by term**, and the result has the same radius of convergence;
- convergence is uniform on every closed interval strictly inside $(x_0 - r,\, x_0 + r)$, which is what licenses term-by-term integration as well.

The $k$th derivative is

$$
f^{(k)}(x) = \sum_{n=k}^{\infty} c_n \frac{n!}{(n-k)!}(x - x_0)^{n-k}
$$

:::proof The coefficients are the derivatives
Differentiating term by term once and twice,

$$
f'(x) = \sum_{n=1}^{\infty} n\, c_n (x-x_0)^{n-1}, \qquad f''(x) = \sum_{n=2}^{\infty} n(n-1)\, c_n (x-x_0)^{n-2}
$$

and in general each differentiation drops the lowest surviving term and multiplies by the falling factorial, giving the $k$th derivative above.

Now set $x = x_0$. Every factor $(x - x_0)^{n-k}$ vanishes except when $n = k$, where it is $(x-x_0)^0 = 1$, so exactly one term survives:

$$
f^{(k)}(x_0) = c_k \cdot k! \quad \implies \quad c_k = \frac{f^{(k)}(x_0)}{k!}
$$
:::

So a power series is **its own** [[taylor-series|Taylor series]] about its centre: the coefficients are forced, and two power series about the same point that agree as functions agree coefficient by coefficient.

:::example The exponential series differentiates to itself
For $f(x) = e^x = \sum_{n=0}^{\infty} \frac{x^n}{n!}$,

$$
f'(x) = \sum_{n=1}^{\infty} \frac{n x^{n-1}}{n!} = \sum_{n=1}^{\infty} \frac{x^{n-1}}{(n-1)!}
$$

and re-indexing with $m = n - 1$,

$$
f'(x) = \sum_{m=0}^{\infty} \frac{x^m}{m!} = f(x)
$$

The defining property of the exponential falls out of the series with no work, which is one argument for taking the series as the definition.
:::

:::example The geometric series
For $|x| < 1$, $f(x) = \sum_{n=0}^{\infty} x^n = \frac{1}{1-x}$, whose derivative is $\frac{1}{(1-x)^2}$.

Differentiating term by term instead,

$$
f'(x) = \sum_{n=1}^{\infty} n x^{n-1} = \sum_{k=0}^{\infty} (k+1)x^{k}
$$

and the two agree throughout the radius of convergence, which is the expansion of $\frac{1}{(1-x)^2}$.
:::

## The Riemann zeta function

The **Riemann zeta function** is defined for $s > 0$ by

$$
\zeta(s) = \sum_{n=1}^{\infty} \frac{1}{n^s} = 1 + \frac{1}{2^s} + \frac{1}{3^s} + \frac{1}{4^s} + \dots
$$

The variable sits in the exponent of the index rather than being raised to it, so this is a Dirichlet series and not a power series. It is worth working through anyway, because the standard tests all fail on it and the comparison argument that succeeds is instructive.

The ratio test gives nothing:

$$
\left|\frac{a_{n+1}}{a_n}\right| = \left(\frac{n}{n+1}\right)^s = \left(1 - \frac{1}{n+1}\right)^s \longrightarrow 1
$$

The root test gives nothing either, since $\sqrt[n]{n} \to 1$:

$$
\sqrt[n]{|a_n|} = \left(\frac{1}{n^{\frac{1}{n}}}\right)^{s} \longrightarrow 1
$$

Both are inconclusive for every $s$ at once, which is a strong hint that the answer depends on $s$ in a way neither test can see.

Comparison does see it. For $s = 1$ this is the harmonic series, and grouping terms in blocks of doubling length gives a divergent lower bound:

$$
\begin{align*}
&1 + \frac{1}{2} + \frac{1}{3} + \frac{1}{4} + \frac{1}{5} + \frac{1}{6} + \frac{1}{7} + \frac{1}{8} + \dots \\
&\geq 1 + \frac{1}{2} + \frac{1}{4} + \frac{1}{4} + \frac{1}{8} + \frac{1}{8} + \frac{1}{8} + \frac{1}{8} + \dots \\
&= 1 + \frac{1}{2} + \frac{1}{2} + \frac{1}{2} + \dots
\end{align*}
$$

Each block is replaced by copies of its smallest member, and each block then contributes $\frac12$. Infinitely many halves add to infinity, so the series diverges.

For $s > 1$ the same blocking runs the other way, replacing each block by copies of its largest member:

$$
\begin{align*}
&1 + \frac{1}{2^s} + \frac{1}{3^s} + \frac{1}{4^s} + \frac{1}{5^s} + \frac{1}{6^s} + \frac{1}{7^s} + \dots \\
&\leq 1 + \frac{1}{2^s} + \frac{1}{2^s} + \frac{1}{4^s} + \frac{1}{4^s} + \frac{1}{4^s} + \frac{1}{4^s} + \dots \\
&= 1 + \frac{2}{2^s} + \frac{2^2}{2^{2s}} + \frac{2^3}{2^{3s}} + \dots \\
&= 1 + \frac{1}{2^{s-1}} + \left(\frac{1}{2^{s-1}}\right)^2 + \left(\frac{1}{2^{s-1}}\right)^3 + \dots \\
&= \sum_{n=0}^{\infty} \left(\frac{1}{2^{s-1}}\right)^n
\end{align*}
$$

This is a geometric series with ratio $\frac{1}{2^{s-1}}$, which is less than $1$ exactly when $s > 1$. That is where the condition on $s$ finally enters, and it converges, giving an explicit bound:

$$
\zeta(s) \leq \frac{1}{1 - \frac{1}{2^{s-1}}}
$$

For $0 < s \leq 1$ the exponent only weakens the denominator, $n^s \leq n$, so

$$
\frac{1}{n^s} \geq \frac{1}{n}
$$

and comparison with the divergent harmonic series settles it. Altogether:

$$
\zeta(s) = \sum_{n=1}^{\infty} \frac{1}{n^s} =
\begin{cases}
\text{diverges} & \text{if } 0 < s \leq 1 \\
\text{converges} & \text{if } s > 1
\end{cases}
$$

which is the general $p$-series result the [[convergent-series#direct-comparison-test|comparison test]] examples pointed towards.
