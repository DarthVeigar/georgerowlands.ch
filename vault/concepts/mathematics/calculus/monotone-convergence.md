---
title: Monotone Convergence
type: concept
created: 2026-08-28
updated: 2026-08-28
tags: [math, theory]
status: draft
sources: ["src:cc7fff6321"]
---

# Monotone Convergence

Proving a limit from the [[convergent-sequences|epsilon definition]] requires knowing the limit in advance, since the definition asks how close the terms get to a specific $L$. The monotone convergence theorem breaks that circle. It certifies that a limit exists from two properties of the sequence alone, without naming the value.

The theorem: a sequence that is monotonically increasing and bounded above converges, and so does one that is monotonically decreasing and bounded below.

$$
(a_n) \text{ monotone} \ \land\ (a_n) \text{ bounded} \implies (a_n) \text{ converges}
$$

The picture is a sequence climbing steadily while a ceiling stops it from climbing forever. It cannot turn back, because it is increasing, and it cannot rise past the bound, so the only remaining option is to settle.

![A monotonically increasing sequence pressed up against an upper bound, its terms accumulating just below the ceiling.](../../../assets/monotone-convergence/monotone-convergence.jpg)

The theorem also says what the limit is. For an increasing sequence bounded above it is the [[supremum-and-infimum|supremum]] of the set of terms, and for a decreasing sequence bounded below it is the infimum:

$$
\lim_{n \to \infty} a_n = \sup\{a_n \mid n \geq 1\}
\qquad\qquad
\lim_{n \to \infty} a_n = \inf\{a_n \mid n \geq 1\}
$$

