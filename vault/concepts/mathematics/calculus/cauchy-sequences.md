---
title: Cauchy Sequences
type: concept
created: 2026-08-28
updated: 2026-08-28
tags: [math, theory]
status: draft
sources: ["src:cc7fff6321"]
---

# Cauchy Sequences

Every convergence test so far needs something the sequence itself does not supply. The [[convergent-sequences|epsilon definition]] needs the limit named in advance, and [[monotone-convergence|monotone convergence]] needs monotonicity, which most sequences lack. Cauchy's criterion needs neither. It decides convergence from the terms alone, by asking whether they draw together rather than whether they draw towards anything.

A sequence is a **Cauchy sequence** when its terms eventually all lie within $\varepsilon$ of *each other*:

$$
\forall \varepsilon > 0,\ \exists N_\varepsilon \in \mathbb{N} \ \text{ such that }\ \forall n, m \geq N_\varepsilon: |a_n - a_m| < \varepsilon
$$

The criterion is that this is equivalent to convergence:

$$
(a_n) \text{ is Cauchy} \iff (a_n) \text{ converges}
$$

Read backwards it is a divergence test: a sequence that is not Cauchy does not converge, which is often the easier thing to check.

The quantifier over *both* $n$ and $m$ is the whole content. Requiring only consecutive terms to draw together, $|a_{n+1} - a_n| \to 0$, is [[limit-laws#shifting-the-index|strictly weaker and does not imply convergence]]: the steps of $\sqrt n$ shrink to zero while the sequence runs off to infinity. Cauchy's condition rules that out by constraining every pair of late terms at once, not just neighbouring ones.

:::proof Convergence implies Cauchy
Suppose $a_n \to L$. Given $\varepsilon > 0$, apply the definition with tolerance $\frac{\varepsilon}{2}$ to get an $N$ with $|a_n - L| < \frac{\varepsilon}{2}$ for all $n \geq N$. For any two indices $n, m \geq N$, insert the limit and use the triangle inequality:

$$
\begin{align*}
|a_m - a_n| &= |a_m - L + L - a_n| \\
&\leq |a_m - L| + |L - a_n| \\
&< \frac{\varepsilon}{2} + \frac{\varepsilon}{2} = \varepsilon
\end{align*}
$$

Terms close to a common limit are close to each other.
:::

The converse direction, that every Cauchy sequence converges, is the deeper half. It is false over the rationals, where a Cauchy sequence of decimal approximations to $\sqrt 2$ has no rational limit to converge to, so it cannot be proved from the definition alone. It is a statement about the completeness of the [[real-numbers|real numbers]], and the usual route runs through Bolzano-Weierstrass below.

Cauchy sequences are bounded. The converse fails, as it must: if boundedness implied Cauchy then it would imply convergence, and $(-1)^n$ is bounded without converging.

:::example The harmonic sequence is Cauchy
For $a_n = \frac{1}{n}$ and any $m, n \geq N$, both terms lie in $\left(0, \frac{1}{N}\right]$, so their distance is smaller than the width of that interval:

$$
\left|\frac{1}{n} - \frac{1}{m}\right| \leq \frac{1}{N}
$$

Choosing $N > \frac{1}{\varepsilon}$ makes this smaller than $\varepsilon$, so the sequence is Cauchy. It is a check that never mentions the limit $0$, which is the point of the criterion.
:::

## Subsequences

A **subsequence** is what remains after deleting terms from a sequence while keeping the survivors in their original order, and keeping infinitely many of them.

Formally, a subsequence of $(a_n)$ is built from a strictly increasing index function $k: \mathbb{N} \to \mathbb{N}$, and is the composition of that with the sequence:

$$
b_n = a_{k(n)} \qquad \text{for all } n \in \mathbb{N}
$$

Strict increase is what enforces both conditions at once. It preserves order, and because a strictly increasing function on the naturals satisfies $k(n) \geq n$, it can never stall on a finite set.

:::example
From $a_n = n$, that is $(1, 2, 3, 4, \dots)$, taking every second term gives the subsequence $(2, 4, 6, 8, \dots)$ with $k(n) = 2n$.

The list $(4, 2, 6, 8, \dots)$ is not a subsequence, because it reorders terms rather than only deleting them.
:::

:::example Two subsequential limits
For $a_n = (-1)^n + \frac{1}{n}$, the even indices $k(n) = 2n$ give

$$
b_n = a_{2n} = 1 + \frac{1}{2n} \longrightarrow 1
$$

and the odd indices $k(n) = 2n+1$ give

$$
c_n = a_{2n+1} = -1 + \frac{1}{2n+1} \longrightarrow -1
$$

So the sequence has two subsequential limits, $1$ and $-1$. These are exactly its [[limit-superior-and-inferior|limit superior and limit inferior]].
:::

## The Bolzano-Weierstrass theorem

Every bounded sequence of real numbers has a convergent subsequence.

A bounded sequence may fail to converge, but it cannot escape, and infinitely many terms crowded into a finite interval must pile up somewhere. Extracting the terms that pile up gives the convergent subsequence.

:::proof
Let $(a_n)$ be bounded, so $m \leq a_n \leq M$ for all $n$. Build a nested sequence of closed intervals, each containing infinitely many terms and each half the width of the last:

1. Start with $I_1 = [m, M]$.
2. Bisect $I_1$. At least one half must contain infinitely many terms, since the two halves together contain all of them and there are infinitely many. Call that half $I_2$.
3. Repeat: bisect $I_k$ and take a half containing infinitely many terms as $I_{k+1}$.

This gives $I_1 \supseteq I_2 \supseteq \dots$ with widths $\frac{M-m}{2^{k-1}} \to 0$. Completeness of the reals makes the intersection of such a nest non-empty, and the shrinking widths make it a single point $L$.

Picking one term from each interval, with strictly increasing indices, which is possible because each interval holds infinitely many, produces a subsequence converging to $L$.
:::

Combining this with the limit superior and inferior, the limit of any convergent subsequence of a bounded sequence lies in the band between them:

$$
\liminf_{n \to \infty} a_n \leq \lim_{k \to \infty} b_k \leq \limsup_{n \to \infty} a_n
$$

## The subsequence criterion

If a sequence converges to $L$, then every subsequence of it converges to $L$.

Convergence is a statement about all sufficiently late terms, so any infinite sample of them, taken in order, inherits it. Nothing a subsequence can select escapes the eventual behaviour of the whole.

:::proof
Let $\varepsilon > 0$ and take $N$ with $|a_n - L| < \varepsilon$ for all $n \geq N$. For a subsequence $b_n = a_{k(n)}$ with $k$ strictly increasing, $k(n) \geq n$, so $n \geq N$ gives $k(n) \geq N$ and therefore

$$
|b_n - L| = |a_{k(n)} - L| < \varepsilon
$$

The same $N$ works for every subsequence at once.
:::

The contrapositive is the useful form: a sequence with two subsequences converging to different values cannot converge.

:::example Subsequences of the harmonic sequence
$a_n = \frac{1}{n}$ converges to $0$, so every subsequence must too. Taking $k(n) = 2n$ gives $\frac{1}{2n} \to 0$, and taking $k(n) = n^2$ gives $\frac{1}{n^2} \to 0$, as promised.
:::

:::example Three subsequences, three limits
Define, for $k \geq 1$, so that the sequence is specified from $n = 4$ onwards:

$$
a_n = \begin{cases}
1 + \sqrt{\dfrac{k}{12k+1}} & \text{if } n = 3k+1 \\[6pt]
\dfrac{5k^3 + k}{k^3 + 1} & \text{if } n = 3k+2 \\[6pt]
\dfrac{(-1)^k}{k} & \text{if } n = 3k+3
\end{cases}
$$

Each residue class gives a subsequence with its own limit:

$$
\begin{align*}
a_{3k+1} &= 1 + \sqrt{\frac{k}{12k+1}} \longrightarrow 1 + \sqrt{\frac{1}{12}} \\
a_{3k+2} &= \frac{5k^3 + k}{k^3 + 1} = \frac{5 + \frac{1}{k^2}}{1 + \frac{1}{k^3}} \longrightarrow 5 \\
a_{3k+3} &= \frac{(-1)^k}{k} \longrightarrow 0
\end{align*}
$$

Three different limits, so $(a_n)$ diverges.

It is still bounded, which is worth checking separately. The largest subsequential limit is $5$ and that subsequence approaches it from below, the first subsequence stays under $1.29$, and the third never drops below $-1$. So the limit superior and inferior exist, and they are $5$ and $-1$.
:::

The criterion also runs in reverse when the subsequences between them exhaust the sequence. If the even-indexed and odd-indexed subsequences both converge to the same $L$, then the whole sequence converges to $L$, because every term belongs to one of the two and both are eventually within $\varepsilon$ of $L$. More generally, if every subsequence converges to $L$ then so does the sequence.

:::example Odd and even halves agreeing
$$
a_n = \frac{1}{n} + (-1)^n \cdot \frac{1}{n}
$$

The two halves behave quite differently and still agree in the limit:

$$
b_k = a_{2k} = \frac{1}{2k} + \frac{1}{2k} = \frac{1}{k} \longrightarrow 0
$$

$$
c_k = a_{2k+1} = \frac{1}{2k+1} - \frac{1}{2k+1} = 0 \longrightarrow 0
$$

Both converge to $0$, so $(a_n)$ converges to $0$. Directly, the sequence is $\frac{2}{n}$ at even indices and $0$ at odd ones, and both descriptions tend to $0$.
:::

:::example Subsequences of the sequence defining $e$
Since $a_n = \left(1 + \frac{1}{n}\right)^n$ converges to [[monotone-convergence#eulers-number|Euler's number]], the criterion hands over infinitely many further limits for free:

$$
\left(1 + \frac{1}{2n}\right)^{2n} \longrightarrow e
\qquad\qquad
\left(1 + \frac{1}{n^2}\right)^{n^2} \longrightarrow e
$$

Neither needs its own argument.
:::

## Reordering a sequence

A subsequence deletes terms and keeps the order. The opposite move keeps every term and changes the order, and convergence survives that too.

A **permutation** of the indices is a bijection $\sigma: \mathbb{N} \to \mathbb{N}$, and reordering $(a_n)$ by it gives $(a_{\sigma(n)})$. If $a_n \to L$, then

$$
\lim_{n \to \infty} a_{\sigma(n)} = L
$$

:::proof
Let $\varepsilon > 0$ and take $N$ with $|a_n - L| < \varepsilon$ for all $n \geq N$.

Because $\sigma$ is a bijection, each of the indices $1, \dots, N-1$ is hit exactly once, so only finitely many $n$ have $\sigma(n) < N$. Let $M$ exceed all of them. Then $n \geq M$ forces $\sigma(n) \geq N$, and

$$
|a_{\sigma(n)} - L| < \varepsilon
$$
:::

The result is more delicate than it looks, and it does not extend to [[convergent-series|series]]. Reordering the *terms* of a conditionally convergent series can change its sum to any value at all, which is the Riemann rearrangement theorem. The difference is that a series reorders terms that are then accumulated, so the partial sums are not a reordering of the original partial sums.
