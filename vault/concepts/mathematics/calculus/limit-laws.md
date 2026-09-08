---
title: Limit Laws
type: concept
created: 2026-08-28
updated: 2026-08-28
tags: [math, theory]
status: draft
sources: ["src:cc7fff6321"]
---

# Limit Laws

Proving a limit straight from the [[convergent-sequences|epsilon definition]] means producing an entry index by hand for every new sequence. The laws below remove that work in the common cases: they say that limits pass through sums, products, quotients and powers, so a complicated sequence can be taken apart into pieces whose limits are already known.

Each law is only as good as its hypotheses, and the recurring one is that the ingredient sequences must converge in the first place. Several of the converses fail, and those failures are as worth knowing as the laws.

## Sums and differences

If $a_n \to a$ and $b_n \to b$, then the sequence $c_n = a_n \pm b_n$ converges to $a \pm b$:

$$
\lim_{n \to \infty} (a_n \pm b_n) = \lim_{n \to \infty} a_n \pm \lim_{n \to \infty} b_n = a \pm b
$$

:::proof
Let $\varepsilon > 0$. Convergence holds for every tolerance, so it holds in particular for $\frac{\varepsilon}{2}$: there is an $N_1$ with $|a_n - a| < \frac{\varepsilon}{2}$ for all $n \geq N_1$, and an $N_2$ with $|b_n - b| < \frac{\varepsilon}{2}$ for all $n \geq N_2$.

Taking $N_\varepsilon = \max(N_1, N_2)$ makes both statements available at once, and the triangle inequality finishes it:

$$
\begin{align*}
|c_n - (a \pm b)| &= |(a_n - a) \pm (b_n - b)| \\
&\leq |a_n - a| + |b_n - b| \\
&< \frac{\varepsilon}{2} + \frac{\varepsilon}{2} = \varepsilon
\end{align*}
$$

Halving $\varepsilon$ at the start is what leaves room for two error terms to be added without exceeding the budget.
:::

:::example
$$
\lim_{n \to \infty} \frac{n}{n+1}
$$

Splitting the fraction turns it into two limits that are already known:

$$
\begin{align*}
\frac{n}{n+1} &= \frac{n+1-1}{n+1} \\
&= \frac{n+1}{n+1} - \frac{1}{n+1} \\
&= 1 - \frac{1}{n+1}
\end{align*}
$$

The constant sequence tends to $1$ and the harmonic tail tends to $0$, so the difference tends to $1 - 0 = 1$.
:::

Boundedness adds in the same way. If $|a_n| \leq M_1$ and $|b_n| \leq M_2$ for all $n$, then

$$
|a_n + b_n| \leq |a_n| + |b_n| \leq M_1 + M_2
$$

so $c_n$ is bounded by the sum of the bounds.

The converse of the sum law fails, and badly. Take

$$
a_n = (-1)^n, \qquad b_n = (-1)^{n+1}, \qquad c_n = a_n + b_n = 0
$$

Here $c_n$ converges to $0$ while neither $a_n$ nor $b_n$ converges at all. So a convergent sum does not imply convergent summands, and it does not even imply that *one* of them converges, since this same example has both diverging.

## Shifting the index

What a sequence does at the start has no bearing on its limit. Shifting every index by a fixed $k \in \mathbb{N}$ leaves the limit alone:

$$
\lim_{n \to \infty} a_n = \lim_{n \to \infty} a_{n+k} \qquad \text{for all } k \in \mathbb{N}
$$

:::proof
Let $\varepsilon > 0$. Since $a_n \to a$ there is an $N$ with $|a_n - a| < \varepsilon$ for all $n \geq N$. For every $n \geq N$ the shifted index satisfies $n + k \geq N$ as well, so $|a_{n+k} - a| < \varepsilon$. The same $N$ therefore works for the shifted sequence.
:::

This is the licence behind a trick used repeatedly for [[recursive-sequences|recursive sequences]]: if $(a_n)$ converges to $L$ then so does $(a_{n+1})$, so both sides of a recurrence can be sent to the limit at once.

