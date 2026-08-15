---
title: Supremum and Infimum
type: concept
created: 2026-08-10
updated: 2026-08-11
tags: [math, theory]
status: draft
sources: ["src:d86a52460c"]
---

# Supremum and Infimum

The open interval $(0,1)$ has no largest element, since whatever candidate is proposed, the midpoint between it and $1$ is larger and still inside. Yet the set is clearly hemmed in at $1$. The supremum is what makes that intuition precise: not the largest element, which may not exist, but the smallest number the set does not exceed, which always does.

## Bounds

For a set $A \subseteq \mathbb{R}$, a real number $c$ is a **bound** of $A$ when it sits on one side of everything in the set:

- $c$ is an **upper bound** when $\forall a \in A: a \leq c$, and $A$ is then **bounded above**,
- $c$ is a **lower bound** when $\forall a \in A: a \geq c$, and $A$ is then **bounded below**.

A bound may or may not be an element of $A$ itself, and nothing in the definition cares. A set with both kinds of bound is **bounded**, one with only a single kind is half-bounded, and one with neither is **unbounded**. An equivalent way to state boundedness in one line uses the [[absolute-value]] to handle both directions at once:

$$
A \text{ is bounded} \iff \exists c > 0 \text{ such that } \forall a \in A: |a| \leq c
$$

Bounds are never unique. Anything above an upper bound is another upper bound, so each kind forms a whole set:

$$
\{c \in \mathbb{R} \mid \forall a \in A: a \leq c\}
\qquad\qquad
\{c \in \mathbb{R} \mid \forall a \in A: a \geq c\}
$$

:::example
For the [[intervals|interval]] $[1,\infty)$, the number $1$ is a lower bound, since every element is at least $1$. So is $0$, and so is $-17$, and in fact the set of lower bounds is $(-\infty,1]$. The interval runs off to infinity, so it has no upper bound at all.

For $(-1,1)$, the number $-1$ is a lower bound and $1$ is an upper bound, since $-1 \leq a \leq 1$ for every element. Neither is an element of the set.

For $(1,\infty)$, the number $1$ is again a lower bound, and again there is no upper bound.
:::

## Maximum and minimum

A bound that belongs to the set is the largest or smallest element of it. Starting with two numbers $a, b \in \mathbb{R}$:

$$
\begin{align*}
\max(a,b) &= \begin{cases} a & \text{if } a \geq b \\ b & \text{if } b \geq a \end{cases} \\[4pt]
\min(a,b) &= \begin{cases} a & \text{if } a \leq b \\ b & \text{if } b \leq a \end{cases}
\end{align*}
$$

This is also where the absolute value comes from, as the larger of a number and its negation:

$$
|x| = \max(x,-x) = \begin{cases} x & \text{if } x \geq 0 \\ -x & \text{if } x < 0 \end{cases}
$$

For a set $A \subseteq \mathbb{R}$, a real number $c$ is:

- the **maximum** when it is an upper bound of $A$ **and** $c \in A$, written $\max(A) = c$,
- the **minimum** when it is a lower bound of $A$ **and** $c \in A$, written $\min(A) = c$.

Two consequences follow directly from the definitions.

1. A set with a maximum must be bounded above, and a set with a minimum must be bounded below, since a maximum is in particular an upper bound.
2. Neither need exist. A set can have a maximum and no minimum, a minimum and no maximum, both, or neither. Being unbounded above rules out a maximum, but so does being bounded above in the wrong way, as the next example shows.

:::example
$[1,\infty)$ has minimum $1$, which is both a lower bound and an element. It has no maximum, since for any element $b$ the number $b+1$ is a larger element.

$(-1,1)$ has bounds $-1$ and $1$, and neither is in the set, so it has no maximum and no minimum. This is the interesting failure: the set is bounded on both sides and still has no extreme elements.

$(1,\infty)$ has no maximum for the same reason as the first example. It also has no minimum, which needs an argument. Suppose $m$ were the minimum, so $m \in (1,\infty)$ and $m \leq x$ for every $x$ in the set. The midpoint

