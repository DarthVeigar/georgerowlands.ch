---
title: Trigonometry
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [math, reference]
status: draft
sources: ["src:1476fec2f7"]
---

# Trigonometry

> Six ratios in a right triangle, which turn out to be the same thing as coordinates on a circle.

## The unit circle

The **unit circle** has radius $1$ and is centred at the origin, so every point on it is exactly distance $1$ from the origin.

![A circle of radius 1 centred at the origin, meeting the axes at 1 and -1 in each direction.](../../../assets/trigonometry/unit-circle.png)

It is often cut into four **quadrants**, numbered $1$ to $4$ starting at the top right and going **counter-clockwise**. Counter-clockwise is the positive direction for angles throughout.

## Degrees and radians

Two units measure the same thing.

**Degrees** divide a full circle into $360$ parts. One degree is one of those parts.

**Radians** measure the **arc length** on the unit circle instead. One radian is the angle subtending an arc of one radius. Since a circle of radius $r$ has circumference $2\pi r$, a full turn is $2\pi$ radians, and on the unit circle the circumference is simply $2\pi$.

![A circle of radius 1 marked with the quarter turn as 90 degrees or 0.5 pi, the half turn as 180 degrees or pi, and the full turn as 360 degrees or 2 pi.](../../../assets/trigonometry/radian.png)

Converting between them is one factor:

$$
\text{degrees} \to \text{radians}: \quad x = \alpha \cdot \frac{\pi}{180}, \qquad\qquad
\text{radians} \to \text{degrees}: \quad \alpha = x \cdot \frac{180}{\pi}
$$

Radians are the unit that calculus uses, and not by convention: $\frac{d}{dx}\sin x = \cos x$ and $\lim_{x\to 0}\frac{\sin x}{x} = 1$ are true in radians and false in degrees, where stray factors of $\frac{\pi}{180}$ appear. Every trigonometric function in every numerical library takes radians for this reason.

## The ratios in a right triangle

A **right triangle** has one angle of $90°$. The side opposite it, the longest, is the **hypotenuse** $c$. The two shorter sides are the legs, and relative to a chosen angle $\alpha$ one is **adjacent** ($b$) and the other **opposite** ($a$).

**Pythagoras' theorem** relates them:

$$
a^2 + b^2 = c^2
$$

The six ratios are all the ways of dividing one side by another:

$$
\begin{align*}
\sin(\alpha) &= \frac{a}{c} = \frac{\text{opposite}}{\text{hypotenuse}} \\
\cos(\alpha) &= \frac{b}{c} = \frac{\text{adjacent}}{\text{hypotenuse}} \\
\tan(\alpha) &= \frac{a}{b} = \frac{\text{opposite}}{\text{adjacent}} \\
\csc(\alpha) &= \frac{c}{a} = \frac{\text{hypotenuse}}{\text{opposite}} = \frac{1}{\sin(\alpha)} \\
\sec(\alpha) &= \frac{c}{b} = \frac{\text{hypotenuse}}{\text{adjacent}} = \frac{1}{\cos(\alpha)} \\
\cot(\alpha) &= \frac{b}{a} = \frac{\text{adjacent}}{\text{opposite}} = \frac{1}{\tan(\alpha)}
\end{align*}
$$

Only the first three are separate ideas; the other three are reciprocals, which is why most software provides only $\sin$, $\cos$ and $\tan$.

## Why the circle and the triangle are the same picture

Drop a right triangle into the unit circle with one vertex at the origin and the hypotenuse along the radius. The hypotenuse is then $c = 1$, and every ratio loses its denominator:

$$
\sin(\alpha) = a, \qquad \cos(\alpha) = b
$$

![A unit circle with a radius drawn at angle alpha, the horizontal leg labelled cos(alpha) and the vertical leg labelled sin(alpha), with the radius itself labelled 1.](../../../assets/trigonometry/sine-cosine-on-the-circle.png)

So the point on the unit circle at angle $\alpha$ is exactly $(\cos\alpha, \sin\alpha)$: the cosine is its $x$-coordinate and the sine its $y$-coordinate.

That identification is what turns trigonometry from a fact about triangles into a fact about rotation. Pythagoras becomes the identity

$$
\sin^2\alpha + \cos^2\alpha = 1
$$

which just says the point lies on the circle. It is also why the definitions extend past $90°$, where no right triangle exists but a point on the circle still does, and why sine and cosine are periodic with period $2\pi$: going once round returns to the same point. The connection to [[complex-numbers]] follows immediately, since $e^{i\alpha} = \cos\alpha + i\sin\alpha$ is that point written as a complex number, and it is the identity behind [[fourier-series|Fourier series]].

:::note Mostly empty in the source
The source has eight headings with nothing under them: the law of cosines, the law of sines, and one per function for $\cos$, $\sin$, $\tan$, $\cot$, $\sec$ and $\csc$. Those are left open.

It also supplies a labelled right-triangle figure, which is not reproduced here because its labels are in German; the naming it conveys is written out in the text instead.
:::
