---
title: Real Numbers
type: concept
created: 2026-08-10
updated: 2026-08-11
tags: [math, theory]
status: draft
sources: ["src:2b157c2353"]
---

# Real Numbers

As an ordered set, $\mathbb{R}$ is indistinguishable from $\mathbb{Q}$. Both are totally ordered by $\leq$ in the sense of [[order-relations]], both are dense, and both come with addition and multiplication that respect the order. What separates them is a single further property, **completeness**, which says the line has no gaps. Everything that makes real analysis work rather than fall apart, and the reason $\sqrt{2}$ exists as a number at all, comes from that one property.

## Order and arithmetic together

The order relation is not free-floating. It is tied to the arithmetic by two compatibility rules, which are axioms rather than theorems, and every inequality manipulation below is one of them applied repeatedly. For all $a, b, c \in \mathbb{R}$:

- **Addition preserves order:** if $a \leq b$ then $a + c \leq b + c$.
- **Multiplication by a non-negative number preserves order:** if $a \leq b$ and $0 \leq c$ then $ac \leq bc$.

The asymmetry in the second rule is the one to watch. Multiplying by a negative number reverses the inequality, since applying the rule to $-c \geq 0$ gives $-ac \le -bc$, which rearranged is $bc \leq ac$.

![Negating sends every number to the other side of zero, and the two arrows cross. Whichever was further right comes back further left, which is the whole content of the rule: the order survives, turned around.|560](../../../assets/real-numbers/negation-reverses-order.webp)

:::proof Addition preserves order
The rule for a single addition extends to adding two inequalities. Suppose $a \leq b$ and $c \leq d$. Then

$$
\begin{align*}
a + c &\leq b + c \\
c + b &\leq d + b
\end{align*}
$$

by adding $c$ to the first inequality and $b$ to the second. Chaining them by transitivity,

$$
a + c \leq b + c \leq b + d
$$

so $a + c \leq b + d$. Inequalities may therefore be added term by term, with no side conditions at all.
:::

:::proof Multiplication preserves order
The corresponding rule for multiplying two inequalities does need a side condition. Suppose $0 \leq a \leq b$ and $0 \leq c \leq d$. Then

$$
\begin{align*}
ac &\leq bc \\
cb &\leq db
\end{align*}
$$

multiplying the first by $c \geq 0$ and the second by $b \geq 0$. Chaining gives $ac \leq bc \leq bd$, so $ac \leq bd$.

Every quantity had to be non-negative, and dropping that requirement makes the statement false. With $a = -5$, $b = 1$, $c = -5$ and $d = 1$, both hypotheses $a \leq b$ and $c \leq d$ hold, while $ac = 25$ and $bd = 1$, so $ac \leq bd$ fails badly. Multiplying inequalities is safe only for non-negative numbers.
:::

### Consequences

A surprising amount follows from the field axioms and these two rules, without any appeal to what a real number "is".

**Additive inverses are unique.** Suppose $a + b = 0$ and $a + c = 0$. Then

$$
b = b + 0 = b + (a + c) = (b + a) + c = 0 + c = c
$$

using only associativity and the definition of an inverse. The same argument gives uniqueness of the **multiplicative inverse** of any $a \neq 0$: if $ab = 1$ and $ac = 1$ then

$$
b = b \cdot 1 = b(ac) = (ba)c = 1 \cdot c = c
$$

**Multiplying by zero gives zero.** This is not an axiom but a consequence of distributivity:

$$
0 \cdot a + 0 \cdot a = (0 + 0) \cdot a = 0 \cdot a
$$

and subtracting $0 \cdot a$ from both sides leaves $0 \cdot a = 0$.

**Multiplying by $-1$ negates.** Again by distributivity, together with the line just proved:

$$
1 \cdot a + (-1) \cdot a = \big(1 + (-1)\big) \cdot a = 0 \cdot a = 0
$$

so $(-1) \cdot a$ is the additive inverse of $a$, which by uniqueness means $(-1)a = -a$. Setting $a = -1$ gives $(-1)(-1) = -(-1) = 1$, so $(-1)^2 = 1$.

**Negating flips the sign.** If $0 \leq a$, multiplying by $-1$ reverses the inequality and gives $-a \leq 0$. A number and its negative sit on opposite sides of zero.

**Squares are non-negative**, so $0 \leq a^2$ for every real $a$. The case $a = 0$ is immediate. If $0 < a$, multiplying $0 \leq a$ by $a \geq 0$ gives $0 \leq a^2$. If $a < 0$, write $a = -b$ with $b > 0$, and then

$$
a^2 = (-b)(-b) = \big((-1)b\big)\big((-1)b\big) = (-1)(-1)\,b^2 = b^2 \geq 0
$$

using $(-1)^2 = 1$ and the previous case. This is the fact behind $x^2 = -1$ having no real solution, which is what forces the extension to [[complex-numbers]].

## Completeness

