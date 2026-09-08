---
title: Limit Superior and Inferior
type: concept
created: 2026-08-28
updated: 2026-08-29
tags: [math, theory]
status: draft
sources: ["src:cc7fff6321"]
---

# Limit Superior and Inferior

A bounded sequence need not converge, and when it does not, saying only that "the limit does not exist" throws away everything the sequence was doing. The limit superior and limit inferior recover that information. They always exist for a bounded sequence, they mark out the band the sequence eventually oscillates within, and they collapse to the ordinary limit exactly when the sequence converges.

The construction runs [[monotone-convergence|monotone convergence]] on two auxiliary sequences built from the tails of the original one. For a bounded $(a_n)$ define, for every $n \geq 1$,

$$
b_n = \inf\{a_k \mid k \geq n\}
\qquad\qquad
c_n = \sup\{a_k \mid k \geq n\}
$$

Each looks at the sequence from index $n$ onwards and records the floor and the ceiling of that tail. Boundedness of $(a_n)$ is what guarantees both the [[supremum-and-infimum|infimum and supremum]] exist for every $n$.

## The two sequences are monotonic

The tail sets shrink as $n$ grows, since each drops one more term from the front:

$$
\{a_k \mid k \geq n+1\} \subseteq \{a_k \mid k \geq n\}
$$

For nested sets $A \subseteq B$ the general facts are

$$
\sup A \leq \sup B
\qquad\qquad
\inf A \geq \inf B
$$

because a smaller set offers fewer candidates: removing elements can only lower the ceiling or raise the floor, never the other way. Applying this to the shrinking tails:

$$
b_n \leq b_{n+1}
\qquad\qquad
c_n \geq c_{n+1}
$$

So $(b_n)$ is monotonically increasing and $(c_n)$ is monotonically decreasing. Both are bounded, since they live inside the bounds of $(a_n)$, so both converge by the monotone convergence theorem. Those limits are the **limes superior** and **limes inferior** of the original sequence:

$$
\begin{align*}
\limsup_{n \to \infty} a_n &= \lim_{n \to \infty} c_n \\
\liminf_{n \to \infty} a_n &= \lim_{n \to \infty} b_n
\end{align*}
$$

They are the largest and smallest values the sequence keeps returning to. The limit superior behaves like an upper bound the sequence approaches infinitely often but does not permanently exceed, and the limit inferior like the matching lower one.

![The upper auxiliary sequence descending onto the limit superior while the lower one rises to the limit inferior, the original sequence oscillating between them.](../../../assets/limit-superior-and-inferior/limsup-liminf.png)

Since $\inf \leq \sup$ holds for each tail, $b_n \leq c_n$ for every $n$, and the ordering survives the limit:

$$
\liminf_{n \to \infty} a_n \leq \limsup_{n \to \infty} a_n
$$

:::example Watching the tails
Take $a_n = (-1)^n \left(1 + \frac{1}{n}\right)$, whose first terms are $-2,\ 1.5,\ -1.333,\ 1.25,\ \dots$. It is bounded between $-2$ and $2$ and does not converge.

The infima of the tails:

$$
\begin{align*}
b_1 &= \inf\{-2, 1.5, -1.333, 1.25, \dots\} = -2 \\
b_2 &= \inf\{1.5, -1.333, 1.25, -1.2, \dots\} = -1.333 \\
b_3 &= \inf\{-1.333, 1.25, -1.2, \dots\} = -1.333 \\
b_4 &= \inf\{1.25, -1.2, \dots\} = -1.2
\end{align*}
$$

and the suprema:

$$
\begin{align*}
c_1 &= \sup\{-2, 1.5, -1.333, 1.25, \dots\} = 1.5 \\
c_2 &= \sup\{1.5, -1.333, 1.25, -1.2, \dots\} = 1.5 \\
c_3 &= \sup\{-1.333, 1.25, -1.2, \dots\} = 1.25 \\
c_4 &= \sup\{1.25, -1.2, \dots\} = 1.25
\end{align*}
$$

The values $-2, -1.333, -1.333, -1.2$ climb and $1.5, 1.5, 1.25, 1.25$ fall, exactly as the monotonicity above predicts. Continuing, $\liminf a_n = -1$ and $\limsup a_n = 1$.
:::

## Deciding convergence

The two limits give a convergence test. If the ceiling and the floor of the tails meet, the sequence between them has nowhere left to go.

$$
\text{For bounded } (a_n): \quad
\limsup_{n \to \infty} a_n = \liminf_{n \to \infty} a_n = L
\iff
\lim_{n \to \infty} a_n = L
$$

Boundedness is needed for the statement to mean anything. Without it both quantities can run off to infinity together, agreeing on a value that is not a limit.

:::proof
Suppose both tend to the same $L$. Given $\varepsilon > 0$, past some index both auxiliary sequences are within $\varepsilon$ of $L$, and each term of the original sequence is caught between them by the definitions of infimum and supremum:

$$
L - \varepsilon < b_n \leq a_n \leq c_n < L + \varepsilon
$$

which is $|a_n - L| < \varepsilon$, so $a_n \to L$.

Conversely, suppose $a_n \to L$. Given $\varepsilon > 0$ there is an $N$ past which every term lies in $(L - \varepsilon, L + \varepsilon)$. For $n \geq N$ the whole tail lies in that interval, so its infimum and supremum do too, giving $L - \varepsilon \leq b_n \leq c_n \leq L + \varepsilon$. Both auxiliary sequences are therefore within $\varepsilon$ of $L$ past $N$, so both converge to $L$.
:::

:::example A sequence that fails the test
Take $a_n = (-1)^n + \frac{1}{n}$, bounded with $-1 \leq a_n \leq 2$.

The odd-indexed terms are $-1 + \frac{1}{n}$, decreasing towards $-1$ from above without reaching it, so every tail has infimum exactly $-1$, giving $b_n = -1$ for all $n$ and $\liminf a_n = -1$. The infimum is not attained by any term, which is precisely why an infimum rather than a minimum is the right tool.

The even-indexed terms are $1 + \frac{1}{n}$, decreasing towards $1$ from above, and each is the largest remaining term of its tail:

$$
c_{2n} = 1 + \frac{1}{2n}
\qquad\qquad
c_{2n+1} = 1 + \frac{1}{2n+2}
$$

so $\limsup a_n = 1$.

Since $-1 \neq 1$, the sequence does not converge, and the two values report what it does instead: it settles into oscillation between $-1$ and $1$.
:::

The test also connects to subsequences. Every convergent subsequence of a bounded sequence has its limit trapped in the band, so for a convergent subsequence $(b_k)$ of $(a_n)$:

$$
\liminf_{n \to \infty} a_n \leq \lim_{k \to \infty} b_k \leq \limsup_{n \to \infty} a_n
$$

and by [[cauchy-sequences#the-bolzano-weierstrass-theorem|Bolzano-Weierstrass]] at least one such subsequence exists. The limit superior and inferior are in fact the largest and smallest of all these subsequential limits, which is the other standard way to define them.
