---
title: Random Variables
type: concept
created: 2026-07-03
updated: 2026-07-03
tags: [math, probability, theory]
status: draft
sources: ["src:031f9dd750"]
---

# Random variables

So far probability has been about events, whether something happens. Usually we want to attach a **number** to the outcome instead: the number of heads in a sequence of tosses, the profit in a game, a measured height. A **random variable** does exactly that. It is a function from the sample space of a [[probability-spaces|probability space]] to the reals,

$$
X: \Omega \to \mathbb{R}, \qquad \omega \mapsto X(\omega)
$$

that turns each outcome into a value we can add, average, and compare.

For this to interact with probability, $X$ must be **measurable**: for every threshold $a$, the set of outcomes it maps at or below $a$ has to be an event we can assign a probability to, that is an element of the sigma-algebra $\mathcal{F}$ (see [[probability-spaces]]):

$$
\{\omega \in \Omega : X(\omega) \leq a\} \in \mathcal{F} \quad \text{for all } a \in \mathbb{R}
$$

If the range of $X$ is finite or countable it is a **discrete** random variable. If it fills a continuum such as an interval it is a **continuous** one. Both are developed below.

:::example A gambling game
Roll a die. You lose a point on 1-3, break even on 4, and win 2 on 5-6. The profit is a discrete random variable:

$$
X(\omega) = \begin{cases} -1 & \omega \in \{1,2,3\} \\ 0 & \omega = 4 \\ 2 & \omega \in \{5,6\} \end{cases}
$$

Whether $X$ is measurable depends on the sigma-algebra. The sets it produces are $\{\omega : X(\omega) \leq a\} = \emptyset,\ \{1,2,3\},\ \{1,2,3,4\},\ \Omega$ as $a$ crosses $-1, 0, 2$. So $X$ is well defined on $\mathcal{F} = \mathscr{P}(\Omega)$ but **not** on $\mathcal{F} = \{\emptyset, \{1,2,3\}, \{4,5,6\}, \Omega\}$, since $\{1,2,3,4\}$ is missing there. Usually we take $\mathcal{F} = \mathscr{P}(\Omega)$ so every $X$ is measurable.
:::

## Indicator variables

The simplest random variable flags whether an event happened. For an event $A$, the **indicator variable** is

$$
\mathbf{1}_A(\omega) = \begin{cases} 1 & \omega \in A \\ 0 & \omega \notin A \end{cases}
$$

It is measurable exactly when $A \in \mathcal{F}$ (its sublevel sets are $\emptyset, A^c, \Omega$). Indicators are the bridge between events and numbers, and they will reappear constantly, for instance any counting variable is a sum of indicators.

## The probability of a random variable

Because $\{\omega : X(\omega) \leq a\}$ is an event, the probability measure assigns it a value. We drop the outcome and braces and just write

$$
\mathbb{P}(X \leq a) := \mathbb{P}(\{\omega \in \Omega : X(\omega) \leq a\})
$$

and similarly $\mathbb{P}(a < X \leq b)$ or $\mathbb{P}(X \in A)$ for a value falling in an interval or set. This notation is what lets us talk about the distribution of $X$ without referring back to $\Omega$.

:::example
For the gambling game (Laplace, each face $\tfrac16$):

$$
\mathbb{P}(X < -1) = 0, \quad \mathbb{P}(-1 \leq X < 0) = \tfrac{3}{6}, \quad \mathbb{P}(0 \leq X < 2) = \tfrac{4}{6}, \quad \mathbb{P}(X \geq 2) = 1
$$
:::

## Almost sure events

An event with probability one need not be the whole sample space. An event $A$ is **almost sure** (a.s.) if $\mathbb{P}(A) = 1$, equivalently $\mathbb{P}(A^c) = 0$. The difference from a *certain* event ($A = \Omega$) only bites on infinite sample spaces, where outcomes of probability zero can still be possible but negligible. Picking one specific real number from $[0,1]$ has probability zero, yet some number is picked.

:::example Infinitely many coin tosses
Flip a fair coin forever and let $A$ = "at least one head appears". The complement is "all tails forever", with probability $\lim_{n\to\infty}(\tfrac12)^n = 0$. So $\mathbb{P}(A) = 1$: almost surely a head appears, even though the all-tails outcome is not literally impossible. The same argument is the **infinite monkey theorem**: a monkey typing at random almost surely eventually produces any fixed text, since the chance of missing it in every one of infinitely many independent blocks is $\lim_{m\to\infty}(1 - k^{-n})^m = 0$.
:::