$$
c = \frac{1 + m}{2}
$$

satisfies $1 < c < m$, so $c$ is an element of the set that is smaller than $m$, contradicting minimality. No minimum exists.

Looking at the bounds instead makes the same point more compactly. The lower bounds of $(1,\infty)$ form the set $(-\infty,1]$, whose largest element is $1$, and $1$ is not in the interval. There is a best possible lower bound, and it simply fails to be an element.
:::

## Least upper and greatest lower bounds

That last observation is the definition. Among all the upper bounds there is a smallest, and among all the lower bounds a largest, whether or not either belongs to the set. For $A \subseteq \mathbb{R}$ non-empty:

- $c$ is the **supremum** when it is an upper bound of $A$ and $c \leq d$ for every other upper bound $d$, written $\sup A = c$,
- $c$ is the **infimum** when it is a lower bound of $A$ and $c \geq d$ for every other lower bound $d$, written $\inf A = c$.

The supremum is the least upper bound and the infimum the greatest lower bound. Where a maximum is the largest element, a supremum is the closest the set gets to having one.

![The two rows have the same endpoints and therefore the same infimum and supremum. All that differs is whether the set contains them, and a bound the set contains is precisely what a minimum and a maximum are.|620](../../../assets/supremum-and-infimum/bounds-attained-or-not.webp)

The figure is the cleanest statement of what the two notions add. Both lines have the same endpoints, so both have the same supremum and infimum. What changes is whether those two numbers belong to the set, and that is exactly what the brackets of an [[intervals|interval]] record: a closed end attains its bound as a maximum or minimum, and an open end does not.

That such a number exists at all is not automatic. It is exactly the completeness property of [[real-numbers]], which is what $\mathbb{Q}$ lacks: the set $\{a \in \mathbb{Q} \mid a^2 < 2\}$ is bounded above by $2$ and has no least upper bound among the rationals. Within $\mathbb{R}$ the supremum of a non-empty set bounded above always exists, and it is unique.

:::proof
Uniqueness follows from the definition alone. Suppose $c_1$ and $c_2$ are both suprema of $A$.

Since $c_1$ is a supremum and $c_2$ is an upper bound, $c_1 \leq c_2$. Since $c_2$ is a supremum and $c_1$ is an upper bound, $c_2 \leq c_1$. Antisymmetry of $\leq$, from [[order-relations]], gives $c_1 = c_2$. The same argument with the inequalities reversed handles the infimum. $\blacksquare$
:::

Two properties tie the new notions back to the old ones.

1. **If a maximum exists, it is the supremum**, so $\sup A = \max A$, and likewise $\inf A = \min A$ when a minimum exists. The maximum is an upper bound, and no smaller number can be one, since it would fail against the maximum itself, which is an element.
2. **For unbounded sets the convention is $\sup A = +\infty$ and $\inf A = -\infty$.** With no upper bound at all there is no least one, and the symbol records that fact rather than naming a number.

### The epsilon characterization

There is a second, more usable description of the supremum. A number $S$ is the supremum of $A$ exactly when it is an upper bound and

$$
\forall \varepsilon > 0,\ \exists a \in A: a > S - \varepsilon
$$

and correspondingly $I = \inf A$ when it is a lower bound and $\forall \varepsilon > 0, \exists a \in A: a < I + \varepsilon$.

The reading is that shaving any positive amount off the supremum stops it from being an upper bound, since some element of the set has already crept above the reduced value. That is what "least" means, stated in a form that can be verified by producing a single element rather than by quantifying over all other bounds. Nearly every proof below uses this version.

![Take anything at all off the supremum and the set has already reached past what is left, so nothing below $1$ bounds it. The witness $a$ can always be produced, which is what makes this version of the definition one a proof can use.|660](../../../assets/supremum-and-infimum/epsilon-characterization.webp)

