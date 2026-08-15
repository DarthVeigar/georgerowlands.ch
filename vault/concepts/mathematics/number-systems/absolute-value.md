---
title: Absolute Value
type: concept
created: 2026-07-03
updated: 2026-08-11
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

![Stripping the sign is measuring a length, and the two readings are the same measurement. From zero it gives $|x|$, so $4$ and $-4$ are both four away, and between any two points it gives $|x - y|$, which is what makes the definition worth having.|620](../../../assets/absolute-value/distance-on-the-line.webp)

Graphed, that makes $|x|$ a single line with half of it reflected. The part of $y = x$ lying below the horizontal axis is flipped up across it, becoming $y = -x$, and the two halves meet in a corner at the origin.

![Folding $y = x$ upward across the axis is the whole operation, and halfway through the fold the moving half lies flat on the mirror it is turning about. What stays behind dashed is the only part of $y = x$ that the absolute value discards.|440](../../../assets/absolute-value/absolute-value-graph.webp)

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

The triangle inequality is an inequality rather than an equation because of cancellation, and on the line that is visible directly. Two numbers of the same sign are two steps the same way, and their lengths add to give exactly $|x| + |y|$. Two of opposite signs walk out and part-way back, so the distance from the start falls short of the ground covered.

![Adding is walking twice, and the absolute value measures only where the walk ends up. Same signs put the bound $|x| + |y|$ exactly, and opposite signs cancel, which is the only way the inequality is ever strict.|600](../../../assets/absolute-value/same-sign-or-not.webp)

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
The name is geometric. For vectors it becomes $\lVert \mathbf{u} + \mathbf{v} \rVert \leq \lVert \mathbf{u} \rVert + \lVert \mathbf{v} \rVert$, which [[inner-product]] states as one of the defining properties of a norm and proves for the Euclidean one: the straight path from a point to a destination is never longer than a detour through a third point, the two sides of a triangle beat the third.

![The two grey arrows are the detour and the accented one is the direct route, which is never the longer of the two. Cancellation on the line becomes a corner to cut here, and equality survives only when the two vectors point the same way and there is no corner.|440](../../../assets/absolute-value/triangle-inequality.webp)

This inequality is one of the axioms that make $|x - y|$ (and its vector version) a valid **distance** or metric, which is what lets algorithms reason about "closeness", from nearest-neighbor search to bounding errors in numerical methods.
:::

## The derivative

Away from the origin the absolute value *is* one of two straight lines, so there is nothing to differentiate. On $x > 0$ it is $x$, with slope $1$; on $x < 0$ it is $-x$, with slope $-1$. The derivative is therefore the **sign function**:

$$
\frac{d}{dx}|x| = \operatorname{sgn}(x) = \begin{cases} 1 & x > 0 \\ -1 & x < 0 \end{cases}
$$

which for $x \neq 0$ can also be written $\tfrac{x}{|x|}$, since dividing a number by its own size leaves exactly its sign behind.

![Every point but one has a slope, and there are only two slopes to have. The jump between them is not a gap waiting to be filled in, because the two values never approach each other on the way to the origin.|420](../../../assets/absolute-value/derivative-of-absolute-value.webp)

The origin is missing from that formula, and not by oversight. A derivative is a limit of difference quotients, and at $0$ the quotient is

$$
\frac{|0 + h| - |0|}{h} = \frac{|h|}{h}
$$

which equals $+1$ for every positive $h$ and $-1$ for every negative one, however small. It never settles.

:::proof $|x|$ is not differentiable at $0$
A two-sided limit exists only when both one-sided limits exist and agree. From the right, $h > 0$ gives $|h| = h$, so

$$
\lim_{h \to 0^+} \frac{|h|}{h} = \lim_{h \to 0^+} \frac{h}{h} = 1
$$

From the left, $h < 0$ gives $|h| = -h$, so

$$
\lim_{h \to 0^-} \frac{|h|}{h} = \lim_{h \to 0^-} \frac{-h}{h} = -1
$$

The two one-sided limits are $1$ and $-1$, which differ, so $\lim_{h \to 0} \tfrac{|h|}{h}$ does not exist and $|x|$ has no derivative at $0$. $\blacksquare$
:::

Geometrically the failure is the corner. A tangent is the one line a graph settles onto, and a corner offers no single candidate: every slope between the two one-sided answers gives a line that touches the origin without ever crossing the graph.

![No line here is the tangent, because too many qualify. The two extremes lie along the branches themselves and are the one-sided limits from the proof, and every slope between them touches the corner from below.|440](../../../assets/absolute-value/no-tangent-at-zero.webp)

That fan has a name rather than being a defect. For a convex function, any slope $g$ satisfying $|x| \geq g\,x$ for every $x$ is a **subgradient** at the origin, and the set of them is exactly $[-1, 1]$, the interval the figure sweeps out. Optimization uses subgradients precisely where derivatives run out, which is what makes $L_1$ penalties workable: the absolute value is the one-dimensional $L_1$ norm, and this corner is the reason [[linear-regression|Lasso]] has no closed-form solution and is solved by coordinate descent or a proximal method instead. The corner is also where the penalty does its work, since $0$ lies inside $[-1,1]$ and so the origin can be a minimum without any derivative vanishing there.