Two consequences follow immediately. If $a_n \to a$ and $b_n = a_{n+1} + a_n$, then

$$
\lim_{n \to \infty} b_n = a + a = 2a
$$

:::proof
Given $\varepsilon > 0$, pick $N$ so that $|a_n - a| < \frac{\varepsilon}{2}$ for all $n \geq N$. Since the bound holds for every index past $N$, it holds for $n+1$ as well, and

$$
|b_n - 2a| = |(a_{n+1} - a) + (a_n - a)| \leq |a_{n+1} - a| + |a_n - a| < \frac{\varepsilon}{2} + \frac{\varepsilon}{2} = \varepsilon
$$
:::

If instead $b_n = a_{n+1} - a_n$, then the two copies of $a$ cancel rather than add:

$$
\lim_{n \to \infty} (a_{n+1} - a_n) = 0
$$

:::proof
With $|a_n - a| < \frac{\varepsilon}{2}$ for all $n \geq N$, and the same holding at $n+1$:

$$
|b_n| = |(a_{n+1} - a) - (a_n - a)| \leq |a_{n+1} - a| + |a_n - a| < \varepsilon
$$
:::

The converse fails here too, and the failure is more interesting than in the sum case. Consecutive terms drawing together does not make a sequence converge, because the steps can shrink and still accumulate without bound. Take $a_n = \sqrt{n}$:

$$
a_{n+1} - a_n = \sqrt{n+1} - \sqrt{n} = \frac{1}{\sqrt{n+1} + \sqrt{n}} \longrightarrow 0
$$

The gaps vanish, and yet $\sqrt n$ diverges to infinity. Ruling this out needs the stronger requirement that *all* later pairs of terms draw together, not merely consecutive ones, which is exactly the [[cauchy-sequences|Cauchy criterion]].

## Scaling and products

A constant passes straight through a limit:

$$
\lim_{n \to \infty} c \cdot a_n = c \cdot \lim_{n \to \infty} a_n = c \cdot a
$$

:::proof
For $c = 0$ both sides are $0$. For $c \neq 0$, given $\varepsilon > 0$ choose $N$ with $|a_n - a| < \frac{\varepsilon}{|c|}$ for all $n \geq N$. Then

$$
|c a_n - c a| = |c| \cdot |a_n - a| < |c| \cdot \frac{\varepsilon}{|c|} = \varepsilon
$$

Dividing the tolerance by $|c|$ in advance is what absorbs the scaling.
:::

:::example
With $a_n = \frac{1}{n}$ and $c = 5$, $\ \lim_{n \to \infty} 5a_n = 5 \cdot 0 = 0$.
:::

Products behave the same way:

$$
\lim_{n \to \infty} a_n b_n = \lim_{n \to \infty} a_n \cdot \lim_{n \to \infty} b_n = ab
$$

:::proof
The obstacle is that $a_n b_n - ab$ contains no single difference to bound. Adding and subtracting $a_n b$ creates two:

$$
\begin{align*}
|a_n b_n - ab| &= |a_n b_n - a_n b + a_n b - ab| \\
&= |a_n(b_n - b) + b(a_n - a)| \\
&\leq |a_n| \cdot |b_n - b| + |b| \cdot |a_n - a|
\end{align*}
$$