We extend the phrase to random variables: $X \leq a$ **almost surely** means $\mathbb{P}(X \leq a) = 1$, and likewise $X \leq Y$ a.s. means $\mathbb{P}(X \leq Y) = 1$.

## Discrete random variables

A discrete random variable is fully described by how much probability sits on each of its values.

### Probability mass function

The **probability mass function** (PMF) of $X$ gives the probability of each value $a$ in the countable range $W$:

$$
p_X(a) = \mathbb{P}(X = a), \qquad p_X: W \to [0,1]
$$

with $p_X(a) = 0$ for any $a$ outside the range. Because the value-events $\{X = a\}$ partition $\Omega$, the masses sum to one.

![The PMF of a discrete random variable is a set of spikes, one per attainable value, whose heights are the probabilities.|420](../../../../assets/random-variables/pmf.png)

:::proof The PMF sums to one
Let $A_a = \{\omega : X(\omega) = a\}$ for each $a \in W$. Different values give disjoint events, and together they cover $\Omega$ (every outcome has exactly one value), so by countable additivity

$$
1 = \mathbb{P}(\Omega) = \mathbb{P}\Big(\bigcup_{a \in W} A_a\Big) = \sum_{a \in W} \mathbb{P}(X = a) = \sum_{a \in W} p_X(a)
$$
:::

### Cumulative distribution function

The **cumulative distribution function** (CDF) accumulates mass up to a threshold and is defined for *every* real $a$ (not just attainable values):

$$
F_X(a) = \mathbb{P}(X \leq a) = \sum_{y \in W,\, y \leq a} p_X(y)
$$

For a discrete variable it is a **step function**: flat between values, jumping by $p_X(a)$ at each attainable $a$. The CDF is the accumulated height of the PMF.

![The CDF of a discrete variable is a right-continuous staircase rising from 0 to 1, jumping by the PMF at each value.|420](../../../../assets/random-variables/cdf.png)

Every CDF, discrete or not, has three defining properties, each inherited from the probability measure:

1. **Non-decreasing**: if $a \leq b$ then $\{X \leq a\} \subseteq \{X \leq b\}$, so $F_X(a) \leq F_X(b)$ by monotonicity.
2. **Right-continuous**: $F_X(a) = \lim_{h \to 0^+} F_X(a+h)$.
3. **Limits**: $F_X(a) \to 0$ as $a \to -\infty$ and $F_X(a) \to 1$ as $a \to +\infty$.

:::proof Right-continuity
As $h \downarrow 0$ the events $\{X \leq a + h\}$ shrink to $\{X \leq a\}$, that is $\{X \leq a\} = \bigcap_{n}\{X \leq a + h_n\}$ for any $h_n \downarrow 0$. Continuity from above of the probability measure (see [[probability-spaces]]) gives $F_X(a) = \lim_{h\to 0^+} F_X(a+h)$. The jump at a value $a$ equals its mass $p_X(a)$, which is why discrete CDFs are right-continuous staircases.
:::

Subtracting two CDF values isolates the probability of a half-open interval, the **basic identity**:

$$
\mathbb{P}(a < X \leq b) = F_X(b) - F_X(a)
$$

:::example
The gambling game has CDF $F_X(a) = 0,\ \tfrac12,\ \tfrac23,\ 1$ on the pieces $a<-1,\ -1\le a<0,\ 0\le a<2,\ a\ge 2$. The probability of finishing ahead is

$$
\mathbb{P}(X > 0) = \mathbb{P}(0 < X \leq 2) = F_X(2) - F_X(0) = 1 - \tfrac23 = \tfrac13
$$

matching the two winning faces out of six.
:::

## Continuous random variables

If the CDF is continuous (no jumps), single points carry no mass and we describe $X$ by a **density** instead of a mass. A continuous random variable has a **probability density function** (PDF) $f_X \geq 0$ with

$$
F_X(a) = \int_{-\infty}^{a} f_X(x)\,dx, \qquad \int_{-\infty}^{\infty} f_X(x)\,dx = 1
$$

By the fundamental theorem of calculus the density is the derivative of the CDF, $f_X = F_X'$, and probabilities of intervals are areas:

$$
\mathbb{P}(a < X \leq b) = \int_a^b f_X(x)\,dx
$$

The key contrast with the discrete case is that **every single point has probability zero**, since $\mathbb{P}(X = a) = \int_a^a f_X = 0$. The density is not a probability (it can exceed 1), only its integral over a region is. A point mass cannot exist because summing positive probabilities over an uncountable set cannot stay finite, the same reason [[probability-spaces]] needs a Borel sigma-algebra for continuous $\Omega$. The **survival function** $S_X(a) = \mathbb{P}(X > a) = 1 - F_X(a)$ collects the remaining tail.

