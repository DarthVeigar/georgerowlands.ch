---
title: Numerical Integration
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [math, theory]
status: draft
sources: ["src:49d556fd74"]
---

# Numerical Integration

> Most integrals have no antiderivative you can write down. Compute them anyway.

[[integration-techniques|Symbolic integration]] fails routinely: many perfectly ordinary functions, $e^{-x^2}$ among them, have no antiderivative expressible in elementary functions, and even when one exists it may be too expensive to evaluate. **Numerical integration** approximates the [[riemann-integral|integral]] directly from function values.

## The trapezoid rule

Split the interval $a \leq x \leq b$ into $n$ subintervals of equal width

$$
h = \frac{b - a}{n}
$$

The dividing points are the **nodes**

$$
x_0 = a, \quad x_1 = x_0 + h, \quad \ldots, \quad x_k = a + k h, \quad \ldots, \quad x_n = b
$$

and the function values there are

$$
y_k = f(x_k) = f(a + k h), \qquad k = 0, 1, \ldots, n
$$

![A curve over an interval divided into subintervals, with one subinterval shaded to show the region under the curve approximated by the chord joining the two endpoints, and the tangent drawn for comparison.](../../../assets/numerical-integration/trapezoid-rule.png)

Over each subinterval, replace the curve by the straight **chord** joining its endpoints. The region under that chord is a trapezoid, and a trapezoid with parallel sides $p, q$ and height $h$ has area $\frac{1}{2}(p+q)h$, so the $k$th piece contributes

$$
A_k = \frac{y_{k-1} + y_k}{2}\, h
$$

Summing and collecting terms gives the **trapezoid rule**:

$$
\begin{align*}
\int_{a}^{b} f(x)\,dx &\approx A_1 + A_2 + \cdots + A_n \\
&= \frac{y_0 + y_1}{2}h + \frac{y_1 + y_2}{2}h + \cdots + \frac{y_{n-1} + y_n}{2}h \\
&= \big(y_0 + 2y_1 + 2y_2 + \cdots + 2y_{n-1} + y_n\big)\frac{h}{2} \\
&= \left(\frac{1}{2}\Sigma_1 + \Sigma_2\right) h
\end{align*}
$$

where

$$
\Sigma_1 = y_0 + y_n \quad \text{(the two outer values)}, \qquad \Sigma_2 = y_1 + y_2 + \cdots + y_{n-1} \quad \text{(the inner values)}
$$

Every interior node is counted **twice**, once as the right end of one trapezoid and once as the left end of the next, which is where the factor of $2$ comes from and why only the two endpoints carry half weight.

For continuous $f$, the approximation converges to the exact integral as $n \to \infty$. The error shrinks like $h^2$, so halving the step size quarters the error.

:::note The source labels the outer values wrongly
It gives $\Sigma_1$ as "the two outer values $(y_1, y_n)$". The outermost nodes are $y_0$ and $y_n$; $y_1$ is the first interior value and belongs to $\Sigma_2$, where it carries full weight. Its own expanded sum, which starts $y_0 + 2y_1 + \cdots$, uses the correct grouping.
:::

:::note Simpson's rule is not written up
The source opens a `## Simpsonsche Formel` heading and leaves two video links under it with no content. Left open here.

For reference, the idea is the obvious next step: where the trapezoid rule fits a straight line through two nodes, Simpson's rule fits a **parabola** through three, which integrates cubics exactly and brings the error down from $h^2$ to $h^4$.
:::

:::note Translated from German
This source, like [[fourier-series]], is written in German. It also supplies a second figure showing the trapezoid area formula $A = \frac{1}{2}(p+q)h$ beside its application to $[a,b]$; that is one line of algebra and is written out above rather than reproduced as an image.
:::
