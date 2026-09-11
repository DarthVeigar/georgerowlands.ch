---
title: Exponentials and Logarithms
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [math, reference]
status: draft
sources: ["src:4b2b6ba0da"]
---

# Exponentials and Logarithms

> A reference sheet. Every identity here is used somewhere in this vault, usually to turn a product into a sum.

## Exponent rules

$$
a^1 = a, \qquad a^0 = 1 \quad \text{for } a \neq 0
$$

$0^0$ is defined as $1$ in some contexts, most usefully in combinatorics and power series where it makes $\sum_k c_k x^k$ behave at $x = 0$, and left undefined in others.

$$
\begin{align*}
a^b \cdot a^c &= a^{b+c} \\
\frac{a^b}{a^c} &= a^{b-c} \\
(a^b)^c &= a^{b \cdot c} \\
(a \cdot b)^c &= a^c \cdot b^c \\
\left(\frac{a}{b}\right)^c &= \frac{a^c}{b^c} \\
a^{-b} &= \frac{1}{a^b} \\
a^{\frac{b}{c}} &= \sqrt[c]{a^b}
\end{align*}
$$

The first is the one all the others come from: **adding exponents multiplies**. Negative exponents and fractional exponents are the unique extensions that keep that rule true.

:::note A typo in the source's product rule
It writes $(ab)^c = a^b \cdot b^c$, with $b$ in the first exponent. Both exponents are $c$: the rule distributes the same power over a product.
:::

## Logarithms

> The logarithm of $b$ to base $a$ is the power $a$ must be raised to in order to give $b$. It answers "$a$ to the power of what gives $b$?"

$$
\log_a b = c \iff a^c = b
$$

This is why the base must satisfy $a > 0$ and $a \neq 1$, and the argument $b > 0$: a base of $1$ gives $1$ whatever the exponent, so nothing could be inverted, and no real power of a positive base is ever negative or zero.

$$
\begin{align*}
\log_a a &= 1 \\
\log_a a^b &= b \\
a^{\log_a b} &= b \\
\log_a 1 &= 0
\end{align*}
$$

The last follows from the second with $b = 0$: whatever the base, the power that gives $1$ is zero.

### Turning products into sums

$$
\begin{align*}
\log_a (b \cdot c) &= \log_a b + \log_a c \\
\log_a \frac{b}{c} &= \log_a b - \log_a c \\
\log_a b^c &= c \cdot \log_a b \\
-\log_a b &= \log_a \frac{1}{b}
\end{align*}
$$

These three lines are why logarithms are everywhere in this vault. A likelihood is a product over independent observations, and [[maximum-likelihood-estimation|maximizing it]] means differentiating a product of $n$ terms; taking the log turns it into a sum, which differentiates term by term and does not underflow. The same move produces cross-entropy from a product of predicted probabilities, and the log-likelihood ratio on [[likelihood-ratio-test]] from a ratio of products.

### Changing base

$$
\log_a b = \frac{\log_c b}{\log_c a}
$$

so all logarithms are the same function up to a constant factor, and the base is a matter of convenience: $2$ for bits, $e$ for calculus, $10$ for orders of magnitude. It is why $O(\log n)$ needs no base.

Three rearrangements of the same identity:

$$
\log_a b \cdot \log_c a = \log_c b, \qquad \log_a b = \frac{1}{\log_b a}, \qquad \log_{a^b} c = \frac{1}{b}\log_a c
$$

and combining the last with the power rule,

$$
\log_{a^b} c^d = \frac{d}{b} \log_a c
$$

:::note What the source says about this page
It opens with "this is just a rough summary of all the exponent and logarithm properties. Most of these are actually defined in calculus and are also derived there." That is right, and the page is kept as a reference sheet rather than expanded: the derivations belong with [[real-functions|the functions themselves]], and the natural logarithm's definition as $\int_1^x \frac{1}{t}\,dt$ belongs with [[riemann-integral|integration]].
:::