## Conditional random variables

Conditioning an event (see [[conditional-probability]]) carries over to random variables: restrict attention to the outcomes where an event $B$ (with $\mathbb{P}(B) > 0$) holds, and ask how $X$ behaves there. The **conditional PMF** is

$$
p_{X \mid B}(a) = \mathbb{P}(X = a \mid B) = \frac{\mathbb{P}(\{X = a\} \cap B)}{\mathbb{P}(B)}
$$

and it defines a new distribution for $X$ under the reweighted measure, with a matching conditional CDF $F_{X\mid B}(a) = \mathbb{P}(X \leq a \mid B)$.

:::example
In the gambling game condition on $B = \{2,4,6\}$ (even roll), $\mathbb{P}(B) = \tfrac12$. Each of $\omega = 2,4,6$ contributes one value, so

$$
\mathbb{P}(X = -1 \mid B) = \mathbb{P}(X = 0 \mid B) = \mathbb{P}(X = 2 \mid B) = \frac{1/6}{1/2} = \tfrac13
$$

Given an even roll, $X$ is uniform on $\{-1, 0, 2\}$, and $F_{X\mid B}(0) = \tfrac23$.
:::

## Transforming random variables

Applying a function $g$ to a random variable yields another random variable $Y = g(X)$, with $Y(\omega) = g(X(\omega))$. Its distribution collects all the source values that $g$ sends to a given target:

$$
\mathbb{P}(Y = b) = \sum_{a:\, g(a) = b} \mathbb{P}(X = a)
$$

This is measurable because $\{Y \leq a\}$ is a countable union of sets $\{X = c\}$, all in $\mathcal{F}$. The same idea builds a random variable from **several** inputs, $Z = g(X, Y)$, for example a sum, maximum, or product.

:::example Sum of two dice
For independent dice $X, Y$, the sum $Z = X + Y$ has $p_Z(z) = \sum_{x+y=z} \mathbb{P}(X=x)\mathbb{P}(Y=y)$, giving the familiar triangular shape peaking at $z = 7$ with probability $\tfrac{6}{36}$ and tapering to $\tfrac{1}{36}$ at $z = 2$ and $z = 12$.
:::

## Independent random variables

Independence of events (see [[independence]]) lifts to random variables through their joint behaviour. Variables $X_1, \ldots, X_n$ are **independent** if the joint CDF factorizes for all thresholds,

$$
\mathbb{P}(X_1 \leq a_1, \ldots, X_n \leq a_n) = \prod_{i=1}^{n} \mathbb{P}(X_i \leq a_i)
$$

equivalently the probability of each landing in any intervals $I_i$ factorizes. Knowing some of them tells you nothing about the rest.

:::example
Two dice $X, Y$ (first, second) are independent: $\mathbb{P}(X \in I, Y \in J) = \tfrac{|I|\,|J|}{36} = \tfrac{|I|}{6}\cdot\tfrac{|J|}{6} = \mathbb{P}(X\in I)\,\mathbb{P}(Y\in J)$. But the sum $Z = X+Y$ is **not** independent of $X$: for instance $\mathbb{P}(X \leq 1, Z \leq 2) = \tfrac{1}{36} \neq \tfrac16 \cdot \tfrac{2}{36} = \mathbb{P}(X\leq 1)\mathbb{P}(Z\leq 2)$, since $Z$ is built from $X$.
:::

A common stronger assumption is **i.i.d.**, independent and identically distributed: the variables are independent *and* share the same distribution ($F_{X_i} = F_{X_j}$ for all $i, j$). Repeated tosses of the same (possibly biased) coin are i.i.d.

### Grouping preserves independence

Independence survives packaging. If $X_1, \ldots, X_n$ are independent and we split the indices into disjoint groups, then functions of separate groups are again independent:

$$
Y_1 = g_1(\text{group 1}), \ \ldots, \ Y_k = g_k(\text{group }k) \ \text{are independent}
$$

no matter which measurable functions are used. Each group is an "island": anything computed inside it cannot leak information to another group, as long as the groups share no variables. For three independent dice, $Y_1 = X_1 + X_2$ and $Y_2 = X_3^2 + 5$ are independent, because groups $\{1,2\}$ and $\{3\}$ do not overlap. This is what lets analyses break a system into independent parts.