The factor $|a_n|$ is not a constant, but it is bounded, because [[convergent-sequences#convergence-implies-boundedness|every convergent sequence is bounded]]. So there is a $K > 0$ with $|a_n| \leq K$ for all $n$. Now $K + |b| > 0$ is a genuine constant, and convergence supplies an $N$ past which

$$
|a_n - a| < \frac{\varepsilon}{K + |b|}
\qquad \text{and} \qquad
|b_n - b| < \frac{\varepsilon}{K + |b|}
$$

Substituting:

$$
\begin{align*}
|a_n b_n - ab| &\leq K|b_n - b| + |b| \cdot |a_n - a| \\
&< K \cdot \frac{\varepsilon}{K + |b|} + |b| \cdot \frac{\varepsilon}{K + |b|} \\
&= \frac{(K + |b|)\varepsilon}{K + |b|} = \varepsilon
\end{align*}
$$

The denominator $K + |b|$ was chosen precisely so that the two contributions recombine to $\varepsilon$.
:::

:::example
$$
\lim_{n \to \infty} \frac{n^2 - 2n}{n^2 + n + 1}
$$

Dividing top and bottom by the highest power turns every remaining term into a known null sequence:

$$
\begin{align*}
\frac{n^2 - 2n}{n^2 + n + 1} &= \frac{n^2\left(1 - \frac{2}{n}\right)}{n^2\left(1 + \frac{1}{n} + \frac{1}{n^2}\right)} \\
&= \frac{1 - \frac{2}{n}}{1 + \frac{1}{n} + \frac{1}{n^2}} \\
&\longrightarrow \frac{1 - 0}{1 + 0 + 0} = 1
\end{align*}
$$

The step $\frac{1}{n^2} \to 0$ is itself the product law applied to $\frac{1}{n} \cdot \frac{1}{n}$, and the rest is the sum law.
:::

## Quotients

$$
\lim_{n \to \infty} \frac{a_n}{b_n} = \frac{\lim_{n \to \infty} a_n}{\lim_{n \to \infty} b_n} = \frac{a}{b}
\qquad \text{provided } b \neq 0
$$

The condition $b \neq 0$ is not a technicality. If the denominator tends to zero the quotient can do anything at all, depending on how fast the numerator follows it down.

:::proof
Since $b_n \to b \neq 0$, there is an $N_1$ past which $|b_n| \geq \frac{|b|}{2} > 0$, so the denominators are eventually bounded away from zero and the quotient is defined. Let $\varepsilon > 0$ and choose $N_2$ so that for all $n \geq N_2$

$$
|a_n - a| < \frac{\varepsilon |b|}{3},
\qquad
|b_n - b| < \min\left(\frac{|b|}{2},\ \frac{\varepsilon |b|^2}{3(|a|+1)}\right)
$$

Set $N = \max(N_1, N_2)$. Putting the difference over a common denominator and inserting $ab$:

$$
\begin{align*}
\left|\frac{a_n}{b_n} - \frac{a}{b}\right|
&= \left|\frac{a_n b - a b_n}{b_n b}\right| \\
&= \left|\frac{b(a_n - a) + a(b - b_n)}{b_n b}\right| \\
&\leq \frac{|b| \cdot |a_n - a| + |a| \cdot |b_n - b|}{|b_n| \cdot |b|}
\end{align*}
$$

The denominator is at least $\frac{|b|^2}{2}$ by the choice of $N_1$, and the two numerator terms are controlled by the two bounds above. Substituting them and simplifying gives the result.
:::

## Powers and roots

Raising a convergent sequence to a fixed power is again a limit law:

$$
\lim_{n \to \infty} (a_n)^b = a^b
$$

For an integer $b$ this is just the product law applied $|b|$ times, with a quotient for negative $b$. For a general real $b$ the statement needs $a_n > 0$ and $a > 0$, since otherwise $a^b$ need not be defined.

:::example
$$
\lim_{n \to \infty} \left(1 + \frac{1}{n}\right)^b, \qquad b \in \mathbb{Z}
$$

The base tends to $1 + 0 = 1$. For $b > 0$ the product law multiplies $b$ copies of that limit, giving $1$. For $b < 0$ the term is $\frac{1}{(1 + 1/n)^{|b|}}$, and the quotient law applies because the denominator tends to $1 \neq 0$. Either way the limit is $1$.

The exponent must stay fixed for this. Letting it grow with $n$ gives $\left(1 + \frac{1}{n}\right)^n$, whose limit is not $1$ but [[monotone-convergence#eulers-number|Euler's number]].
:::

Roots are the same law with a fractional exponent, since $\sqrt[b]{x} = x^{1/b}$:

$$
\lim_{n \to \infty} \sqrt[b]{a_n} = \sqrt[b]{\lim_{n \to \infty} a_n} \qquad \text{for } b > 0
$$

The same warning applies. An $n$-th root, where the index appears in the exponent, is outside the scope of this law and has to be handled separately, as [[convergent-sequences|the root sequences]] are.

:::example
$$
\lim_{n \to \infty} \frac{3^n + (-2)^n}{3^n - 2^n}
$$

Factor out the fastest-growing term, $3^n$, from both parts:

$$
\begin{align*}
\frac{3^n + (-2)^n}{3^n - 2^n}
&= \frac{3^n\left(1 + \left(-\frac{2}{3}\right)^n\right)}{3^n\left(1 - \left(\frac{2}{3}\right)^n\right)} \\
&= \frac{1 + \left(-\frac{2}{3}\right)^n}{1 - \left(\frac{2}{3}\right)^n}
\end{align*}
$$

Both bracketed powers have ratio of absolute value $\frac{2}{3} < 1$, so both are [[monotone-convergence#geometric-sequences|null geometric sequences]]. The quotient law then gives

$$
\frac{1 + 0}{1 - 0} = 1
$$
:::

## Squeeze theorem

The laws so far need the limit of every ingredient. The squeeze theorem, also called the sandwich theorem, works in the opposite direction: it extracts a limit for a sequence that is hard to analyse from two easier ones that trap it.

If $(a_n)$ and $(c_n)$ share a limit,

$$
\lim_{n \to \infty} a_n = \lim_{n \to \infty} c_n = L
$$

and a third sequence is caught between them from some index $K$ onwards,

$$
a_n \leq b_n \leq c_n \qquad \text{for all } n \geq K
$$

then $(b_n)$ converges to $L$ as well. The outer sequences close in on $L$, and $b_n$ has nowhere else to go.

![Two sequences converging to the same limit from above and below, with a third sequence trapped between them and forced to the same limit.](../../../assets/limit-laws/squeeze-theorem.png)

:::proof
Let $\varepsilon > 0$. There are indices $N_a$ and $N_c$ past which $|a_n - L| < \varepsilon$ and $|c_n - L| < \varepsilon$. Set $N = \max(N_a, N_c, K)$, so that past $N$ all three facts hold at once.

Subtracting $L$ from the sandwich inequality:

$$
a_n - L \leq b_n - L \leq c_n - L
$$

and the outer two are each within $\varepsilon$ of zero, so

$$
-\varepsilon < a_n - L \leq b_n - L \leq c_n - L < \varepsilon
$$

which is exactly $|b_n - L| < \varepsilon$ for all $n \geq N$.
:::

:::example A bounded numerator over a growing denominator
Take $a_n = \frac{\sin(n)}{n}$. The values of $\sin(n)$ jump around the interval $[-1, 1]$ with no limit of their own, so no limit law applies to them. What is available is the bound $-1 \leq \sin(n) \leq 1$, and dividing by the positive $n$ preserves it:

$$
\frac{-1}{n} \leq \frac{\sin(n)}{n} \leq \frac{1}{n}
$$

Both outer sequences are null, so

$$
\lim_{n \to \infty} \frac{\sin(n)}{n} = 0
$$

The oscillation never stops, it is only divided by something growing.
:::

:::example The largest base wins
$$
\lim_{n \to \infty} \sqrt[n]{5^n + 11^n + 17^n}
$$

Dropping the two smaller terms gives a lower bound, and replacing all three by the largest gives an upper bound:

$$
\sqrt[n]{17^n} \leq \sqrt[n]{5^n + 11^n + 17^n} \leq \sqrt[n]{3 \cdot 17^n}
$$

The left side is exactly $17$. The right side factors as $17 \cdot \sqrt[n]{3}$, and $\sqrt[n]{3} \to 1$, so it also tends to $17$. The squeeze then forces

$$
\lim_{n \to \infty} \sqrt[n]{5^n + 11^n + 17^n} = 17
$$

Under an $n$-th root, a sum of exponentials is decided entirely by its largest base, and the constant factor $3$ washes out.
:::
