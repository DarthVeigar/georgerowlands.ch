---
title: Differentiable Functions
type: concept
created: 2026-08-28
updated: 2026-08-28
tags: [math, theory]
status: draft
sources: ["src:5e8d5436c4"]
---

# Differentiable Functions

A line $y = mx + b$ has one slope, the same at every point, and reading it off is a matter of rearranging. A curve has a different slope at every point, and the derivative is what makes "the slope at a point" mean something.

## From secants to the tangent

The slope between two points can always be computed. Taking a second point $x_1$ alongside $x_0$ and drawing the **secant line** through $P_0(x_0, f(x_0))$ and $P_1(x_1, f(x_1))$ gives the **difference quotient**:

$$
m = \frac{f(x_1) - f(x_0)}{x_1 - x_0} = \frac{\Delta f}{\Delta x}
$$

which is a genuine slope, of the secant rather than of $f$.

Moving $x_1$ towards $x_0$ makes the secant hug the curve more closely, and the slope it reports becomes a better description of the curve at $x_0$. Writing the displacement as $h$ and sending it to zero turns the secant into the **tangent**:

$$
m = \lim_{\Delta x \to 0} \frac{f(x_0 + \Delta x) - f(x_0)}{\Delta x} = \lim_{h \to 0} \frac{f(x_0+h) - f(x_0)}{h}
$$

The quotient is undefined at $h = 0$, which is why this has to be a [[limits-of-functions|limit]] and not an evaluation. The limit looks at a punctured neighbourhood, exactly the case the limit was built for.

With the slope in hand the tangent line follows, since the point-slope form supplies the intercept $b = f(x_0) - m x_0$:

$$
T(x) = f(x_0) + m(x - x_0)
$$