The property that separates $\mathbb{R}$ from $\mathbb{Q}$ says that two sets pressed up against each other always have something between them. If $A, B \subseteq \mathbb{R}$ are non-empty and every element of $A$ is at most every element of $B$, then there exists $c \in \mathbb{R}$ with

$$
a \leq c \leq b \quad \text{for all } a \in A,\ b \in B
$$

![Both lines carry the same two sets, $A$ running up to $\sqrt{2}$ and $B$ down to it, and completeness demands a number sitting between them. $\mathbb{R}$ has one and $\mathbb{Q}$ does not, and that single mark is the whole difference between the two number systems.|560](../../../assets/real-numbers/completeness.webp)

An equivalent and more commonly used formulation says that every non-empty set bounded above has a least upper bound, which is the existence claim underlying [[supremum-and-infimum]]. The separating element $c$ in the picture is exactly $\sup A$.

:::warning
Completeness is not the same as density, and it is easy to conflate them. Between any two rationals there is another rational, namely their midpoint $\tfrac{a+b}{2}$, so $\mathbb{Q}$ is dense in itself and has no "adjacent" numbers. Density is therefore not what $\mathbb{Q}$ lacks.

What $\mathbb{Q}$ lacks is a number sitting at certain specific dividing points. The rationals are riddled with gaps that no rational fills, even though there is always another rational nearby.
:::

:::proof The rationals are not complete
Work inside $\mathbb{Q}$ and split the rationals between 1 and 2 by whether their square exceeds 2:

$$
A = \{a \in \mathbb{Q} \mid 1 \leq a \leq 2 \text{ and } a^2 \leq 2\}
\qquad
B = \{b \in \mathbb{Q} \mid 1 \leq b \leq 2 \text{ and } b^2 \geq 2\}
$$

Both are non-empty, since $1 \in A$ and $2 \in B$, and every element of $A$ is at most every element of $B$, because $a > b$ with both positive would give $a^2 > b^2$, contradicting $a^2 \leq 2 \leq b^2$.

Completeness would supply a rational $c$ with $a \leq c \leq b$ throughout. The argument in the square-root proof below, which uses nothing but the order axioms, shows that such a separating element must satisfy $c^2 = 2$. But no rational squares to 2, as the proof by contradiction on [[proofs]] establishes. So no such $c$ exists, and $\mathbb{Q}$ fails completeness at precisely the point where $\sqrt{2}$ should be. $\blacksquare$
:::

## The Archimedean property

Named after Archimedes, this property says that no real number is infinitely large compared to another. For any $x > 0$ and any $y \in \mathbb{R}$ there is an $n \in \mathbb{N}$ with

$$
y \leq nx
$$

so a short stick, laid end to end enough times, eventually passes any given point. Equivalently, the set $\{nx : n \in \mathbb{N}\}$ is unbounded above for every $x > 0$.

![A step of any positive size, laid end to end enough times, passes any point named in advance. That is what rules out one length being infinitely small beside another, and it is what every argument that chooses $n$ large enough is quietly using.|660](../../../assets/real-numbers/archimedean-property.webp)

A second formulation is often more useful in proofs: for any real $x$ there is exactly one integer $n$ with

$$
n \leq x < n + 1
$$

so every real number is sandwiched between consecutive integers, and $n$ is its floor.

Two consequences get used constantly. Taking $x = 1$ shows $\mathbb{N}$ is unbounded above in $\mathbb{R}$, and hence infinite, which then makes $\mathbb{Z}$, $\mathbb{Q}$ and $\mathbb{R}$ infinite as supersets. And given any $\varepsilon > 0$, applying the property to $x = \varepsilon$ and $y = 1$ produces an $n$ with $\tfrac{1}{n} < \varepsilon$, which is the step that lets $\tfrac{1}{n}$ be made arbitrarily small. Every argument of the form "choose $n$ large enough" is this property being used.

## Existence of square roots

Completeness pays for itself immediately: it guarantees that $x^2 = t$ has a solution for every $t \geq 0$, so square roots exist as numbers rather than as symbols.

:::proof
For $t = 0$ the claim is trivial, since $0^2 = 0$.

For $t > 0$, define

$$
A = \{y \in \mathbb{R} \mid y \geq 0 \text{ and } y^2 \leq t\}
\qquad
B = \{z \in \mathbb{R} \mid z \geq 0 \text{ and } z^2 \geq t\}
$$

**Both are non-empty.** $0 \in A$ because $0^2 = 0 \leq t$. For $B$, the Archimedean property gives a natural number $n$ with $n \geq 1$ and $n \geq t$, and then

$$
n^2 = n \cdot n \geq 1 \cdot n = n \geq t
$$

so $n \in B$.

**Every element of $A$ is at most every element of $B$.** Take $y \in A$ and $z \in B$, so $y^2 \leq t$ and $z^2 \geq t$. If $y > z$ then squaring, valid since both are non-negative, gives $y^2 > z^2 \geq t$, contradicting $y^2 \leq t$. So $y \leq z$.

