---
title: Convergence of Random Variables
type: concept
created: 2026-07-03
updated: 2026-07-03
tags: [math, probability, theory]
status: draft
sources: ["src:bec9bf0412"]
---

# Convergence of random variables

For ordinary numbers, "$a_n \to a$" has one meaning. For [[random-variables|random variables]] there are **several**, because a random variable is a whole function on the sample space, so a sequence $X_n$ can approach $X$ in stronger or weaker senses. Three modes matter, and knowing which is which is what makes the [[law-of-large-numbers]] and the [[central-limit-theorem]] precise. They form a hierarchy from strongest to weakest.

## Almost sure convergence (strongest)

$X_n \xrightarrow{\text{a.s.}} X$ if the sequence converges for (almost) every individual outcome:

$$
\mathbb{P}\Big(\lim_{n\to\infty} X_n = X\Big) = 1
$$

This is **pointwise** convergence, ignoring only a set of outcomes of probability zero: fix a typical $\omega$, and the number sequence $X_n(\omega)$ genuinely converges to $X(\omega)$. It is the closest analogue of ordinary limits.

## Convergence in probability

$X_n \xrightarrow{P} X$ if, for every tolerance $\varepsilon > 0$,

$$
\lim_{n\to\infty} \mathbb{P}(|X_n - X| \geq \varepsilon) = 0
$$

For large $n$, $X_n$ is **very likely** close to $X$, but this allows rare outcomes where they stay far apart, and *which* outcomes those are can change with $n$. It says nothing about any single trajectory converging, only that the probability of a gap shrinks. Almost sure convergence implies convergence in probability, but not conversely.

## Convergence in distribution (weakest)

$X_n \xrightarrow{d} X$ if the CDFs agree in the limit, at every continuity point $x$ of $F_X$:

$$
\lim_{n\to\infty} \mathbb{P}(X_n \leq x) = \mathbb{P}(X \leq x)
$$

Here only the **shape of the distribution** converges. The variables need not be close, or even defined on the same space; the histogram of $X_n$ settles into the histogram of $X$. This is the weakest mode, and it is exactly what a "limiting distribution" means.

## The hierarchy

$$
\text{almost sure} \;\Longrightarrow\; \text{in probability} \;\Longrightarrow\; \text{in distribution}
$$

and none of the arrows reverse in general. The two great limit theorems sit at different points on this ladder: the **weak** law of large numbers is convergence *in probability* and the **strong** law is *almost sure* (both to a constant, the mean), while the **central limit theorem** is convergence *in distribution* (to a normal). Chebyshev's inequality from [[concentration-inequalities]] is the standard tool for proving the in-probability statements.
