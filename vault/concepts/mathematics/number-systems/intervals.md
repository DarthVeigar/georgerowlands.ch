---
title: Intervals
type: concept
created: 2026-08-10
updated: 2026-08-11
tags: [math, theory]
status: draft
sources: ["src:d86a52460c"]
---

# Intervals

An **interval** is a subset of the [[real-numbers]] specified by a range: everything between two endpoints. Given $a, b \in \mathbb{R}$ with $a \leq b$, there are four kinds, differing only in which endpoints are included.

- **Open interval:** neither endpoint is included, so $(a,b) = \{x \in \mathbb{R} \mid a < x < b\}$.
- **Closed interval:** both endpoints are included, so $[a,b] = \{x \in \mathbb{R} \mid a \leq x \leq b\}$.
- **Half-open interval:** one endpoint is included and the other is not, so $[a,b) = \{x \in \mathbb{R} \mid a \leq x < b\}$ or $(a,b] = \{x \in \mathbb{R} \mid a < x \leq b\}$.
- **Unbounded interval:** the range extends without end on one side or both, so $(-\infty, b] = \{x \in \mathbb{R} \mid x \leq b\}$, or $(a, \infty) = \{x \in \mathbb{R} \mid x > a\}$, or $(-\infty,\infty) = \mathbb{R}$.

![Every row is bounded by the same $a$ and the same $b$, so the only thing any of these notations records is whether each endpoint belongs to the set: a filled dot when it does, a hollow ring when it does not, and an arrowhead where there is no endpoint to include.|540](../../../assets/intervals/interval-forms.webp)

The bracket carries the whole distinction: a square bracket includes its endpoint and a round bracket excludes it. Some literature writes an outward-facing square bracket instead of a round one, so $]a,b[$ means the same as $(a,b)$.

An interval is the simplest set on which the vocabulary of [[supremum-and-infimum]] can be read off directly. The endpoints $a$ and $b$ are an upper and a lower bound whichever brackets are used, and they are the best ones, so $\inf = a$ and $\sup = b$ for all four bounded forms. What the brackets change is only whether those two numbers belong to the set, which is to say whether the infimum and supremum are attained as a minimum and maximum.

![The bounds do not move between the two rows, because $a$ and $b$ are the best bounds either way. All that changes is whether the set contains them, and a bound the set contains is what a minimum and a maximum are.|620](../../../assets/intervals/bounds-attained-or-not.webp)

The four bounded forms are the four ways of choosing which ends are attained. An unbounded interval has no bound at all on its infinite side, and by the convention there the supremum is written $+\infty$.

:::info
The infinite side of an unbounded interval always takes a round bracket. Infinity is not a real number, as [[countability]] discusses, so an interval of reals cannot contain it. This also means $\mathbb{R} = (-\infty,\infty)$ and that every real $x$ satisfies $-\infty < x < \infty$.
:::

:::example
- $(2,5)$ is every real strictly between 2 and 5.
- $[3,7]$ is every real from 3 to 7, endpoints included.
- $(-\infty, 4]$ is every real at most 4.
- $(6, \infty)$ is every real greater than 6.
:::

## What closed actually means

The definitions above suggest that "closed" means "includes both endpoints", and that reading breaks immediately: $[a, \infty)$ includes only one endpoint, since infinity cannot be included, and yet all four of these are called closed intervals:

1. $[a,b]$ with $a \leq b$ both real,
2. $[a, +\infty)$ with $a$ real,
3. $(-\infty, b]$ with $b$ real,
4. $(-\infty, +\infty)$.

The resolution is that including the endpoints was never the definition, only a symptom of it. A set is **closed** when it contains every limit it can reach, meaning that whenever a sequence of points inside the set converges, the value it converges to is also in the set.

Check the cases against that. The interval $(0,1)$ fails it, because the points $\tfrac{1}{2}, \tfrac{1}{3}, \tfrac{1}{4}, \ldots$ all lie inside and converge to $0$, which does not.

![Every point of the sequence is inside the interval and the value they close in on is not, which is what stops $(0,1)$ being closed. Nothing about the sequence changes when the bracket does, only whether the set is there to catch it.|660](../../../assets/intervals/closed-under-limits.webp)

The interval $[0,1]$ passes, and so does $[a,\infty)$: any convergent sequence of points at or above $a$ has a limit at or above $a$, and the missing "endpoint" at infinity is not a limit of anything, since a sequence running off to infinity does not converge at all. The full line $(-\infty,\infty)$ passes for the same reason.

So the four forms are closed in the only sense that matters, and the bracket notation is a faithful record of it rather than an exception to it.

## Compact intervals

An interval is **compact** when it is both closed and bounded, which for intervals means exactly that it has the form

$$
I = [a,b] \quad \text{with } a, b \in \mathbb{R} \text{ and } a \leq b
$$

so a compact interval is a closed interval with real endpoints. The condition rules out the two ways an interval can fail to be self-contained: an open end lets points approach a value the set does not have, and an infinite end lets them escape altogether.

![The two conditions fail independently, and each failure is visible in one mark. A ring instead of a dot is a value the set approaches but does not hold, and a head instead of an end is a direction points can leave along.|640](../../../assets/intervals/compact-or-not.webp)

Compactness is the hypothesis behind the results that make calculus usable. A continuous function on a compact interval attains a maximum and a minimum and is uniformly continuous, and both statements fail on $(0,1)$ and on $[0,\infty)$. The properties of $\mathbb{R}$ that make this work are on [[real-numbers]], and the bounds themselves are the subject of [[supremum-and-infimum]].

:::example
Compact:

- $[0,1]$, closed and bounded.
- $[-5,5]$, closed and bounded.
- $[2,3]$, closed and bounded.

Not compact:

- $(0,1)$, bounded but not closed.
- $(-\infty, 0]$, closed but not bounded.
- $[0,\infty)$, closed but not bounded.
:::
