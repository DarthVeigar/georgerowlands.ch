---
title: Number Sets
type: concept
created: 2026-08-10
updated: 2026-08-11
tags: [math, theory]
status: draft
sources: ["src:cb2c17939d", "src:1d94be593a"]
---

# Number Sets

The most common use of [[sets]] is to name the different kinds of numbers, and the standard five form a chain in which each one contains the last:

$$
\mathbb{N} \subset \mathbb{Z} \subset \mathbb{Q} \subset \mathbb{R} \subset \mathbb{C}
$$

- **Natural numbers** $\mathbb{N}$: the counting numbers, with or without zero depending on the author.
- **Integers** $\mathbb{Z}$: whole numbers, positive and negative, including zero.
- **Rational numbers** $\mathbb{Q}$: numbers expressible as a fraction of two integers.
- **Real numbers** $\mathbb{R}$: the rationals together with the irrationals.
- **Complex numbers** $\mathbb{C}$: numbers of the form $a + bi$ where $i$ is the imaginary unit.

![Each set sits inside the next, so the ring a number lands in says exactly which extensions were needed to reach it: $3$ needs none, $-2$ needs the integers, and $3i$ needs all four. Only one ring has a name of its own, the irrationals, and the two numbers sitting in it are the reason it does.|620](../../../assets/number-sets/number-sets-venn.webp)

## Why the chain exists

The chain is not a list of five arbitrary collections. Each set is the smallest extension of the previous one in which some operation stops failing, and reading it in that order explains why anyone bothered inventing the later ones.

Start with $\mathbb{N} = \{1, 2, 3, \ldots\}$. Addition and multiplication are **closed** here, meaning that adding or multiplying two naturals always lands on another natural. Subtraction is not: $2 - 4$ has no answer in $\mathbb{N}$, and more generally $a - b$ escapes whenever $b \geq a$. To subtract without restriction we need a larger set that still contains the naturals and still keeps the old operations closed, which is exactly what $\mathbb{Z} = \{\ldots, -2, -1, 0, 1, 2, \ldots\}$ provides.

Division fails in $\mathbb{Z}$ for the same kind of reason. Some pairs work, since $4 \div 2 = 2$, but $1 \div 4$ does not, and the next extension is the rationals $\mathbb{Q}$.

Now every arithmetic operation except division by zero is available, and the deficiency becomes geometric. Pythagoras' theorem $a^2 + b^2 = c^2$ applied to a unit square gives a diagonal of $\sqrt{2}$, and no fraction equals it. Filling in these gaps gives the reals $\mathbb{R}$.

Even $\mathbb{R}$ is not closed under taking roots. The equation

$$
x^2 = -1
$$

has no real solution, because the square of a real number is never negative. Defining a number whose square is $-1$ produces the complex numbers $\mathbb{C}$, and there the process finally stops: every non-constant polynomial with complex coefficients has a complex root, so no further extension is forced.

Each step is a **set extension** in the same disciplined sense. The old set sits inside the new one, the old operations keep working and agree with the old answers, and one new operation becomes total.

![Every arrow is forced by something that cannot be written down on its left. The expression above an arrow has no answer in the set it leaves, the number below is the answer it gains, and after $\mathbb{C}$ there is no fifth expression to force a fifth set.|720](../../../assets/number-sets/closure-chain.webp)

## Natural numbers

The **natural numbers** are the counting numbers:

$$
\mathbb{N} = \{0, 1, 2, 3, \ldots\}
$$

Whether $0$ belongs is a convention, not a fact, and authors differ. Including it is the convention used here, since it makes $\mathbb{N}$ the set of possible cardinalities of a finite set, and the empty set has to be allowed. The two conventions come with two ways of patching the difference, and it is worth being able to read both:

- an author with $\mathbb{N} = \{1,2,3,\ldots\}$ writes $\mathbb{N}_0 = \{0,1,2,3,\ldots\}$ to add zero back,
- an author with $\mathbb{N} = \{0,1,2,3,\ldots\}$ writes $\mathbb{N}^+ = \{1,2,3,\ldots\}$ to take it away.

:::example
$$
\begin{align*}
1 &\in \mathbb{N} \\
0 &\in \mathbb{N} \\
-1 &\notin \mathbb{N} \\
\tfrac{1}{2} &\notin \mathbb{N} \\
\sqrt{2} &\notin \mathbb{N} \\
\pi &\notin \mathbb{N} \\
3i &\notin \mathbb{N}
\end{align*}
$$
:::

## Integers

The **integers** are the whole numbers with both signs, including zero:

$$
\mathbb{Z} = \{\ldots, -2, -1, 0, 1, 2, \ldots\}
$$

The letter is from the German *Zahlen*, meaning numbers. Superscripts and subscripts restrict the set in the obvious ways:

- $\mathbb{Z}^+ = \{1,2,3,\ldots\}$
- $\mathbb{Z}^- = \{\ldots,-3,-2,-1\}$
- $\mathbb{Z}_0^+ = \{0,1,2,3,\ldots\}$

:::example
$$
\begin{align*}
1 &\in \mathbb{Z} \\
0 &\in \mathbb{Z} \\
-1 &\in \mathbb{Z} \\
\tfrac{1}{2} &\notin \mathbb{Z} \\
\sqrt{2} &\notin \mathbb{Z} \\
\pi &\notin \mathbb{Z} \\
3i &\notin \mathbb{Z}
\end{align*}
$$