Completeness now supplies a $c$ with $y \leq c \leq z$ for all $y \in A$ and $z \in B$. It remains to show $c^2 = t$, and both alternatives lead to contradictions.

**Suppose $c^2 < t$.** Then $t - c^2 > 0$, and since $c \geq 0$ we have $2c + 1 \geq 1$. By the Archimedean property choose $n$ with $2c + 1 \leq n(t - c^2)$, which rearranges to $(2c+1)\tfrac{1}{n} \leq t - c^2$. Then

$$
\begin{align*}
\left(c + \tfrac{1}{n}\right)^2 &= c^2 + \tfrac{2c}{n} + \tfrac{1}{n^2} \\
&\leq c^2 + \tfrac{2c}{n} + \tfrac{1}{n} \\
&= c^2 + (2c+1)\tfrac{1}{n} \\
&\leq c^2 + (t - c^2) = t
\end{align*}
$$

using $\tfrac{1}{n^2} \leq \tfrac{1}{n}$. So $c + \tfrac{1}{n} \in A$. But $c$ is at least every element of $A$, which would force $c \geq c + \tfrac{1}{n}$, and that is false.

**Suppose $c^2 > t$.** Then $c^2 - t > 0$ and $c > 0$. Choose $n$ with $2c \leq n(c^2 - t)$, so $\tfrac{2c}{n} \leq c^2 - t$. Then

$$
\left(c - \tfrac{1}{n}\right)^2 = c^2 - \tfrac{2c}{n} + \tfrac{1}{n^2} \geq c^2 - \tfrac{2c}{n} \geq c^2 - (c^2 - t) = t
$$

so $c - \tfrac{1}{n} \in B$, provided it is non-negative, which holds once $n$ is also taken large enough that $\tfrac1n \le c$. But $c$ is at most every element of $B$, which would force $c \leq c - \tfrac{1}{n}$, again false.

Both cases are impossible, so $c^2 = t$. $\blacksquare$
:::

The shape of that argument is worth keeping. Completeness produces a candidate number, and the Archimedean property produces the small nudge $\tfrac{1}{n}$ that rules out the candidate being wrong in either direction. The same pair of tools proves most existence statements in analysis.

## Young's inequality

One more consequence of the order axioms, and one that appears throughout analysis and optimization whenever a product needs to be bounded by squares. Start from the fact that squares are non-negative, applied to a difference:

$$
(a - b)^2 \geq 0
$$

Expanding and rearranging gives a bound on a product by a sum of squares:

$$
a^2 - 2ab + b^2 \geq 0
\qquad\text{so}\qquad
2ab \leq a^2 + b^2
$$

This is already useful, and it is rigid: the two squares enter with equal weight, so the bound is tight only when $a = b$. **Young's inequality** adds a free parameter $\varepsilon > 0$ that shifts weight from one square to the other:

$$
2|ab| \leq \varepsilon a^2 + \frac{1}{\varepsilon}b^2
$$

It follows from the plain version by feeding it rescaled inputs. Apply $2xy \leq x^2 + y^2$ with $x = \sqrt{\varepsilon}\,|a|$ and $y = \tfrac{1}{\sqrt{\varepsilon}}|b|$. The left side becomes $2|ab|$, since the two factors of $\sqrt{\varepsilon}$ cancel, and the right side becomes $\varepsilon a^2 + \tfrac{1}{\varepsilon}b^2$.

The point of $\varepsilon$ is that it buys a trade. Taking it small makes the $a^2$ term cheap at the cost of blowing up the $b^2$ term, which is exactly what is wanted when one of the two quantities must be kept negligible. The best possible choice, giving equality, is $\varepsilon = \tfrac{|b|}{|a|}$, since then both terms equal $|ab|$.

![The bound holds at every $\varepsilon$ and touches $2|ab|$ at exactly one of them. Moving off that point lifts the bound, and that slack is what is being paid for the freedom to make either term as small as it needs to be.|460](../../../assets/real-numbers/youngs-inequality.webp)

:::example
Bound $2ab$ for $a = 3$ and $b = 4$, where the true value is $24$.

With $\varepsilon = 1$, Young's inequality reduces to the plain version:

$$
24 \leq 1 \cdot 3^2 + \frac{1}{1} \cdot 4^2 = 9 + 16 = 25
$$

With the optimal $\varepsilon = \tfrac{|b|}{|a|} = \tfrac{4}{3}$, the bound is exact:

$$
24 \leq \frac{4}{3} \cdot 9 + \frac{3}{4} \cdot 16 = 12 + 12 = 24
$$

With $\varepsilon = \tfrac{3}{4}$, the weights are pushed the wrong way and the bound loosens:

$$
24 \leq \frac{3}{4} \cdot 9 + \frac{4}{3} \cdot 16 = \frac{27}{4} + \frac{64}{3} = \frac{337}{12} \approx 28.08
$$

All three are valid bounds. Which one is useful depends on whether the $a^2$ term or the $b^2$ term is the one that has to be made small.
:::
