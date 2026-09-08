---
title: Continuous Functions
type: concept
created: 2026-08-28
updated: 2026-08-28
tags: [math, theory]
status: draft
sources: ["src:af81d9887e"]
---

# Continuous Functions

A [[real-functions|real function]] is **continuous** when small changes in the input produce only small changes in the output, so the graph has no jumps or holes. The informal version is that it can be drawn without lifting the pen from the paper. The functions with domain $D \subseteq \mathbb{R}$ that qualify form a set of their own:

$$
C(D) = \{f: D \to \mathbb{R} \mid f \text{ is continuous}\}
$$

## The epsilon-delta definition

$f: D \to \mathbb{R}$ is **continuous at $x_0 \in D$** when, for every $\varepsilon > 0$, there is a $\delta > 0$ such that for all $x \in D$:

$$
|x - x_0| < \delta \implies |f(x) - f(x_0)| < \varepsilon
$$

Equivalently, the image of the $\delta$-neighbourhood lies inside the $\varepsilon$-neighbourhood of $f(x_0)$:

$$
f\big((x_0-\delta,\, x_0+\delta) \cap D\big) \subseteq \big(f(x_0)-\varepsilon,\, f(x_0)+\varepsilon\big)
$$

![A band of height epsilon around f of x-nought fixes a width delta around x-nought, inside which the graph never leaves the band.](../../../assets/continuous-functions/epsilon-delta.png)

The order of the two quantities is what carries the meaning. An adversary picks how close the output must land, and only then is the input tolerance chosen in response, so the output can be forced as close to $f(x_0)$ as demanded by taking $x$ close enough to $x_0$.

This is the same shape as the [[limits-of-functions|limit of a function]], with two differences: the point $x_0$ is not excluded, and the target is $f(x_0)$ rather than an arbitrary $L$. Continuity is exactly the statement that the limit exists and hits the value.

$f$ is continuous **on** $D$ when it is continuous at every point of $D$.

:::example The identity function
For $f(x) = x$, the two distances are the same quantity:

$$
|f(x) - f(x_0)| = |x - x_0|
$$

so $\delta = \varepsilon$ works at every $x_0$, whatever $\varepsilon$ is.
:::

:::example The absolute value
For $f(x) = |x|$ the requirement is

$$
|x - x_0| < \delta \implies \big|\,|x| - |x_0|\,\big| < \varepsilon
$$

The reverse triangle inequality does the work, saying that the absolute value moves its output by at most as much as its input moves:

$$
\big|\,|x| - |x_0|\,\big| \leq |x - x_0|
$$

So $\delta = \varepsilon$ again suffices, and $|x|$ is continuous everywhere, including at the corner $x = 0$ where it is not differentiable. Continuity does not require a well-defined slope.
:::

## Continuity as a limit of sequences

There is a second characterisation, equivalent to the first and usually easier to apply. $f$ is continuous at $x_0$ **if and only if**, for every sequence $(a_n)$ in $D$,

$$
\lim_{n \to \infty} a_n = x_0 \implies \lim_{n \to \infty} f(a_n) = f(x_0)
$$

which can be written as the limit and the function commuting:

$$
f\left(\lim_{n \to \infty} a_n\right) = \lim_{n \to \infty} f(a_n)
$$

This is the **sequential characterisation**. Its practical value is for proving *dis*continuity: since the condition quantifies over every sequence, a single sequence $a_n \to x_0$ with $f(a_n) \not\to f(x_0)$ settles it. That is usually far easier than negating an $\varepsilon$-$\delta$ statement, especially for piecewise definitions.

:::proof The two definitions agree
**Epsilon-delta implies sequential.** Suppose $f$ is continuous at $x_0$ and let $a_n \to x_0$. Fix $\varepsilon > 0$ and take the $\delta$ that continuity provides. Convergence gives an $N$ with $|a_n - x_0| < \delta$ for all $n > N$, and continuity then gives

$$
|f(a_n) - f(x_0)| < \varepsilon
$$

for all $n > N$, so $f(a_n) \to f(x_0)$.

**Sequential implies epsilon-delta.** By contradiction. If the $\varepsilon$-$\delta$ condition fails there is some $\varepsilon_0 > 0$ for which *no* $\delta$ works, so for each $n$ the choice $\delta = \frac{1}{n}$ admits a point $a_n \in D$ with

$$
|a_n - x_0| < \frac{1}{n} \qquad \text{but} \qquad |f(a_n) - f(x_0)| \geq \varepsilon_0
$$

Those points form a sequence converging to $x_0$ whose images stay at least $\varepsilon_0$ away from $f(x_0)$, contradicting the sequential hypothesis.

The shrinking $\delta = \frac1n$ is what turns a failure at every $\delta$ into a single convergent sequence, which is the standard way of extracting a sequence from a negated $\varepsilon$-$\delta$ statement.
:::

