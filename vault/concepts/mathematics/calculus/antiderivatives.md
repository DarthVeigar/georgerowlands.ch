---
title: Antiderivatives
type: concept
created: 2026-08-28
updated: 2026-08-28
tags: [math, theory]
status: draft
sources: ["src:1b58264144"]
---

# Antiderivatives

The [[riemann-integral|Riemann integral]] answered the area question by construction, through partitions and sums, which is exact and laborious. This page answers the other motivation, recovering a function from its derivative, and then shows that the two answers are the same. That coincidence is what makes areas computable at all.

$F: I \to \mathbb{R}$ is an **antiderivative** (or primitive) of $f: I \to \mathbb{R}$ when it is differentiable on $I$ with

$$
F'(x) = f(x) \qquad \forall x \in I
$$

## The main theorem of calculus

Antiderivatives are not merely postulated. Integrating $f$ from a fixed point up to a moving one constructs one:

$$
F(x) = \int_a^x f(t)\,dt \qquad \forall x \in [a,b]
$$

For a continuous $f$ this $F$ is differentiable, and

$$
F'(x) = f(x)
$$

Think of the upper limit as a sliding window edge, with $F(x)$ the running total of area swept so far. Advancing the edge by a small $h$ adds a thin strip of width $h$, and over so short a span $f$ barely changes, so the strip is nearly a rectangle of area $f(x)h$. The **rate** at which the accumulated area grows is therefore $f(x)$ itself, which is the theorem:

$$
\lim_{h \to 0}\frac{F(x+h) - F(x)}{h}
= \lim_{h \to 0}\frac{\int_a^{x+h} f(t)\,dt - \int_a^{x} f(t)\,dt}{h}
= \lim_{h \to 0}\frac{1}{h}\int_x^{x+h} f(t)\,dt
$$

:::proof
Show that the difference quotient of $F$ tends to $f(x_0)$.

[[riemann-integral#additivity-over-subintervals|Additivity]] collapses the difference of two integrals into one over the small interval between them:

$$
F(x) - F(x_0) = \int_a^x f(t)\,dt - \int_a^{x_0} f(t)\,dt = \int_{x_0}^{x} f(t)\,dt
$$

Since $f$ is continuous, the [[riemann-integral#mean-value-theorem-for-integrals|mean value theorem for integrals]] gives a $c$ between $x_0$ and $x$ with

$$
\int_{x_0}^{x} f(t)\,dt = f(c)(x - x_0)
$$

so the difference quotient is simply a value of $f$:

$$
\frac{F(x) - F(x_0)}{x - x_0} = f(c)
$$

As $x \to x_0$ the point $c$ is squeezed to $x_0$, being trapped between them, and continuity of $f$ finishes it:

$$
F'(x_0) = \lim_{x \to x_0} f(c) = f(x_0)
$$

Continuity is used twice, once to invoke the mean value theorem and once to pass the limit through $f$.
:::

## Indefinite integrals

Every continuous $f$ on $[a,b]$ therefore has at least one antiderivative. It has infinitely many, and they differ in the mildest possible way.

Suppose $F$ and $G$ are both antiderivatives of $f$ and set $H = F - G$. Then

$$
H'(x) = F'(x) - G'(x) = f(x) - f(x) = 0 \qquad \forall x \in [a,b]
$$

and a function with vanishing derivative is constant, by the [[mean-value-theorem#consequences|mean value theorem]]: for any $x_1 < x_2$ there is a $c$ between them with

$$
\frac{H(x_2) - H(x_1)}{x_2 - x_1} = H'(c) = 0
$$

so $H(x_1) = H(x_2)$, and since the pair was arbitrary, $H$ is constant. Hence

$$
F(x) = G(x) + C
$$

Any two antiderivatives differ by an additive **constant of integration**, and no more. This matches what differentiation destroys, since constants have zero derivative:

$$
(2x)' = 2 = (2x+1)' = (2x+2)' = (2x+C)'
$$

The whole family is written as the **indefinite integral**:

$$
\int f(x)\,dx = F(x) + C
$$

which denotes a set of functions, unlike a definite integral, which denotes a number.

## Fundamental theorem of calculus

The two motivations now meet. For $f$ continuous on $[a,b]$ and $F$ any antiderivative of it:

$$
\int_a^b f(x)\,dx = F(b) - F(a)
$$

An area defined through partitions, suprema and limits is computed by evaluating an antiderivative at two points. No partitions, no Riemann sums, no limits.

:::proof
Take the particular antiderivative built by integration:

$$
F(x) = \int_a^x f(t)\,dt
$$

whose derivative is $f$ by the main theorem. At the endpoints,

$$
F(b) = \int_a^b f(t)\,dt, \qquad F(a) = \int_a^a f(t)\,dt = 0
$$

the second vanishing because the interval is degenerate. So $\int_a^b f = F(b) - F(a)$ for this particular $F$.

Any other antiderivative $G$ satisfies $G = F + C$, and the constant cancels in the difference:

$$
G(b) - G(a) = (F(b) + C) - (F(a) + C) = F(b) - F(a)
$$

So the formula holds for **every** antiderivative, which is what makes it usable: any one will do, and the constant never needs to be determined.
:::

The bracket notation $\big[F(x)\big]_a^b$ abbreviates $F(b) - F(a)$.

:::example
$$
\begin{align*}
\int_1^2 x\,dx &= \left[\tfrac{1}{2}x^2\right]_1^2 \\
&= \tfrac{1}{2}\cdot 4 - \tfrac{1}{2}\cdot 1 = \tfrac{3}{2}
\end{align*}
$$

The $\frac12$ is there because the [[derivative-rules#power-rule|power rule]] brings the exponent down as a factor when differentiating, so the antiderivative must carry its reciprocal to cancel it.
:::

:::example
$$
\int_0^1 x^2\,dx = \left[\tfrac{1}{3}x^3\right]_0^1 = \tfrac{1}{3}
$$

matching the value obtained from [[uniform-continuity#continuous-functions-are-integrable|Riemann sums]] with considerably less work.
:::

:::example Trigonometric integrals
The derivatives of sine and cosine run these backwards:

$$
\int_0^{\pi/2} \cos(x)\,dx = \big[\sin(x)\big]_0^{\pi/2} = 1 - 0 = 1
$$

$$
\int_0^{\pi} \sin(x)\,dx = \big[-\cos(x)\big]_0^{\pi} = -(-1) - (-1) = 2
$$

The minus sign in the second antiderivative is there because $\cos'(x) = -\sin x$, so $-\cos$ is what differentiates to $\sin$.
:::

Finding an antiderivative is now the whole problem, and unlike differentiation it has no algorithm. The [[integration-techniques|integration techniques]] are the standard moves, each one a differentiation rule read backwards.