:::example
Take $A = \{1, \tfrac{1}{2}, \tfrac{1}{3}, \ldots\}$, the reciprocals of the positive integers.

The largest element is $1$, which is in the set, so $\max A = 1$ and therefore $\sup A = 1$.

Zero is a lower bound, since every element is positive. Is it the greatest one? Suppose some $c > 0$ were a larger lower bound. By the Archimedean property on [[real-numbers]] there is an $n$ with $\tfrac{1}{n} < c$, and that element of $A$ lies below $c$, so $c$ is not a lower bound after all. Hence $\inf A = 0$.

There is no minimum, since $0 \notin A$. This is the situation the infimum exists for.
:::

:::example
Take $A = \left\{\dfrac{2x}{x+3} \;\middle|\; x \in \mathbb{R},\ x > 0\right\}$ and find all four quantities.

**A lower bound.** For $x > 0$ both numerator and denominator are positive, so every element satisfies

$$
\frac{2x}{x+3} > 0
$$

and $0$ is a lower bound.

**An upper bound.** Dividing through by $x$ rewrites the expression in a form where the bound is visible:

$$
\frac{2x}{x+3} = \frac{2x}{x\left(1 + \frac{3}{x}\right)} = \frac{2}{1 + \frac{3}{x}} < 2
$$

since $\tfrac{3}{x} > 0$ makes the denominator exceed $1$. So $2$ is an upper bound.

**Is $2$ the supremum?** Suppose some $c < 2$ were also an upper bound. Note $c > 0$, since the set contains positive numbers. Then for every $x > 0$,

$$
\begin{align*}
\frac{2x}{x+3} &\leq c \\
2x &\leq c(x+3) \\
2x - cx &\leq 3c \\
(2-c)x &\leq 3c
\end{align*}
$$

using $x + 3 > 0$ to multiply through safely. This must hold for **every** positive $x$, so choosing one large enough breaks it. Take $x = \tfrac{4c}{2-c}$, which is positive because $0 < c < 2$:

$$
(2-c)\cdot\frac{4c}{2-c} = 4c \leq 3c
$$

which is false for $c > 0$. So no upper bound below $2$ exists, and $\sup A = 2$.

The epsilon characterization gives the same conclusion more directly. Given $\varepsilon > 0$, an element exceeding $2 - \varepsilon$ is needed:

$$
\begin{align*}
2 - \varepsilon &< \frac{2x}{x+3} \\
(2-\varepsilon)(x+3) &< 2x \\
(2-\varepsilon)x + 6 - 3\varepsilon &< 2x \\
-\varepsilon x &< -6 + 3\varepsilon \\
x &> \frac{6}{\varepsilon} - 3
\end{align*}
$$

so any $x$ beyond $\tfrac{6}{\varepsilon} - 3$ works, and such an $x$ always exists. No matter how small $\varepsilon$ is, the set reaches above $2 - \varepsilon$.

**Is $2$ the maximum?** Only if $2 \in A$, which needs an $x > 0$ with

$$
\frac{2x}{x+3} = 2
\quad\Longrightarrow\quad
2x = 2x + 6
\quad\Longrightarrow\quad
0 = 6
$$

so no such $x$ exists. The supremum is not attained, and $A$ has no maximum.

**Is $0$ the infimum?** Suppose some $c > 0$ were a larger lower bound. Then for every $x > 0$,

$$
\begin{align*}
c &\leq \frac{2x}{x+3} \\
c(x+3) &\leq 2x \\
3c &\leq (2-c)x
\end{align*}
$$

and $c < 2$, since $c$ is a lower bound of a set whose elements are all below $2$. Taking $x = \tfrac{2c}{2-c}$, which is positive, gives

$$
3c \leq (2-c)\cdot\frac{2c}{2-c} = 2c
$$

which is false for $c > 0$. So $\inf A = 0$.

Again the epsilon version is quicker. Given $\varepsilon > 0$, an element below $\varepsilon$ is needed, and

