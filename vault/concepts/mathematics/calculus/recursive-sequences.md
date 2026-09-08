---
title: Recursive Sequences
type: concept
created: 2026-08-28
updated: 2026-08-28
tags: [math, theory]
status: stub
sources: ["src:cc7fff6321"]
---

# Recursive Sequences

A [[sequences#recursively|recursively defined sequence]] gives each term in terms of the ones before it, with no formula for $a_n$ to substitute into the definition of a limit. The tools still apply, but in a particular order, and [[monotone-convergence|monotone convergence]] carries most of the weight: it certifies that a limit exists without naming it, which is exactly what a recurrence withholds.

The pattern is two steps, and the order matters.

1. **Show the limit exists.** Prove by [[mathematical-induction|induction]] that the sequence is bounded, and that it is monotonic, then apply the monotone convergence theorem.
2. **Find its value.** Send both sides of the recurrence to the limit. Because [[limit-laws#shifting-the-index|shifting the index leaves a limit unchanged]], $a_{n+1}$ and $a_n$ have the same limit $L$, and the recurrence becomes an ordinary equation in $L$.

Skipping the first step is a real error rather than a formality. Step two assumes a limit exists and then computes what it must be, so on a divergent sequence it returns a confident answer to a question with no answer.

## Heron's method

Heron's method, also called the Babylonian method, approximates square roots, and it is the standard example because both steps are visible in it. It also gives a way to approximate an irrational number by rationals to any accuracy required.

The idea is geometric. A square of area $A$ has side $\sqrt{A}$. Start with a rectangle of area $A$ whose sides are unequal, and repeatedly even the sides out: the shape stays at area $A$ while approaching a square, so its side approaches $\sqrt{A}$.

Concretely, from a guess $a_n$ for the side, the other side of the area-$A$ rectangle is $\frac{A}{a_n}$. One is too big and the other too small, so their average is a better guess:

$$
a_{n+1} = \frac{a_n + \frac{A}{a_n}}{2}
$$

Any starting guess $a_1 > 0$ works, for any $A > 0$.

:::proof
The sequence converges to $\sqrt{A}$.

Existence first. From $a_2$ onwards every term is at least $\sqrt{A}$, since the arithmetic mean of $a_n$ and $\frac{A}{a_n}$ is at least their geometric mean $\sqrt{a_n \cdot \frac{A}{a_n}} = \sqrt A$, and from that lower bound the sequence is monotonically decreasing. Bounded below and decreasing, it converges by the monotone convergence theorem.

Now the value. Write $L = \lim_{n \to \infty} a_n$. Since $L \geq \sqrt A > 0$ the quotient law applies, and both sides of the recurrence can be sent to the limit:

$$
\begin{align*}
\lim_{n \to \infty} a_{n+1} &= \lim_{n \to \infty} \frac{a_n + \frac{A}{a_n}}{2} \\
L &= \frac{1}{2}\left(L + \frac{A}{L}\right) \\
2L &= L + \frac{A}{L} \\
L &= \frac{A}{L} \\
L^2 &= A \\
L &= \sqrt{A}
\end{align*}
$$

The negative root is excluded because every term is positive.
:::

:::example Approximating $\sqrt 5$
Starting from the deliberately poor guess $a_1 = 5$ for $A = 5$:

$$
\begin{align*}
a_2 &= \frac{5 + \frac{5}{5}}{2} = \frac{5+1}{2} = 3 \\
a_3 &= \frac{3 + \frac{5}{3}}{2} \approx 2.3333 \\
a_4 &= \frac{2.3333 + \frac{5}{2.3333}}{2} \approx 2.2381
\end{align*}
$$

against $\sqrt 5 = 2.2361$. Three steps from a guess more than twice too large already give three correct digits, and each further step roughly doubles the number of them.

![The rectangle of fixed area five, redrawn at each step with its sides averaged, converging on the square whose side is the square root of five.](../../../assets/recursive-sequences/herons-method.gif)
:::