Compared with the natural numbers, only the third line has changed, which is precisely what the extension bought.
:::

## Rational numbers

A **rational number** is one expressible as a fraction of two integers, with a denominator that is not zero:

$$
\mathbb{Q} = \left\{ \frac{p}{q} \;\middle|\; p, q \in \mathbb{Z} \land q \neq 0 \right\}
$$

The letter is for *quotient*. An equivalent characterization is often quicker to apply: a number is rational exactly when its decimal expansion terminates or eventually repeats.

The representation is not unique, since $\tfrac{6}{8}$ and $\tfrac{3}{4}$ are the same number, but it becomes unique once the fraction is reduced by dividing out the greatest common divisor and the sign is put in the numerator.

:::example
The number $0.75$ is rational, both because it terminates and because it can be written as a fraction:

$$
0.75 = \frac{3}{4} \in \mathbb{Q}
$$

The unreduced form names the same number, and cancelling the common factor $2$ twice returns the reduced one:

$$
\frac{6}{8} = \frac{3}{4} \in \mathbb{Q}
$$

Repeating decimals are rational too:

$$
0.3333\ldots = 0.\overline{3} = \frac{1}{3} \in \mathbb{Q}
$$
:::

### Irrational numbers

An **irrational number** is a real number that is not rational, so it cannot be written as a fraction of integers and its decimal expansion runs on forever without ever settling into a repeating block. The set is written $\mathbb{R} \setminus \mathbb{Q}$, or sometimes $\mathbb{I}$.

:::example
$$
\pi = 3.14159265\ldots
\qquad\qquad
\sqrt{2} = 1.41421356\ldots
$$

Both are irrational. Note that this is a fact about particular numbers and not about the square root symbol, since

$$
\sqrt{9} = 3 \in \mathbb{N}
$$

is as rational as any number gets. A square root is irrational exactly when the number under it is not a perfect square.
:::

That $\sqrt{2}$ is irrational is not obvious and has to be proved. The argument assumes the opposite, writes $\sqrt{2}$ as a fully reduced fraction, and derives that the numerator and denominator are both even, contradicting the reduction. It is the classic first example of proof by contradiction and is worked through in full on [[proofs]].

For $\pi$ the situation is different in kind. Lambert proved it irrational in 1761, and Lindemann proved something stronger in 1882: there are no rational coefficients $a_0, a_1, \ldots, a_n$, not all zero, with

$$
a_0 + a_1 \pi + a_2 \pi^2 + \cdots + a_n \pi^n = 0
$$

A number that is a root of some non-zero polynomial with rational coefficients is called **algebraic**, and one that is not is **transcendental**. Lindemann's theorem says $\pi$ is transcendental, and that immediately gives irrationality, because every rational number $\tfrac{p}{q}$ is a root of the degree-one polynomial $qx - p$. So being a root of no such polynomial rules out being rational. The implication runs in one direction only: $\sqrt{2}$ is irrational and still algebraic, since it is a root of $x^2 - 2$.

![Algebraic and rational are two different cuts through $\mathbb{R}$, and $\sqrt{2}$ is what separates them: irrational, and yet a root of the polynomial written under it. Transcendental is the outer ring, so it forces irrational while irrational forces nothing.|560](../../../assets/number-sets/algebraic-and-transcendental.webp)

:::warning
The requirement that the coefficients be rational is not decoration. Every real number, $\pi$ included, is a root of a polynomial with *real* coefficients, namely $x - \pi$. It is the restriction to rational coefficients that makes transcendence a meaningful and hard-won property.
:::

## Real numbers

The **real numbers** $\mathbb{R}$ are the rationals and irrationals together, which is to say every point on the number line.

![Rational and irrational numbers are interleaved with no pattern a drawing can show, since neither kind holds a stretch of the line to itself. Between any two marks here, of either kind, there are infinitely many more of both.|640](../../../assets/number-sets/real-number-line.webp)

Describing $\mathbb{R}$ as "the line with no gaps" is the right intuition, and making it precise is what the completeness property does. That property, the order structure it depends on, and the consequences drawn from both are the subject of [[real-numbers]].

:::example
$$
\begin{align*}
1 &\in \mathbb{R} \\
0 &\in \mathbb{R} \\
-1 &\in \mathbb{R} \\
\tfrac{1}{2} &\in \mathbb{R} \\
\sqrt{2} &\in \mathbb{R} \\
\pi &\in \mathbb{R} \\
3i &\notin \mathbb{R}
\end{align*}
$$

Only the last line still fails, and closing that gap is what the final extension does.
:::

:::info
Infinity is not a number in the ordinary sense but a concept, describing something without end. It is therefore not an element of any of these sets, and in particular $\infty \notin \mathbb{R}$. The symbol still appears in interval notation and in limits, where it is shorthand for a statement about growing without bound rather than the name of a value. Both uses are on [[countability]].
:::

## Complex numbers

The **complex numbers** $\mathbb{C}$ are the numbers $a + bi$ with $a, b \in \mathbb{R}$, where $i$ is the imaginary unit satisfying $i^2 = -1$. Every real number $r$ is the complex number $r + 0i$, which is why $\mathbb{R} \subset \mathbb{C}$. Their arithmetic, geometry and polar form are on [[complex-numbers]].