$$
\frac{2x}{x+3} < \varepsilon
\quad\Longleftrightarrow\quad
(2-\varepsilon)x < 3\varepsilon
\quad\Longleftrightarrow\quad
x < \frac{3\varepsilon}{2-\varepsilon}
$$

so any sufficiently small positive $x$ works.

**Is $0$ the minimum?** It would need $x > 0$ with $\tfrac{2x}{x+3} = 0$, which forces $x = 0$ and is excluded. So $A$ has neither a maximum nor a minimum, while both a supremum and an infimum exist.
:::

## Properties

The supremum and infimum name the boundary of the two sets of bounds exactly:

$$
\{c \in \mathbb{R} \mid \forall a \in A: a \leq c\} = [\sup A, \infty)
\qquad
\{c \in \mathbb{R} \mid \forall a \in A: a \geq c\} = (-\infty, \inf A]
$$

so the upper bounds are an unbounded interval starting at the supremum, closed at that end because the supremum is itself an upper bound. Read the other way, $\sup A$ is the minimum of the set of upper bounds, and $\inf A$ is the maximum of the set of lower bounds.

![Anything above an upper bound is another upper bound, so neither kind is a single number: each is a whole ray. The end a ray starts at is closed even where the set is open there, and those two ends are what $\inf A$ and $\sup A$ name.|620](../../../assets/supremum-and-infimum/bounds-as-rays.webp)

For a non-empty set, $\inf A \leq \sup A$, since the infimum is at most any element and the supremum at least any element. The two coincide exactly when $A$ has a single element.

**Monotonicity.** If $A \subseteq B$ then a bound for $B$ is a bound for $A$, so the extremes of the smaller set are trapped inside those of the larger:

- $\sup A \leq \sup B$ when $B$ is bounded above,
- $\inf A \geq \inf B$ when $B$ is bounded below.

**Separation.** If every element of $A$ is at most every element of $B$, then $\sup A \leq \inf B$. This is the form in which completeness is usually applied, since the separating number that property promises can be taken to be either of these.

:::example
Take $A = [0,1] \cup \{2\}$ and $B = [-1,4] \cup [5,6]$.

$$
\begin{align*}
\inf B &= -1 \leq \inf A = 0 \\
\sup A &= 2 \leq \sup B = 6
\end{align*}
$$

which is monotonicity, since $A \subseteq B$. Note that $\sup A = 2$ is attained here, because $2$ was added to the set as an isolated point, so this supremum is also a maximum.
:::

### Unions

For non-empty $A, B \subseteq \mathbb{R}$ bounded above, the supremum of a union is the larger of the two suprema:

$$
\sup(A \cup B) = \max(\sup A, \sup B)
$$

:::proof
Let $s = \sup A$ and $t = \sup B$.

**$\max(s,t)$ is an upper bound of $A \cup B$.** Every $x \in A$ satisfies $x \leq s \leq \max(s,t)$, and every $x \in B$ satisfies $x \leq t \leq \max(s,t)$. Since each element of the union is in one of the two sets, all of them are bounded by $\max(s,t)$.

**It is the least such bound.** Let $u < \max(s,t)$ be any smaller number. Without loss of generality $s \leq t$, so $\max(s,t) = t$ and $u < t = \sup B$. By the epsilon characterization there is a $y \in B$ with $y > u$, and $y \in A \cup B$, so $u$ is not an upper bound of the union.

No number below $\max(s,t)$ is an upper bound, and $\max(s,t)$ is one, so it is the supremum. $\blacksquare$
:::

### Scaling and adding sets

Two operations lift from numbers to sets. For $A, B \subseteq \mathbb{R}$ non-empty and $c \in \mathbb{R}$:

$$
\begin{align*}
\text{Scalar multiplication: } & cA = \{ca \mid a \in A\} \\
\text{Set addition: } & A + B = \{a + b \mid a \in A,\ b \in B\}
\end{align*}
$$

