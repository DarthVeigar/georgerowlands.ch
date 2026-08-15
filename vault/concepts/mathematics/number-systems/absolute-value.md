---
title: Absolute Value
type: concept
created: 2026-07-03
updated: 2026-07-03
tags: [math]
status: draft
sources: ["src:bd8c72f154"]
---

# Absolute value

The **absolute value** of a real number $x$, written $|x|$, strips off its sign. It is defined piecewise:

$$
|x| = \begin{cases} x & \text{if } x \geq 0 \\ -x & \text{if } x < 0 \end{cases}
$$

If the number is already non-negative, the absolute value leaves it alone. If it is negative, the absolute value flips the sign to give the positive version.

The most useful way to picture it is as a **distance**: $|x|$ is how far $x$ sits from $0$ on the number line, regardless of which side. That is why $|4|$ and $|-4|$ are both $4$. More generally $|x - y|$ is the distance between $x$ and $y$, a reading that carries straight over to vectors and underpins the notion of distance used throughout geometry and algorithms.

![The absolute value is the distance from zero on the number line: both 4 and -4 are distance 4 away.|560](../../../assets/absolute-value/number-line.png)

:::example
$$
\begin{align*}
|3| &= 3 & |-3| &= 3 \\
|0| &= 0 & \left|-\tfrac{1}{2}\right| &= \tfrac{1}{2} \\
|5 - 7| &= |-2| = 2 & |-3.14| &= 3.14
\end{align*}
$$
:::

## Properties

A few properties are used constantly:

- **Non-negativity**: $|x| \geq 0$ for every real $x$.
- **Identity of indiscernibles**: $|x| = 0$ if and only if $x = 0$.
- **Bounding**: $-|x| \leq x \leq |x|$, and in particular $x \leq |x|$, for every real $x$.
- **Triangle inequality**: $|x + y| \leq |x| + |y|$.
- **Reverse triangle inequality**: $|x + y| \geq \big||x| - |y|\big|$.

Non-negativity, the identity, and the bounding property are immediate from the definition. The two triangle inequalities are the ones worth proving, since they are the whole reason absolute value generalizes to a **distance** on more complicated spaces.

:::proof Triangle inequality
Start from the bounding property applied to each number:

$$
-|x| \leq x \leq |x| \qquad -|y| \leq y \leq |y|
$$

Add the two chains term by term:

$$
-\big(|x| + |y|\big) \leq x + y \leq |x| + |y|
$$

A statement of the form $-c \leq z \leq c$ (with $c \geq 0$) says exactly that $|z| \leq c$. With $z = x+y$ and $c = |x|+|y|$ this is

$$
|x + y| \leq |x| + |y|
$$
:::

:::proof Reverse triangle inequality
Apply the triangle inequality to $x = (x + y) + (-y)$:

$$
|x| = \big|(x+y) + (-y)\big| \leq |x + y| + |y|
$$

so $|x| - |y| \leq |x + y|$. By symmetry (swap the roles of $x$ and $y$) also $|y| - |x| \leq |x + y|$. A number is at most $|x+y|$ and so is its negative, therefore their common absolute value is too:

$$
\big||x| - |y|\big| \leq |x + y|
$$
:::

:::note Why the triangle inequality matters
The name is geometric. For vectors it becomes $\lVert \mathbf{u} + \mathbf{v} \rVert \leq \lVert \mathbf{u} \rVert + \lVert \mathbf{v} \rVert$: the straight path from a point to a destination is never longer than a detour through a third point, the two sides of a triangle beat the third. This inequality is one of the axioms that make $|x - y|$ (and its vector version) a valid **distance** or metric, which is what lets algorithms reason about "closeness", from nearest-neighbor search to bounding errors in numerical methods.
:::
