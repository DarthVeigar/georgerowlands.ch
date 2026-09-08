---
title: Convergent Sequences
type: concept
created: 2026-08-28
updated: 2026-08-28
tags: [math, theory]
status: draft
sources: ["src:cc7fff6321"]
---

# Convergent Sequences

A [[sequences|sequence]] can be read for patterns: it may be [[sequences#monotonic-sequences|monotonic]], or [[sequences#bounded-sequences|bounded]], or neither. The pattern that matters most is a third one, where the terms settle down towards a single value as the index grows.

Take

$$
a_n = \frac{2n+3}{n}, \qquad n \in \mathbb{N}
$$

| $a_1$ | $a_2$ | $a_3$ | $a_{10}$ | $a_{1000}$ | $a_{100000}$ |
| ----- | ----- | ----- | -------- | ---------- | ------------ |
| 5     | 3.5   | 3     | 2.3      | 2.003      | 2.00003      |

The terms close in on $2$ and never leave again. That value is the **limit** of the sequence, the sequence **converges** to it, and the standard notation records the index running off to infinity:

$$
\lim_{n \to \infty} \frac{2n+3}{n} = 2
$$

A sequence whose terms do not close in on any single value **diverges**. Older texts call the limit the *limes*, which is simply the Latin word for it.

The table is suggestive rather than conclusive. It shows six terms and says nothing about the ones past $a_{100000}$, so the work of this page is to replace "gets closer and closer" with something a proof can use.

## The epsilon-neighbourhood

The device that makes the informal statement precise is a strip drawn around the suspected limit. For $\varepsilon > 0$, the **$\varepsilon$-neighbourhood** (or epsilon strip) of a value is the set of points within distance $\varepsilon$ of it.

![A horizontal strip of half-width epsilon drawn around the limit a. The early terms of the sequence lie outside the strip; from the entry index onwards every term lies inside it.](../../../assets/convergent-sequences/epsilon-neighbourhood.svg)

For a sequence approaching $L$, the indices whose terms lie inside the strip are

$$
\{n \in \mathbb{N} \mid\ |a_n - L| < \varepsilon\}
\qquad \text{equivalently} \qquad
\{n \in \mathbb{N} \mid a_n \in (L-\varepsilon, L+\varepsilon)\}
$$

The index at which the sequence enters the strip for good is the **entry index** or dipping number, written $N_\varepsilon$. Past it, every term stays inside: $a_n \in (L-\varepsilon, L+\varepsilon)$ for all $n \geq N_\varepsilon$.

:::example Computing an entry index
For $a_n = \frac{2n+3}{n}$ and $\varepsilon = 0.1$, solve the inequality that says the term is inside the strip:

$$
\begin{align*}
\left|\frac{2n+3}{n} - 2\right| &< 0.1 \\
\left|\frac{3}{n}\right| &< 0.1 \\
\frac{3}{n} &< 0.1 \\
30 &< n
\end{align*}
$$

So $N_{0.1} = 31$. Checking the neighbouring terms confirms it:

- $a_{29} = \frac{2 \cdot 29 + 3}{29} = 2.1034$
- $a_{30} = \frac{2 \cdot 30 + 3}{30} = 2.1$
- $a_{31} = \frac{2 \cdot 31 + 3}{31} = 2.0968$

The entry index is $31$ and not $30$, because the definition demands a distance strictly less than $0.1$, and $a_{30}$ sits at exactly $0.1$.
:::

This is the definition d'Alembert and Cauchy arrived at. A sequence $(a_n)$ **converges to $L$** when every strip, however thin, is eventually entered and never left:

$$
\forall \varepsilon > 0,\ \exists N_\varepsilon \in \mathbb{N} \ \text{ such that }\ \forall n \geq N_\varepsilon: |a_n - L| < \varepsilon
$$

The order of the quantifiers carries the whole idea. The $\varepsilon$ is chosen by an adversary and can be as small as they like, and only then is $N_\varepsilon$ produced in response. A sequence that needed one fixed $N$ to work for every $\varepsilon$ would have to be constant from that point on.

There is a second, equivalent formulation. A sequence converges to $L$ when, for every $\varepsilon > 0$, only **finitely many** terms lie outside the $\varepsilon$-neighbourhood:

$$
\{n \in \mathbb{N} \mid\ |a_n - L| \geq \varepsilon\}
\qquad \text{equivalently} \qquad
\{n \in \mathbb{N} \mid a_n \notin (L-\varepsilon, L+\varepsilon)\}
$$

is a finite set. The two agree because the outsiders are exactly the indices below $N_\varepsilon$, of which there are finitely many, leaving infinitely many terms inside. The finiteness phrasing is often the more convenient one to argue with, and both are used below.

:::note Divergence to infinity, and null sequences
A real sequence has at most one real number as its limit, and infinity is not a real number. A sequence whose terms grow without bound therefore **diverges**, even though the phrase "converges to infinity" is common. The behaviour still deserves a definition of its own:

$$
\lim_{n \to \infty} a_n = +\infty
\quad \text{if} \quad
\forall T > 0,\ \exists N_T \in \mathbb{N} \ \text{ such that }\ \forall n \geq N_T: a_n > T
$$

Every threshold $T$ is eventually passed and never fallen below again. The case $-\infty$ is defined by asking that $(-a_n)$ diverge to $+\infty$.

A sequence converging to $0$ is a **null sequence**. These are the building blocks for everything that follows, because a general statement $a_n \to L$ is the statement that $a_n - L$ is a null sequence.
:::

## The limit is unique

A sequence cannot approach two different values at once, and the finiteness formulation makes the argument short.

Suppose $(a_n)$ converged to both $L$ and $M$ with $L \neq M$. Choose $\varepsilon = \frac{|L-M|}{2}$, half the gap between them. Then the two strips are disjoint:

$$
(L-\varepsilon, L+\varepsilon) \cap (M-\varepsilon, M+\varepsilon) = \emptyset
$$

![Two epsilon strips drawn around different candidate limits L and M, with the radius set to half the distance between them so the strips do not touch.](../../../assets/convergent-sequences/limit-uniqueness.png)

Convergence to $L$ puts all but finitely many terms inside the strip around $L$. Those terms are then outside the strip around $M$, since the strips do not meet. So infinitely many terms lie outside the strip around $M$, which contradicts convergence to $M$. The two limits cannot both hold, so the limit is unique.

## Convergence implies boundedness

$$
(a_n) \text{ converges} \implies (a_n) \text{ is bounded}
$$

The intuition is that a sequence which settles near a single value cannot also run off to infinity. Only its opening terms are free to be large, and there are finitely many of those.

:::proof
Take $\varepsilon = 1$, so that the set of indices sitting outside the strip

$$
E = \{n \in \mathbb{N} \mid a_n \notin (L-1, L+1)\}
$$

is finite. For every index not in $E$, add and subtract the limit and apply the triangle inequality:

$$
|a_n| = |a_n - L + L| \leq |a_n - L| + |L| < 1 + |L|
$$

The $1$ enters precisely because $\varepsilon$ was set to $1$. That bounds all but finitely many terms. The finitely many exceptions are handled by taking their largest absolute value, which exists because a finite set of reals has a maximum. Setting

$$
M = \max\big(\{|a_n| : n \in E\} \cup \{|L| + 1\}\big)
$$

gives $|a_n| \leq M$ for every $n$, so the sequence is bounded.
:::

The converse fails. The sequence $a_n = (-1)^n$ is bounded between $-1$ and $1$ and converges to nothing, because its terms keep jumping the whole width of that range instead of settling.

![Convergent terms are trapped in a strip of width two around the limit, and only the finitely many terms before the entry index can sit outside it, so a bound covering both parts covers the whole sequence.](../../../assets/convergent-sequences/boundedness.png)

## Worked limits

Every example below argues from the definition directly, producing an explicit entry index. The [[limit-laws]] page then develops the machinery that makes this unnecessary in practice.

:::example Constant sequence
For $a_n = c$ the limit is $c$. The distance to the candidate limit is not merely small, it is zero:

$$
|a_n - c| = |c - c| = 0 < \varepsilon \qquad \text{for all } n \geq 1 \text{ and every } \varepsilon > 0
$$

So any $N_\varepsilon$ at all works, and $\lim_{n \to \infty} c = c$.
:::

:::example Harmonic sequence
The sequence

$$
(a_n)_{n \geq 1} = \frac{1}{n} = 1, \frac{1}{2}, \frac{1}{3}, \dots
$$

is the **harmonic sequence**, whose general form is the reciprocal of an arithmetic progression:

$$
(a_n)_{n \geq 1} = \frac{1}{a + (n-1)d} = \frac{1}{a}, \frac{1}{a+d}, \frac{1}{a+2d}, \dots
$$

with first term $\frac{1}{a}$ and common difference $d$ in the denominator. The case above is $a = 1$, $d = 1$.

To prove $\frac{1}{n} \to 0$, the requirement is $\left|\frac{1}{n} - 0\right| = \frac{1}{n} < \varepsilon$. The [[real-numbers|Archimedean property]] supplies exactly this: for any real $x > 0$ and any real $y$ there is an $n \in \mathbb{N}$ with $y < nx$. Taking $x = \varepsilon$ and $y = 1$ gives an $n$ with $1 < n\varepsilon$, that is $n > \frac{1}{\varepsilon}$.

Choosing $N_\varepsilon = \left\lfloor \frac{1}{\varepsilon} \right\rfloor + 1$ makes $N_\varepsilon > \frac{1}{\varepsilon}$, and then for every $n \geq N_\varepsilon$:

$$
|a_n - 0| = \frac{1}{n} \leq \frac{1}{N_\varepsilon} < \varepsilon
$$

So the harmonic sequence is a null sequence. Concretely, at $\varepsilon = 0.8$ the condition $\frac{1}{N} < 0.8$ gives $N > 1.25$, so $N_{0.8} = 2$, which the terms confirm:

$$
|a_1 - 0| = 1, \qquad |a_2 - 0| = 0.5, \qquad |a_3 - 0| = 0.333, \qquad \dots
$$

The first term misses the strip and every term from the second on lands inside it.
:::

:::example A limit of one
For $(a_n)_{n \geq 1} = \frac{n}{n+1} = \frac{1}{2}, \frac{2}{3}, \frac{3}{4}, \dots$ the terms climb towards $1$. Rearranging the requirement $\left|\frac{n}{n+1} - 1\right| < \varepsilon$:

$$
\begin{align*}
\left|\frac{n}{n+1} - 1\right| &= \left|\frac{n - (n+1)}{n+1}\right| \\
&= \left|\frac{-1}{n+1}\right| \\
&= \frac{1}{n+1} < \varepsilon
\end{align*}
$$

which holds exactly when $n > \frac{1}{\varepsilon} - 1$, and the Archimedean property again supplies such an $n$. At $\varepsilon = 0.1$ this reads $\frac{1}{N+1} < 0.1$, so $N + 1 > 10$ and $N_{0.1} = 10$.
:::

:::example A divergent alternating sequence
$$
(a_n)_{n \geq 1} = (-1)^n = -1, 1, -1, 1, \dots
$$

Consecutive terms are always a distance $2$ apart, and that is what rules out a limit. Suppose the sequence converged to some $L$, and take $\varepsilon = \frac{1}{2}$. Past the entry index, both $a_n$ and $a_{n+1}$ lie within $\frac{1}{2}$ of $L$, so inserting $L$ and applying the triangle inequality:

$$
\begin{align*}
2 &= |a_n - a_{n+1}| \\
&= |a_n - L + L - a_{n+1}| \\
&\leq |a_n - L| + |L - a_{n+1}| \\
&< \tfrac{1}{2} + \tfrac{1}{2} = 1
\end{align*}
$$

which claims $2 < 1$. The contradiction kills the assumption, so the sequence diverges. The step that makes it work is that the entry index condition holds for *all* indices past $N_\varepsilon$, so it covers $a_{n+1}$ as readily as $a_n$.
:::

:::example A divergent arithmetic sequence
$$
(a_n)_{n \geq 1} = n = 1, 2, 3, 4, \dots
$$

This is an arithmetic sequence, one with a constant difference between consecutive terms, here $d = 1$. The general form is $a_n = a_1 + (n-1)d$, and $a_n = 2n + 3$ is another instance with $d = 2$.

Suppose it converged to $L$ and take $\varepsilon = 1$. Then $|n - L| < 1$ for all large $n$, which unpacks to

$$
L - 1 < n < L + 1
$$

confining every large $n$ to an interval of width $2$ around a fixed number. The naturals are unbounded, so no such $L$ exists and the sequence diverges.
:::

:::example The $n$-th root of a constant
For $a > 0$,

$$
\lim_{n \to \infty} \sqrt[n]{a} = 1
$$

At $a = 1$ every term is $1$. For $a > 1$, set $b_n = \sqrt[n]{a} - 1$, which is non-negative because $\sqrt[n]{a} > 1$. Then [[monotone-convergence#bernoullis-inequality|Bernoulli's inequality]] gives

$$
1 + n b_n \leq (1 + b_n)^n = a
$$

and rearranging traps $b_n$ between two null sequences:

$$
0 \leq b_n \leq \frac{a-1}{n}
$$

The right-hand side is a multiple of the harmonic sequence and so tends to $0$, which forces $b_n \to 0$ by the [[limit-laws#squeeze-theorem|squeeze theorem]], and therefore $\sqrt[n]{a} \to 1$.

For $0 < a < 1$ set $c = \frac{1}{a} > 1$ and reuse the result just proved:

$$
1 = \lim_{n \to \infty} \sqrt[n]{c} = \lim_{n \to \infty} \sqrt[n]{\frac{1}{a}} = \lim_{n \to \infty} \frac{1}{\sqrt[n]{a}} = \frac{1}{\lim_{n \to \infty} \sqrt[n]{a}}
$$

so $\lim_{n \to \infty} \sqrt[n]{a} = 1$ here too, and the result holds for every $a > 0$.
:::

:::example The $n$-th root of $n$
$$
\lim_{n \to \infty} \sqrt[n]{n} = 1
$$

The tempting argument is that $\sqrt[n]{n} = n^{1/n}$ has an exponent tending to $0$, so the whole thing tends to $n^0 = 1$. That reasoning is not sound, because the base is growing at the same time as the exponent shrinks, and neither effect can be taken in isolation.

One correct route rewrites the term through the exponential:

$$
n^{\frac{1}{n}} = e^{\ln\left(n^{\frac{1}{n}}\right)} = e^{\frac{\ln(n)}{n}}
$$

and $\frac{\ln n}{n} \to 0$ because the logarithm grows more slowly than $n$, which [[lhopitals-rule|L'Hôpital's rule]] confirms. The exponent tends to $0$, so the term tends to $e^0 = 1$.

The definition also settles it directly. The requirement $\left|n^{1/n} - 1\right| < \varepsilon$ rearranges to

$$
(1-\varepsilon)^n < n < (1+\varepsilon)^n
$$

and the right-hand inequality is the one that bites. Expanding with the binomial theorem and keeping only the third term, all terms being non-negative:

$$
(1+\varepsilon)^n = 1 + n\varepsilon + \frac{n(n-1)}{2}\varepsilon^2 + \dots + \varepsilon^n \geq \frac{n(n-1)}{2}\varepsilon^2
$$

So it is enough to have $n < \frac{n(n-1)}{2}\varepsilon^2$, and dividing by $n$:

$$
\begin{align*}
2 &< (n-1)\varepsilon^2 \\
\frac{2}{\varepsilon^2} + 1 &< n
\end{align*}
$$

Choosing $N_\varepsilon = \left\lceil \frac{2}{\varepsilon^2} + 1 \right\rceil$ therefore works for every $\varepsilon > 0$.
:::

:::example Removing a root by conjugation
$$
\lim_{n \to \infty} \left(\sqrt{n^2 + 3n} - n\right)
$$

Both parts grow without bound, so the difference is not decided by inspection. Multiplying by the conjugate over itself, which is multiplication by $1$, moves the root into the denominator where it can be tamed:

$$
\begin{align*}
\sqrt{n^2+3n} - n &= \frac{\sqrt{n^2+3n} - n}{1} \cdot \frac{\sqrt{n^2+3n} + n}{\sqrt{n^2+3n} + n} \\
&= \frac{(n^2 + 3n) - n^2}{\sqrt{n^2+3n} + n} \\
&= \frac{3n}{\sqrt{n^2\left(1 + \frac{3}{n}\right)} + n} \\
&= \frac{3n}{n\sqrt{1 + \frac{3}{n}} + n} \\
&= \frac{3}{\sqrt{1 + \frac{3}{n}} + 1}
\end{align*}
$$

What remains is $\frac{3}{K+1}$ with $K = \lim_{n \to \infty} \sqrt{1 + \frac{3}{n}}$, and the same conjugation trick evaluates $K$:

$$
\begin{align*}
\left|\sqrt{1 + \tfrac{3}{n}} - 1\right| &= \left|\frac{\left(1 + \frac{3}{n}\right) - 1}{\sqrt{1 + \frac{3}{n}} + 1}\right| \\
&= \frac{3}{n\left(\sqrt{1 + \frac{3}{n}} + 1\right)}
\end{align*}
$$

The absolute value can be dropped because numerator and denominator are both positive for $n \geq 1$. Since $\sqrt{1 + \frac{3}{n}} \geq 1$, the bracket is at least $2$ and the whole denominator is at least $2n$, giving

$$
\left|\sqrt{1 + \tfrac{3}{n}} - 1\right| \leq \frac{3}{2n} < \varepsilon
\qquad \text{whenever} \qquad
n > \frac{3}{2\varepsilon}
$$

So $N_\varepsilon = \left\lceil \frac{3}{2\varepsilon} \right\rceil$ works and $K = 1$. Substituting back:

$$
\lim_{n \to \infty} \left(\sqrt{n^2+3n} - n\right) = \frac{3}{1+1} = \frac{3}{2}
$$

The limit is a finite non-zero number, so the $\sqrt{n^2+3n}$ term outruns $n$, but only by a constant.
:::

:::example A difference of roots
$$
\lim_{n \to \infty} \left(\sqrt{n} - \sqrt{n+1}\right)
$$

The guess is $0$, since the $+1$ should stop mattering once $n$ is large. Conjugating confirms it:

$$
\begin{align*}
\sqrt{n} - \sqrt{n+1} &= \frac{\left(\sqrt{n} - \sqrt{n+1}\right)\left(\sqrt{n} + \sqrt{n+1}\right)}{\sqrt{n} + \sqrt{n+1}} \\
&= \frac{n - (n+1)}{\sqrt{n} + \sqrt{n+1}} \\
&= \frac{-1}{\sqrt{n} + \sqrt{n+1}}
\end{align*}
$$

Taking absolute values and shrinking the denominator to $\sqrt n + \sqrt n$ enlarges the fraction, which is the direction a bound needs:

$$
\left|\sqrt{n} - \sqrt{n+1}\right| = \frac{1}{\sqrt{n} + \sqrt{n+1}} \leq \frac{1}{2\sqrt{n}} < \varepsilon
$$

The last inequality holds when $\sqrt n > \frac{1}{2\varepsilon}$, that is $n > \frac{1}{4\varepsilon^2}$, so $N_\varepsilon = \left\lceil \frac{1}{4\varepsilon^2} \right\rceil$ works and the limit is $0$.
:::
