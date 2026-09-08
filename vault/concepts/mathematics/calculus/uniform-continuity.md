---
title: Uniform Continuity
type: concept
created: 2026-08-28
updated: 2026-08-28
tags: [math, theory]
status: draft
sources: ["src:1b58264144"]
---

# Uniform Continuity

[[continuous-functions|Continuity]] is defined one point at a time. For each $x_0$ and each tolerance $\varepsilon$, some window width $\delta$ keeps the outputs within $\varepsilon$ of $f(x_0)$:

$$
\forall \varepsilon > 0\ \exists \delta > 0: \quad |x - x_0| < \delta \implies |f(x) - f(x_0)| < \varepsilon
$$

and $f$ is continuous on an interval $I$ when this holds at every point of it:

$$
\forall x_0 \in I\ \forall \varepsilon > 0\ \exists \delta > 0: \quad |x - x_0| < \delta \implies |f(x) - f(x_0)| < \varepsilon
$$

Nothing requires the same $\delta$ to work at two different points, and in general it does not. Where the graph is steep the window must be narrow, and where it is flat a wide one suffices.

**Uniform continuity** demands one width for the whole interval. $f: I \to \mathbb{R}$ is uniformly continuous when

$$
\forall \varepsilon > 0\ \exists \delta > 0: \quad |x - y| < \delta \implies |f(x) - f(y)| < \varepsilon \quad \forall x, y \in I
$$

As with [[sequences-of-functions#uniform-convergence|uniform convergence]], the difference is the position of the quantifiers. Moving $\exists \delta$ in front of the points makes $\delta$ a function of $\varepsilon$ alone, and the condition becomes a statement about *pairs* of points rather than about each point and its neighbours.

Read geometrically, a rectangle of width $\delta$ and height $\varepsilon$ can be slid anywhere along the graph and the curve will always enter and leave through its vertical sides, never through the top or bottom. A function that becomes arbitrarily steep has no such rectangle, because the width needed keeps shrinking as the steep part is approached.

Uniform continuity implies continuity, since a $\delta$ that works everywhere works at each point in particular. The converse fails in general.

:::example Continuous but not uniformly continuous
$f(x) = \frac{1}{x}$ on $(0,1]$ is continuous at every point of its domain, and not uniformly so.

Near $0$ the graph steepens without limit. Take $\varepsilon = 1$ and any candidate $\delta$. The points $x = \frac{1}{n}$ and $y = \frac{1}{n+1}$ satisfy

$$
|x - y| = \frac{1}{n(n+1)} < \delta
$$

for large $n$, while their images stay a full unit apart:

$$
|f(x) - f(y)| = |n - (n+1)| = 1
$$

No $\delta$ survives, because the required width shrinks faster than any fixed choice as the points slide towards $0$. The obstruction is the missing endpoint: the domain is bounded but not closed, and the function has no continuous extension to it.

By contrast $f(x) = \sqrt x$ on $(0,1]$ *is* uniformly continuous, despite its unbounded derivative at $0$, because it extends continuously to the closed interval $[0,1]$.
:::

## Heine-Cantor theorem

Every continuous function on a compact interval is uniformly continuous.

Closing the interval removes exactly the escape route the counterexample used. On $[a,b]$ there is nowhere for a function to steepen indefinitely without violating continuity at the limit point, so the pointwise $\delta$'s cannot shrink to zero, and the smallest of them serves everywhere.

The theorem is what makes uniform continuity usable in practice. Rather than being verified, it is inherited: continuity on a closed bounded interval is enough.

## Continuous functions are integrable

The payoff is a clean sufficient condition for the [[riemann-integral|Riemann integral]] to exist:

$$
f: [a,b] \to \mathbb{R} \text{ continuous} \implies \int_a^b f(x)\,dx \text{ exists}
$$

The argument runs through [[riemann-integral#riemanns-criterion|Riemann's criterion]], and uniform continuity is precisely what it needs. Given $\varepsilon > 0$, uniform continuity supplies a single $\delta$ controlling the function's variation over *any* interval shorter than $\delta$. Choosing a partition with $\lVert P \rVert < \delta$ therefore bounds the gap between the supremum and infimum on **every** subinterval at once by $\frac{\varepsilon}{b-a}$, and the total gap is

$$
S_{\text{upper}}(f,P) - S_{\text{lower}}(f,P) \leq \frac{\varepsilon}{b-a}\sum_{i=1}^{n}\Delta x_i = \varepsilon
$$

Ordinary continuity would give a different $\delta$ for each point and no single partition fine enough for all of them, which is why the uniform version is the one that works.

The converse fails: an integrable function need not be continuous.

:::example Integrable with a jump
$$
h(x) = \begin{cases} \sin x & 0 \leq x < \pi \\ 1 & \pi \leq x \leq 2\pi \end{cases}
$$

has a single jump at $\pi$ and is integrable on $[0,2\pi]$, because one point's worth of discontinuity has measure zero. [[riemann-integral#additivity-over-subintervals|Additivity]] evaluates it:

$$
\int_0^{2\pi} h(x)\,dx = \int_0^{\pi}\sin x\,dx + \int_{\pi}^{2\pi} 1\,dx = \big[-\cos x\big]_0^\pi + \pi = 2 + \pi
$$
:::

:::example Integrable with infinitely many discontinuities
**Thomae's function** on $[0,1]$:

$$
t(x) = \begin{cases} \dfrac{1}{q} & x = \dfrac{p}{q} \text{ in lowest terms} \\[6pt] 0 & x \notin \mathbb{Q} \end{cases}
$$

is discontinuous at every rational and continuous at every irrational, so it has infinitely many discontinuities and is still integrable:

$$
\int_0^1 t(x)\,dx = 0
$$

The rationals are countable and so have measure zero. The contrast with the [[riemann-integral|Dirichlet function]] is sharp, since that one is discontinuous everywhere and not integrable. What decides integrability is not the *number* of discontinuities but their measure, which is the Lebesgue criterion.
:::

:::example Computing an integral from uniform continuity
$f(x) = x^2$ is a polynomial, hence continuous on $[0,1]$, hence uniformly continuous and integrable there. Take the uniform partition

$$
P_n = \left\{x_k = \frac{k}{n} \ \Big|\ k = 0, 1, \dots, n\right\}, \qquad \lVert P_n \rVert = \frac{1}{n}
$$

The function increases on $[0,1]$, so right endpoints give the upper sum, and the [[summation#finding-closed-forms|sum of squares]] closes it:

$$
S(f, P_n) = \sum_{k=1}^{n}\left(\frac{k}{n}\right)^2\frac{1}{n} = \frac{1}{n^3}\sum_{k=1}^{n}k^2 = \frac{1}{n^3}\cdot\frac{n(n+1)(2n+1)}{6} = \frac{(n+1)(2n+1)}{6n^2}
$$

Letting the partition refine:

$$
\int_0^1 x^2\,dx = \lim_{n \to \infty}\frac{2n^2+3n+1}{6n^2} = \frac{2}{6} = \frac{1}{3}
$$

The [[antiderivatives#fundamental-theorem-of-calculus|fundamental theorem]] gets there in one line, via the antiderivative $\frac{x^3}{3}$:

$$
\left[\frac{x^3}{3}\right]_0^1 = \frac{1}{3}
$$

confirming the Riemann sum and showing what the theorem is worth.
:::