:::example The absolute value again
Let $a_n \to x_0$ and $\varepsilon > 0$, so that $|a_n - x_0| < \varepsilon$ for all large $n$. The reverse triangle inequality gives

$$
\big|\,|a_n| - |x_0|\,\big| \leq |a_n - x_0| < \varepsilon
$$

so $|a_n| \to |x_0|$, that is $f(a_n) \to f(x_0)$. The same inequality serves both proofs, which is what the equivalence predicts.
:::

:::example A step function
$$
g(x) = \begin{cases} 1 & x \geq 0 \\ 0 & x < 0 \end{cases}
$$

Approach $0$ from the left along $a_n = -\frac{1}{n}$. Every term is negative, so $g(a_n) = 0$ for all $n$, while $g(0) = 1$:

$$
\lim_{n \to \infty} g(a_n) = 0 \neq 1 = g(0)
$$

One sequence is enough, and $g$ is not continuous at $0$.
:::

:::example The Dirichlet function
$$
h(x) = \begin{cases} 1 & x \in \mathbb{Q} \\ 0 & x \notin \mathbb{Q} \end{cases}
$$

This function is continuous at no point at all, and the sequential characterisation shows it in two lines because both $\mathbb{Q}$ and its complement are dense.

At an irrational $x_0$, take $a_n$ to be $x_0$ truncated to $n$ decimal places. For $x_0 = \pi$ that is $3,\ 3.1,\ 3.14,\ 3.141, \dots$, which converges to $x_0$. Every truncation is rational, so $h(a_n) = 1$ throughout, while $h(x_0) = 0$:

$$
\lim_{n \to \infty} h(a_n) = 1 \neq 0 = h(x_0)
$$

At a rational $x_0$, take $a_n = x_0 + \frac{\pi}{n}$, which converges to $x_0$ since the added term vanishes. Each term is irrational, being a rational plus an irrational, so $h(a_n) = 0$ throughout, while $h(x_0) = 1$:

$$
\lim_{n \to \infty} h(a_n) = 0 \neq 1 = h(x_0)
$$

Every real number is one or the other, so continuity fails everywhere.
:::

## The algebra of continuity

Because continuity is a statement about limits, the [[limits-of-functions#limit-laws|limit laws]] transfer directly into closure properties. For $f, g: D \to \mathbb{R}$ continuous at $x_0$ and $c \in \mathbb{R}$:

1. **Sum and difference.** $f \pm g$ is continuous at $x_0$.
2. **Product.** $f \cdot g$ is continuous at $x_0$.
3. **Quotient.** $\frac{f}{g}$ is continuous at $x_0$, provided $g(x_0) \neq 0$.
4. **Constant multiple.** $c \cdot f$ is continuous at $x_0$.
5. **Composition.** If $g$ is continuous at $x_0$ and $f$ is continuous at $g(x_0)$, then $f \circ g$ is continuous at $x_0$, and

$$
\lim_{x \to x_0} f(g(x)) = f\left(\lim_{x \to x_0} g(x)\right) = f(g(x_0))
$$

:::proof The sum rule
Continuity of the parts says $\lim_{x \to x_0} f(x) = f(x_0)$ and $\lim_{x \to x_0} g(x) = g(x_0)$. The sum law for limits then gives

$$
\lim_{x \to x_0} [f(x) + g(x)] = f(x_0) + g(x_0) = (f+g)(x_0)
$$

which is the definition of $f+g$ being continuous at $x_0$. The other rules follow the same pattern, each from the corresponding limit law.
:::

:::example Every polynomial is continuous
The identity $f(x) = x$ and the constants are continuous everywhere. Products of the identity give every power $x^2, x^3, \dots$, scalar multiples give every term $c_k x^k$, and sums assemble them.

So every polynomial is continuous on all of $\mathbb{R}$, built entirely from the two simplest continuous functions by operations that preserve continuity. Quotients then extend this to rational functions, continuous wherever the denominator does not vanish.
:::

Three less obvious constructions are also continuous: if $f$ and $g$ are continuous at $x_0$, so are $|f|$, $\max(f,g)$ and $\min(f,g)$.

For $|f|$ this is the composition rule, since $|f| = |\cdot| \circ f$ and the absolute value is continuous everywhere. The other two reduce to it, because a maximum is an average plus half the gap and a minimum is an average minus half the gap:

$$
\max(f,g) = \frac{f+g}{2} + \frac{|f-g|}{2}
\qquad\qquad
\min(f,g) = \frac{f+g}{2} - \frac{|f-g|}{2}
$$

Each is built from sums, differences and an absolute value, all of which preserve continuity, so both are continuous. Writing $\max$ and $\min$ without a case distinction is what makes this work: a piecewise definition would give nothing to apply the rules to.

:::example
For $f(x) = x^2 - 4$ and $g(x) = x^3$, both polynomials and so continuous everywhere, the functions $|f|$, $\max(f,g)$ and $\min(f,g)$ are continuous everywhere too, despite the corners where the two graphs cross.
:::
