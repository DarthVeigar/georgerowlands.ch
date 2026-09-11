---
title: Pseudorandom Number Generation
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [math, probability]
status: draft
sources: ["src:6460141889"]
---

# Pseudorandom number generation

> Where the uniform variable that everything else is built from actually comes from.

Some probabilities are hard to compute exactly and easy to **simulate**: generate numbers with the right distribution, count what fraction land in the event of interest, and read off the answer. The [[law-of-large-numbers|law of large numbers]] guarantees the estimate improves with the number of repetitions, and the [[central-limit-theorem|central limit theorem]] says how fast.

[[constructing-random-variables|Inverse-transform sampling]] reduces the whole problem to one ingredient: a stream of uniform values on $[0,1]$. This page is about where that stream comes from, which is the one part of the chain that is not random at all.

## Linear congruential generators

What almost every language ships is a **pseudorandom** number generator: a deterministic recurrence whose output merely looks random. It is computed from a starting value, the **seed**, which is often taken from the system clock so that runs differ.

The classic is the **linear congruential generator**. Fix a modulus $m > 1$, a multiplier $a$, an increment $b$ and a seed $x_0$, all with $a, b, x_0 \in \{0, 1, \ldots, m-1\}$, and iterate

$$
x_{n+1} = (a \cdot x_n + b) \bmod m
$$

Each output lies in $\{0, 1, \ldots, m-1\}$, and because that set is finite the sequence must eventually repeat: every LCG is periodic, and the only question is how long the period is.

:::example A bad choice of parameters
With $m = 12$, $a = 4$, $b = 1$ and $x_0 = 1$:

$$
1 \to 5 \to 9 \to 1 \to 5 \to \cdots
$$

The sequence closes after three steps, cycling through three of the twelve available values and never producing the other nine.
:::

## Getting the full period

The period is at most $m$, and **Knuth's theorem** says exactly when it attains that maximum. The period is $m$, for every seed, if and only if all three hold:

- $b$ is coprime to $m$, that is $\gcd(b, m) = 1$;
- every prime factor of $m$ divides $a - 1$;
- if $4$ divides $m$, then $4$ divides $a - 1$.

The failing example above satisfies the first, since $\gcd(1, 12) = 1$, and fails the other two. Here $a - 1 = 3$, and $m = 12 = 2^2 \cdot 3$ has the prime factor $2$, which does not divide $3$; and $4$ divides $12$ while $4$ does not divide $3$. Either failure alone is enough, and the period collapses from $12$ to $3$.

A generator with a full period is still not automatically a good one. Maximal period says the sequence visits every value before repeating; it says nothing about whether consecutive values are correlated, and LCG outputs notoriously fall on a small number of hyperplanes when plotted as $k$-tuples. Period is a necessary condition, not a sufficient one.

## Rescaling

The raw output is an integer in $\{0, \ldots, m-1\}$. To get a uniform variable on an interval $[\alpha, \beta]$, rescale:

$$
z_n = \alpha + (\beta - \alpha)\,\frac{x_n}{m}
$$

Dividing by $m$ puts the value in $[0, 1)$, and the affine map stretches it to the target interval. With $\alpha = 0$ and $\beta = 1$ this is the uniform stream that [[constructing-random-variables|inverse-transform sampling]] consumes, and from there any distribution is reachable.

:::note The source's rescaling factor
It writes $z_n = a + (b-1)\frac{x_n}{m}$, reusing $a$ and $b$ for the interval endpoints, which already clashes with the generator's multiplier and increment, and using $b - 1$ where the interval width $b - a$ is meant. As written the map does not land in $[a, b]$ except by coincidence. Renamed to $\alpha$ and $\beta$ above to keep the two pairs of symbols apart.
:::

## Not for cryptography

Pseudorandom generators of this kind are **unsuitable for anything security-related**, key generation above all. The recurrence has few parameters, so observing a handful of outputs is enough to solve for $a$, $b$ and $m$, and from that point every future value is predictable. What is needed there is a cryptographically secure generator, for which predicting the next bit from all previous ones is computationally infeasible.

The same caution applies more weakly to simulation: a generator whose structure happens to correlate with the structure of the thing being simulated will give confidently wrong answers, which is why serious Monte Carlo work uses generators such as Mersenne Twister or PCG rather than whatever the language shipped in 1988.

:::note Held back as already covered
The source's second half derives the **inversion method**: if $F$ is a strictly increasing CDF and $U$ is uniform on $[0,1]$, then $F^{-1}(U)$ has CDF $F$. That is already on [[constructing-random-variables]], with a proof, and in a more general form using the generalized inverse $F^{-1}(u) = \inf\{x : F(x) \geq u\}$, which does not need $F$ to be strictly increasing and so also handles discrete distributions.
:::