Scaling by a positive number stretches the set and leaves the order intact, while scaling by a negative number reflects it, which swaps the roles of the two extremes:

$$
\sup(cA) = \begin{cases}
c \cdot \sup A & \text{if } c > 0 \\
c \cdot \inf A & \text{if } c < 0
\end{cases}
\qquad\qquad
\inf(cA) = \begin{cases}
c \cdot \inf A & \text{if } c > 0 \\
c \cdot \sup A & \text{if } c < 0
\end{cases}
$$

:::proof
**Case $c > 0$.** Let $S = \sup A$. For every $a \in A$, $a \leq S$ gives $ca \leq cS$, so $cS$ is an upper bound of $cA$. To see it is the least one, take any $d < cS$. Then $\tfrac{d}{c} < S$, so by the epsilon characterization there is an $a' \in A$ with $a' > \tfrac{d}{c}$, and hence $ca' > d$. So $d$ is not an upper bound, and $\sup(cA) = c\sup A$. The infimum argument is identical with the inequalities reversed.

**Case $c < 0$.** Multiplying by a negative number reverses inequalities, as shown on [[real-numbers]]. So $a \leq S$ becomes $ca \geq cS$, which makes $cS$ a *lower* bound of $cA$ rather than an upper one. Running the same argument from the other end, $a \geq I = \inf A$ becomes $ca \leq cI$, so $cI$ is an upper bound of $cA$, and the leastness argument transfers unchanged. Hence $\sup(cA) = c \inf A$ and $\inf(cA) = c \sup A$. $\blacksquare$
:::

:::example
Let $A = [1,3]$, so $\sup A = 3$ and $\inf A = 1$.

With $c = 2$, the set $cA = [2,6]$, and

$$
\sup(cA) = 6 = 2 \cdot 3 = c\sup A
\qquad
\inf(cA) = 2 = 2 \cdot 1 = c\inf A
$$

With $c = -1$, the set $(-1)A = [-3,-1]$, and the two swap:

$$
\sup\big((-1)A\big) = -1 = (-1)\inf A
\qquad
\inf\big((-1)A\big) = -3 = (-1)\sup A
$$
:::

![Adding the sets adds their endpoints and does nothing else. The smallest sum is $1 + 3$ and the largest is $2 + 5$, both of them reached, so the supremum of the sum is the sum of the suprema.|600](../../../assets/supremum-and-infimum/adding-sets.webp)

Set addition behaves as simply as possible, with the extremes adding:

$$
\begin{align*}
\sup(A+B) &= \sup A + \sup B \\
\inf(A+B) &= \inf A + \inf B
\end{align*}
$$

:::proof
Let $S = \sup A$ and $T = \sup B$, with both sets non-empty and bounded above.

**$S+T$ is an upper bound.** Any element of $A+B$ has the form $a+b$ with $a \leq S$ and $b \leq T$, so $a + b \leq S + T$ by adding the two inequalities.

**It is the least one.** Let $\varepsilon > 0$. By the epsilon characterization applied to each set separately, there are $a' \in A$ and $b' \in B$ with

$$
S - \frac{\varepsilon}{2} < a' \leq S
\qquad\qquad
T - \frac{\varepsilon}{2} < b' \leq T
$$

Adding gives $a' + b' > S + T - \varepsilon$, and $a' + b' \in A+B$. So for every $\varepsilon > 0$ the set $A+B$ reaches above $S+T-\varepsilon$, which is exactly the condition for $S+T$ to be the supremum. The infimum argument is the same with the inequalities reversed. $\blacksquare$

Splitting $\varepsilon$ into two halves, one for each set, is the standard device for proving a statement about a sum from statements about its parts.
:::

:::example
Let $A = [1,2]$ and $B = [3,5]$. Then $A + B = [4,7]$, and

$$
\sup(A+B) = 7 = 2 + 5 = \sup A + \sup B
\qquad
\inf(A+B) = 4 = 1 + 3 = \inf A + \inf B
$$
:::
