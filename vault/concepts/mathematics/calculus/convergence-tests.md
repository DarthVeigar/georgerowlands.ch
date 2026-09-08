---
title: Convergence Tests
type: concept
created: 2026-08-28
updated: 2026-08-28
tags: [math, theory]
status: draft
sources: ["src:4d2a408523"]
---

# Convergence Tests

The [[convergent-series#direct-comparison-test|comparison test]] decides a series by finding another series to compare it against, which requires knowing a suitable one. The ratio and root tests remove that requirement. Both compare a series to a geometric series constructed from its own terms, so they need no outside input, and both are really one argument applied twice.

## Ratio test

Look at the ratio of consecutive terms. If the terms eventually shrink by a factor bounded below one, the series is dominated by a convergent geometric series.

For $\sum_{n=1}^{\infty} a_n$ with $a_n \neq 0$, so the ratios are defined:

$$
\limsup_{n \to \infty} \left|\frac{a_{n+1}}{a_n}\right| < 1 \implies \sum_{n=1}^{\infty} a_n \text{ converges absolutely}
$$

$$
\liminf_{n \to \infty} \left|\frac{a_{n+1}}{a_n}\right| > 1 \implies \sum_{n=1}^{\infty} a_n \text{ diverges}
$$

At $1$ the test is **inconclusive**, and another test is needed.

The [[limit-superior-and-inferior|limit superior and inferior]] appear rather than an ordinary limit because they always exist, while the limit of the ratios need not. When the limit does exist all three agree, and the test can be stated with it:

$$
\lim_{n \to \infty} \left|\frac{a_{n+1}}{a_n}\right| < 1 \implies \text{converges}
\qquad\qquad
\lim_{n \to \infty} \left|\frac{a_{n+1}}{a_n}\right| > 1 \implies \text{diverges}
$$

:::proof
Suppose $L = \limsup_{n \to \infty} \left|\frac{a_{n+1}}{a_n}\right| < 1$ and pick any $q$ strictly between them, $L < q < 1$. By the definition of the limit superior there is an $N$ with

$$
\left|\frac{a_{k+1}}{a_k}\right| < q \qquad \text{for all } k \geq N
$$

that is, $|a_{k+1}| < q|a_k|$. Applying this repeatedly from $N$ gives geometric decay:

$$
|a_{N+j}| \leq q^j |a_N| \qquad \text{for all } j \geq 0
$$

Summing the tail and comparing with a geometric series of ratio $q < 1$:

$$
\sum_{k=N}^{\infty} |a_k| \leq |a_N| \sum_{j=0}^{\infty} q^j = \frac{|a_N|}{1-q} < \infty
$$

So the tail of $\sum |a_n|$ converges, and hence so does the whole, giving absolute convergence.

If instead the ratios are eventually greater than $1$, the terms grow in magnitude, so they cannot tend to $0$ and the series diverges by the necessary condition.

The strict inequality $q < 1$ is what the argument runs on. Ratios merely below $1$ but creeping up towards it give no fixed $q$ to compare against, which is why the boundary case is inconclusive rather than merely awkward.
:::

:::example A factorial against a power
$$
\sum_{n=1}^{\infty} \frac{n!}{n^n}
$$

Both parts grow enormously, and the ratio settles the contest:

$$
\begin{align*}
\left|\frac{a_{n+1}}{a_n}\right| &= \frac{(n+1)!}{(n+1)^{n+1}} \cdot \frac{n^n}{n!} \\
&= (n+1) \cdot \left(\frac{n}{n+1}\right)^n \cdot \frac{1}{n+1} \\
&= \left(\frac{n}{n+1}\right)^n \\
&= \frac{1}{\left(1 + \frac{1}{n}\right)^n} \\
&\longrightarrow \frac{1}{e} < 1
\end{align*}
$$

So the series converges, and [[monotone-convergence#eulers-number|Euler's number]] appears as the limiting ratio. Convergence also forces the terms to vanish, giving a limit that would be awkward to obtain directly:

$$
\lim_{n \to \infty} \frac{n!}{n^n} = 0
$$
:::

:::example Where the ratio test says nothing
For the harmonic series $\sum \frac{1}{n}$:

$$
\left|\frac{a_{n+1}}{a_n}\right| = \frac{n}{n+1} = 1 - \frac{1}{n+1} \longrightarrow 1
$$

The ratio tends to $1$, so the test is inconclusive. This is not a defect of the arithmetic but of the test: $\sum \frac1n$ diverges and $\sum \frac{1}{n^2}$ converges, and both have ratios tending to $1$, so no test based on that limit alone could separate them.
:::

## Exponential series

The ratio test settles one of the most important series in mathematics. For $z \in \mathbb{C}$:

$$
\sum_{n=0}^{\infty} \frac{z^n}{n!} = \exp(z) = e^z
$$

which is why it is called the **exponential series**. At $z = 0$ every term after the first vanishes and the sum is $1 = e^0$, as it should be.

For $z \neq 0$ the ratio test applies, and the factorial in the denominator overwhelms the power in the numerator:

$$
\left|\frac{a_{n+1}}{a_n}\right| = \left|\frac{z^{n+1}}{(n+1)!} \cdot \frac{n!}{z^n}\right| = \left|\frac{z}{n+1}\right| \longrightarrow 0
$$

The limit is $0$ for every $z$, however large, so the series converges absolutely on the whole complex plane. That the value is $e^z$ rather than merely some finite number is a separate claim, and the [[double-series#cauchy-product|Cauchy product]] is what establishes it, by showing the series turns addition of arguments into multiplication of values.

## Radius of convergence

A series carrying a variable converges for some values of it and not others. The ratio test locates the boundary, which for $z \in \mathbb{C}$ is a circle around the origin and for $z \in \mathbb{R}$ the interval it cuts out.

:::example A radius of $e$
$$
\sum_{n=0}^{\infty} \frac{z^n n!}{n^n}
$$

$$
\begin{align*}
\left|\frac{a_{n+1}}{a_n}\right| &= \left|\frac{z^{n+1}(n+1)!}{(n+1)^{n+1}} \cdot \frac{n^n}{z^n n!}\right| \\
&= \left|z \cdot \frac{n^{n+1}}{(n+1)^{n+1}}\right| \\
&= \left|z \cdot \left(\frac{n}{n+1}\right)^{n+1}\right| \\
&\longrightarrow \frac{|z|}{e}
\end{align*}
$$

Convergence needs $\frac{|z|}{e} < 1$, that is $|z| < e$. So the series converges inside the disc of radius $e$ about the origin and diverges outside it. The radius is $e$.

On the boundary circle $|z| = e$ the ratio test gives $1$ and says nothing at all. Behaviour there has to be settled case by case, and it is genuinely mixed: a series can converge at some boundary points and diverge at others.
:::

:::example A radius of one, and its value
$$
\sum_{n=1}^{\infty} n z^n
$$

$$
\left|\frac{a_{n+1}}{a_n}\right| = \left|\frac{(n+1)z^{n+1}}{n z^n}\right| = \frac{n+1}{n}|z| \longrightarrow |z|
$$

so the radius is $1$. Inside it the value can be extracted by writing each coefficient as a count of repetitions and regrouping:

$$
\begin{align*}
\sum_{n=1}^{\infty} n z^n &= z + 2z^2 + 3z^3 + 4z^4 + \dots \\
&= z + z^2 + z^2 + z^3 + z^3 + z^3 + \dots \\
&= z(1 + z + z^2 + \dots) + z^2(1 + z + \dots) + z^3(1 + \dots) + \dots \\
&= (z + z^2 + z^3 + \dots)(1 + z + z^2 + \dots) \\
&= \frac{z}{1-z} \cdot \frac{1}{1-z} \\
&= \frac{z}{(1-z)^2}
\end{align*}
$$

Both factors are geometric series, and the regrouping is legitimate because the series converges absolutely for $|z| < 1$.
:::

## Root test

The ratio test fails whenever consecutive terms are irregular, since it looks at them in pairs. The root test looks at each term on its own, and it succeeds wherever the ratio test does and in cases where the ratio test does not.

$$
\limsup_{n \to \infty} \sqrt[n]{|a_n|} < 1 \implies \sum_{n=1}^{\infty} a_n \text{ converges absolutely}
$$

$$
\limsup_{n \to \infty} \sqrt[n]{|a_n|} > 1 \implies \sum_{n=1}^{\infty} a_n \text{ and } \sum_{n=1}^{\infty} |a_n| \text{ diverge}
$$

At $1$ it is again inconclusive, and again the ordinary limit may be used when it exists.

:::proof
Suppose $L = \limsup_{n \to \infty} \sqrt[n]{|a_n|} < 1$ and choose $q$ with $L < q < 1$. Then there is an $N$ past which

$$
\sqrt[n]{|a_n|} < q
$$

and raising both sides to the $n$-th power turns this directly into geometric domination:

$$
|a_n| < q^n \qquad \text{for all } n \geq N
$$

so

$$
\sum_{n=N}^{\infty} |a_n| \leq \sum_{n=N}^{\infty} q^n = \frac{q^N}{1-q} < \infty
$$

and the series converges absolutely by comparison.

If $L > 1$ then infinitely many terms satisfy $\sqrt[n]{|a_n|} > 1$, hence $|a_n| > 1$ for infinitely many $n$. The terms do not tend to $0$, so the series diverges.

Note where this is stronger than the ratio test. The root test needs only the $n$-th root to be eventually below $q$, which is a statement about each term separately, so it is untroubled by terms that jump around from one index to the next.
:::

:::example Irregular terms, where only the root test works
$$
a_n = \begin{cases}
\dfrac{1}{2^{n+1}} & \text{if } n \text{ is even} \\[6pt]
\dfrac{1}{2^{n}} & \text{if } n \text{ is odd}
\end{cases}
$$

The ratio test first. For even $n$ the next index is odd, so both terms are $2^{-(n+1)}$ and the ratio is $1$. For odd $n$ the next index is even, giving $2^{-(n+2)}$ against $2^{-n}$ and a ratio of $\frac{1}{4}$. So

$$
\limsup_{n \to \infty} \left|\frac{a_{n+1}}{a_n}\right| = 1
\qquad\qquad
\liminf_{n \to \infty} \left|\frac{a_{n+1}}{a_n}\right| = \frac{1}{4}
$$

The limit superior is not below $1$ and the limit inferior is not above it, so the ratio test is inconclusive.

The root test looks at each term alone and is untroubled. For even $n$:

$$
\sqrt[n]{|a_n|} = \left(2^{-(n+1)}\right)^{\frac{1}{n}} = 2^{-1-\frac{1}{n}} \longrightarrow \frac{1}{2}
$$

and for odd $n$ it is exactly $\left(2^{-n}\right)^{1/n} = \frac{1}{2}$. So

$$
\limsup_{n \to \infty} \sqrt[n]{|a_n|} = \frac{1}{2} < 1
$$

and the series converges absolutely. The alternation between two formulas that upset the ratios leaves the roots almost untouched, which is exactly the difference between the two tests.
:::