:::proof
Take $(a_n)$ [[sequences#monotonic-sequences|monotonically increasing]] and bounded above, so $a_n \leq a_{n+1}$ for all $n$ and some $c$ bounds every term. The decreasing case is the mirror image.

Boundedness above guarantees that the supremum $s = \sup\{a_n \mid n \geq 1\}$ exists, which is the completeness of the [[real-numbers|reals]] doing the real work.

Let $\varepsilon > 0$. Because $s$ is the *smallest* upper bound, $s - \varepsilon$ is not an upper bound, so some term exceeds it: there is an index $N_\varepsilon$ with $a_{N_\varepsilon} > s - \varepsilon$.

Monotonicity now propagates that single fact to every later term, and the supremum caps them from above:

$$
s - \varepsilon < a_{N_\varepsilon} \leq a_n \leq s < s + \varepsilon \qquad \text{for all } n \geq N_\varepsilon
$$

Subtracting $s$ across the chain gives $-\varepsilon < a_n - s < \varepsilon$, that is $|a_n - s| < \varepsilon$ for all $n \geq N_\varepsilon$. So the sequence converges to $s$.
:::

The converse fails. A convergent sequence need not be monotonic: $a_n = (-1)^n \frac{1}{n}$ converges to $0$ while its terms alternate in sign at every step, so it is neither increasing nor decreasing. Monotonicity plus boundedness is sufficient for convergence, never necessary.

## Geometric sequences

The theorem earns its keep on a family that appears everywhere. For $b \in \mathbb{Z}$ and $q \in \mathbb{R}$ consider

$$
(a_n)_{n \geq 1} = n^b q^n
$$

The claim is that the exponential factor beats the polynomial one whenever $|q| < 1$:

$$
\lim_{n \to \infty} n^b q^n = 0 \qquad \text{for } 0 \leq q < 1
$$

At $q = 0$ every term is zero. For $0 < q < 1$ the argument runs through the theorem. Writing the next term in terms of the current one:

$$
\begin{align*}
a_{n+1} &= (n+1)^b q^{n+1} \\
&= \frac{(n+1)^b}{n^b} \cdot n^b q^n \cdot q \\
&= \left(\frac{n+1}{n}\right)^b \cdot a_n \cdot q \\
&= \left(1 + \frac{1}{n}\right)^b \cdot a_n \cdot q
\end{align*}
$$

So each term is the previous one multiplied by $\left(1 + \frac{1}{n}\right)^b q$. The first factor tends to $1$ by the [[limit-laws#powers-and-roots|power law]], which leaves a multiplier tending to $q < 1$, and repeated multiplication by something less than one drives the sequence to zero.

Making that precise, $\left(1 + \frac{1}{n}\right)^b \to 1$ means that for any $\varepsilon > 0$ the inequality $\left|\left(1 + \frac{1}{n}\right)^b - 1\right| < \varepsilon$ holds eventually. Choosing the particular tolerance $\varepsilon = \frac{1}{q} - 1$, which is positive exactly because $q < 1$:

$$
\left(1 + \frac{1}{n}\right)^b - 1 < \frac{1}{q} - 1
\qquad \Longrightarrow \qquad
\left(1 + \frac{1}{n}\right)^b < \frac{1}{q}
$$

and therefore, past that index,

$$
a_{n+1} = \left(1 + \frac{1}{n}\right)^b \cdot a_n \cdot q < \frac{1}{q} \cdot a_n \cdot q = a_n
$$

The sequence is eventually decreasing, and it is bounded below by $0$ because $q > 0$ makes every term positive. The monotone convergence theorem applies, so a limit $L$ exists.

Naming the limit uses the [[limit-laws#shifting-the-index|index shift]]: $(a_{n+1})$ has the same limit as $(a_n)$, so both sides of the recurrence can be sent to the limit at once:

$$
\begin{align*}
L &= \lim_{n \to \infty} \left(1 + \frac{1}{n}\right)^b \cdot \lim_{n \to \infty} a_n \cdot q \\
L &= 1 \cdot L \cdot q \\
L(1 - q) &= 0
\end{align*}
$$

Since $q \neq 1$, the factor $1 - q$ is non-zero and $L = 0$.

The full behaviour of $n^b q^n$ across the range of $q$ is worth recording, because the polynomial factor decides the boundary cases that the exponential factor cannot:

- $|q| < 1$: the sequence converges to $0$ for every $b$, exponential decay beating polynomial growth.
- $q = 1$: the sequence is $n^b$, which diverges to $+\infty$ for $b > 0$, is constantly $1$ for $b = 0$, and converges to $0$ for $b < 0$.
- $q = -1$: the sequence is $(-1)^n n^b$, which converges to $0$ for $b < 0$, alternates between $-1$ and $1$ for $b = 0$, and alternates with unbounded magnitude for $b > 0$. Only the $b < 0$ case converges.
- $|q| > 1$: the magnitude $|n^b q^n|$ grows without bound for every $b$. For $q > 1$ the sequence diverges to $+\infty$, and for $q < -1$ it alternates in sign while growing, so it tends to neither $+\infty$ nor $-\infty$.

Dropping the polynomial factor leaves $a_n = q^n$, the **geometric sequence**. The form more common in the literature names the first term and the ratio explicitly:

$$
(a_n)_{n \geq 1} = a_1 r^{n-1}
$$

with $a_1$ the first term and $r$ the **common ratio**. Setting $a_1 = q$ and $r = q$ recovers $q^n$. Written out, each term is the previous one multiplied by $r$:

$$
a_1,\ a_1 r,\ a_1 r^2,\ a_1 r^3,\ \dots
$$

![Nested squares, each a fixed proportion of the one before, so successive areas form a geometric sequence.](../../../assets/monotone-convergence/geometric-sequence.webp)

Read as areas, the ratio makes the behaviour obvious: each step multiplies by the same factor, so a geometric progression is exponential growth or decay, where an [[series#arithmetic-series|arithmetic progression]] is linear.

The most consequential case sets $q = \frac{1}{r}$ with $r > 1$, so that $|q| < 1$ and the limit is zero:

$$
\lim_{n \to \infty} \frac{n^b}{r^n} = 0 \qquad \text{for } r > 1
$$

Exponential growth outpaces polynomial growth so completely that the ratio vanishes, whatever the degree $b$. This is the fact underneath the gap between polynomial-time and exponential-time algorithms in [[computational-complexity|complexity analysis]]: no polynomial, however high its degree, keeps up with an exponential.

## Bernoulli's inequality

The estimate used repeatedly above compares compound growth with simple growth. For $n \in \mathbb{N}$ and $x \geq -1$:

$$
(1+x)^n \geq 1 + nx
$$

Increasing a quantity by a proportion $x$ a total of $n$ times gives at least as much as adding $n$ lots of $x$ once. Multiplicative growth matches or beats additive growth, and the restriction $x \geq -1$ keeps the base $1+x$ non-negative, which is what allows the inequality to be multiplied through in the induction step.

:::proof
By [[mathematical-induction|induction]] on $n$.

The base case $n = 1$ is an equality, $(1+x)^1 = 1 + x$.

For the step, assume $(1+x)^k \geq 1 + kx$ and multiply both sides by $1 + x$, which is non-negative because $x \geq -1$ and therefore preserves the inequality:

$$
\begin{align*}
(1+x)^{k+1} &= (1+x)^k (1+x) \\
&\geq (1 + kx)(1 + x) \\
&= 1 + x + kx + kx^2 \\
&= 1 + (k+1)x + kx^2 \\
&\geq 1 + (k+1)x
\end{align*}
$$

The last step drops $kx^2$, which is non-negative for $k \geq 0$ whatever the sign of $x$.
:::

## Euler's number

Some constants keep reappearing across unrelated parts of mathematics. One is $\pi = 3.14159\dots$, the ratio of a circle's circumference to its diameter. Another is **Euler's number** $e = 2.71828\dots$, the base of the natural logarithm $\ln(x)$. Where it comes from is less obvious than $\pi$, and compound interest is one honest answer.

Suppose a bank pays 100% interest per year on a single coin. Left for a year, the coin becomes $(1+1) = 2$ coins.

Now let the interest be paid more often, each instalment being a proportionate share compounded on what is already there:

- twice a year: $\left(1 + \frac{1}{2}\right)^2 = 2.25$
- monthly: $\left(1 + \frac{1}{12}\right)^{12} \approx 2.613$
- daily: $\left(1 + \frac{1}{365}\right)^{365} \approx 2.714$

The total keeps rising, and it rises by less each time. Compounding more often adds something, but not without limit:

$$
\lim_{n \to \infty} \left(1 + \frac{1}{n}\right)^n = e
$$

The two effects in the expression pull against each other. The base $1 + \frac{1}{n}$ falls towards $1$ while the exponent $n$ grows, and neither wins outright, which is why the [[limit-laws#powers-and-roots|power law]] does not apply and the limit is a new constant rather than $1$. Continuous compounding at 100% multiplies the money by $e$, not by infinity.