**Definition.** $f$ is **differentiable at $x_0$** when $x_0$ is an [[limits-of-functions#accumulation-points|accumulation point]] of the domain and the limit exists:

$$
f \text{ differentiable at } x_0 \iff \lim_{h \to 0} \frac{f(x_0+h) - f(x_0)}{h} \text{ exists}
$$

The limit is written $f'(x_0)$ or $\frac{df}{dx}(x_0)$. When it exists at every point of $D$, the assignment $x \mapsto f'(x)$ is the **derivative function**:

$$
f'(x) = \lim_{h \to 0} \frac{f(x+h) - f(x)}{h} \qquad \forall x \in D
$$

:::example Constant function
For $f(x) = c$ the numerator is identically zero:

$$
\lim_{x \to x_0} \frac{c - c}{x - x_0} = \lim_{x \to x_0} \frac{0}{x - x_0} = 0
$$

so $f'(x_0) = 0$ everywhere. A flat graph has flat tangents.
:::

:::example Linear function
For $f(x) = mx + b$ the difference quotient cancels exactly, with no limit left to take:

$$
\begin{align*}
\lim_{x \to x_0} \frac{mx + b - (mx_0 + b)}{x - x_0}
&= \lim_{x \to x_0} \frac{m(x-x_0)}{x-x_0} \\
&= m
\end{align*}
$$

The derivative of a linear function is its slope, and the tangent to a line is the line itself.
:::

:::example Quadratic function
For $f(x) = x^2$ the difference of squares factors:

$$
\begin{align*}
\lim_{x \to x_0} \frac{x^2 - x_0^2}{x - x_0}
&= \lim_{x \to x_0} \frac{(x-x_0)(x+x_0)}{x-x_0} \\
&= \lim_{x \to x_0} (x + x_0) \\
&= 2x_0
\end{align*}
$$

so $f'(x) = 2x$. The $h$ form expands instead of factoring and lands in the same place:

$$
\begin{align*}
\lim_{h \to 0} \frac{(x_0+h)^2 - x_0^2}{h}
&= \lim_{h \to 0} \frac{2x_0 h + h^2}{h} \\
&= \lim_{h \to 0} (2x_0 + h) \\
&= 2x_0
\end{align*}
$$

The cancellation of $h$ before the limit is the whole trick, and it is what the limit at a punctured point permits.
:::

:::example Absolute value, and where differentiability fails
$$
f(x) = |x| = \begin{cases} x & x \geq 0 \\ -x & x < 0 \end{cases}
$$

Away from the origin each branch is linear. For $x_0 > 0$:

$$
\lim_{x \to x_0} \frac{x - x_0}{x - x_0} = 1
$$

and for $x_0 < 0$ the same computation on the other branch gives $-1$.

At $x_0 = 0$ the two branches disagree, and the [[limits-of-functions#left-and-right-limits|one-sided limits]] show it:

$$
\lim_{x \to 0^+} \frac{|x| - |0|}{x} = 1
\qquad\qquad
\lim_{x \to 0^-} \frac{|x| - |0|}{x} = -1
$$

They differ, so the limit does not exist and $f$ is not differentiable at $0$:

$$
f'(x) = \begin{cases} 1 & x > 0 \\ -1 & x < 0 \\ \text{undefined} & x = 0 \end{cases}
$$

The corner is the obstruction. Zooming in on a corner never makes it look like a line, however far the zoom goes.
:::

## The tangent as an approximation

The tangent is not merely a line touching the graph, it is the best linear approximation to $f$ near $x_0$, and the sense in which that is true can be made exact.

Write $f$ as the tangent plus whatever is left:

$$
f(x) = T(x) + R_{x_0}(x)
$$

For $x \neq x_0$, substituting the tangent and dividing through by $x - x_0$ turns this into a statement about the difference quotient:

$$
\begin{align*}
f(x) &= f(x_0) + f'(x_0)(x - x_0) + R_{x_0}(x) \\
\frac{f(x) - f(x_0)}{x - x_0} &= f'(x_0) + \frac{R_{x_0}(x)}{x - x_0}
\end{align*}
$$

Taking $x \to x_0$ sends the left side to $f'(x_0)$ by definition, and the $f'(x_0)$ on the right cancels it, leaving

$$
\lim_{x \to x_0} \frac{R_{x_0}(x)}{x - x_0} = 0
$$

The remainder does not merely vanish, it vanishes **faster than $x - x_0$ does**. That is the precise sense in which the tangent is a good approximation, and it is stronger than the remainder simply going to zero, which any continuous approximation would give.

Packaging the ratio as its own function,

$$
r(x) = \begin{cases} \dfrac{R_{x_0}(x)}{x - x_0} & x \neq x_0 \\[6pt] 0 & x = x_0 \end{cases}
$$

makes $r$ [[continuous-functions|continuous]] at $x_0$, since $\lim_{x \to x_0} r(x) = 0 = r(x_0)$, which is exactly the [[limits-of-functions#removable-discontinuity|removable discontinuity]] being filled in. Differentiability at $x_0$ then says

$$
f(x) = f(x_0) + f'(x_0)(x-x_0) + r(x)(x-x_0), \qquad r(x_0) = 0
$$

**Weierstrass' differentiability criterion** turns this into a definition. If there is a constant $c$ and a function $r$ continuous at $x_0$ with $r(x_0) = 0$ such that

$$
f(x) = f(x_0) + c(x - x_0) + r(x)(x - x_0)
$$

then $f$ is differentiable at $x_0$ and $f'(x_0) = c$, uniquely. This formulation carries no limit and no quotient, which is why it is the one that generalises to several variables, where "divide by $h$" stops making sense.

## Differentiability implies continuity

$$
f \text{ differentiable at } x_0 \implies f \text{ continuous at } x_0
$$

and consequently, differentiable on $D$ implies continuous on $D$.

The intuition is that a function which looks linear under enough magnification cannot have a jump or a hole there. The Weierstrass form makes it immediate: writing

$$
f(x) = f(x_0) + g(x)(x - x_0)
$$

with $g$ continuous at $x_0$ and $g(x_0) = f'(x_0)$, the second term is a product of something continuous with something vanishing at $x_0$, so $f(x) \to f(x_0)$.

The converse fails. $|x|$ is continuous at $0$, since $\lim_{x \to 0}|x| = 0 = |0|$, and not differentiable there because the one-sided difference quotients disagree:

$$
\lim_{x \to 0^+} \frac{|x| - |0|}{x} = 1 \neq -1 = \lim_{x \to 0^-} \frac{|x| - |0|}{x}
$$

Differentiability is therefore the strictly stronger property. How much stronger is startling: there are functions continuous at every point and differentiable at none.

:::example The exponential function
The derivative of $\exp$ can be computed from the [[double-series#cauchy-product|functional equation]] alone. The difference factors:

$$
\begin{align*}
\exp(x_0 + h) - \exp(x_0) &= \exp(x_0)\exp(h) - \exp(x_0) \\
&= \exp(x_0)\big(\exp(h) - 1\big)
\end{align*}
$$

so the whole difference quotient carries $\exp(x_0)$ outside:

$$
\begin{align*}
\lim_{h \to 0} \frac{\exp(x_0+h) - \exp(x_0)}{h}
&= \exp(x_0) \cdot \lim_{h \to 0} \frac{\exp(h) - 1}{h} \\
&= \exp(x_0) \cdot 1 = \exp(x_0)
\end{align*}
$$

The exponential is its own derivative.

The remaining limit is where the work is, and the [[convergence-tests#exponential-series|power series]] settles it. Subtracting the leading $1$ and dividing by $h$ shifts every term down one power:

$$
\frac{\exp(h) - 1}{h} = 1 + \frac{h}{2!} + \frac{h^2}{3!} + \dots
$$

Every term but the first carries a factor of $h$, so the limit as $h \to 0$ is $1$.
:::

:::example Sine and cosine
The addition formula $\sin(a+b) = \sin a \cos b + \cos a \sin b$ splits the difference quotient into two limits that can be evaluated separately:

$$
\begin{align*}
\sin'(x_0)
&= \lim_{h \to 0} \frac{\sin x_0 \cos h + \cos x_0 \sin h - \sin x_0}{h} \\
&= \sin x_0 \underbrace{\lim_{h \to 0}\frac{\cos h - 1}{h}}_{=\,0}
 + \cos x_0 \underbrace{\lim_{h \to 0}\frac{\sin h}{h}}_{=\,1} \\
&= \cos x_0
\end{align*}
$$

The two bracketed limits come from the [[series-of-functions#trigonometric-identities-from-the-series|series definitions]], by the same shift as for $\exp$:

$$
\frac{\sin h}{h} = 1 - \frac{h^2}{3!} + \frac{h^4}{5!} - \dots \longrightarrow 1
$$

$$
\frac{\cos h - 1}{h} = -\frac{h}{2!} + \frac{h^3}{4!} - \dots \longrightarrow 0
$$

The same computation with the cosine addition formula gives

$$
\cos'(x_0) = -\sin x_0
$$

with the minus sign coming from the $-\sin x_0 \sin h$ term. Both are differentiable on all of $\mathbb{R}$, and therefore continuous there.
:::
