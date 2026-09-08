---
title: Derivative Rules
type: concept
created: 2026-08-28
updated: 2026-08-28
tags: [math]
status: draft
sources: ["src:5e8d5436c4"]
---

# Derivative Rules

Computing every derivative from the [[differentiable-functions|limit definition]] is possible and impractical. The rules below let a derivative be assembled from the derivatives of a function's parts, and each is proved from the limit definition once so it never has to be used again.

## Constant and factor rules

A constant function has no slope:

$$
f(x) = c \implies f'(x) = 0
$$

and a constant factor passes straight through the derivative:

$$
f(x) = c \cdot g(x) \implies f'(x) = c \cdot g'(x)
$$

:::proof
The constant comes out of the difference quotient before the limit is taken, and out of the limit by the [[limits-of-functions#limit-laws|constant multiple law]]:

$$
\begin{align*}
f'(x_0) &= \lim_{h \to 0} \frac{c\,g(x_0+h) - c\,g(x_0)}{h} \\
&= c \lim_{h \to 0} \frac{g(x_0+h) - g(x_0)}{h} \\
&= c\,g'(x_0)
\end{align*}
$$
:::

:::example
For $f(x) = 5\sin x$ the factor $5$ steps aside and the known derivative of $\sin$ finishes it:

$$
f'(x) = 5\cos x
$$
:::

## Summation rule

$$
f(x) = a(x) \pm b(x) \implies f'(x) = a'(x) \pm b'(x)
$$

:::proof
The difference quotient splits into two, and the sum law for limits separates them:

$$
\begin{align*}
f'(x_0) &= \lim_{h \to 0} \frac{a(x_0+h) \pm b(x_0+h) - [a(x_0) \pm b(x_0)]}{h} \\
&= \lim_{h \to 0} \frac{a(x_0+h) - a(x_0)}{h} \pm \lim_{h \to 0} \frac{b(x_0+h) - b(x_0)}{h} \\
&= a'(x_0) \pm b'(x_0)
\end{align*}
$$

Splitting the limit in two requires both to exist, which is why both functions must be differentiable.
:::

:::example
For $f(x) = 3x^2 + 5x - 7$ the summation and factor rules reduce it to known pieces:

$$
f'(x) = 3 \cdot 2x + 5 \cdot 1 + 0 = 6x + 5
$$
:::

## Product rule

The derivative of a product is **not** the product of the derivatives:

$$
f(x) = a(x)b(x) \implies f'(x) = a'(x)b(x) + a(x)b'(x)
$$

:::proof
The difference $a(x_0+h)b(x_0+h) - a(x_0)b(x_0)$ contains no single difference to work with. Adding and subtracting the mixed term $a(x_0)b(x_0+h)$ creates two:

$$
\begin{align*}
f'(x_0)
&= \lim_{h \to 0} \frac{a(x_0+h)b(x_0+h) - a(x_0)b(x_0+h) + a(x_0)b(x_0+h) - a(x_0)b(x_0)}{h} \\
&= \lim_{h \to 0}\left[b(x_0+h)\frac{a(x_0+h)-a(x_0)}{h} + a(x_0)\frac{b(x_0+h)-b(x_0)}{h}\right] \\
&= b(x_0)a'(x_0) + a(x_0)b'(x_0)
\end{align*}
$$

The step $b(x_0+h) \to b(x_0)$ uses continuity of $b$, which differentiability supplies. Two terms appear because each factor is allowed to change while the other is held fixed, which is exactly what the two summands record.
:::

:::example
For $f(x) = x^2 \sin x$, with $a(x) = x^2$ and $b(x) = \sin x$:

$$
f'(x) = 2x\sin x + x^2\cos x
$$
:::

## Quotient rule

For $b(x) \neq 0$:

$$
f(x) = \frac{a(x)}{b(x)} \implies f'(x) = \frac{a'(x)b(x) - a(x)b'(x)}{[b(x)]^2}
$$

:::proof
Write the quotient as the product $a \cdot \frac{1}{b}$ and apply the product rule, using $\left(\frac{1}{b}\right)' = -\frac{b'}{b^2}$, which is itself the chain rule applied to the reciprocal:

$$
\begin{align*}
f'(x) &= a'(x)\frac{1}{b(x)} + a(x)\left(-\frac{b'(x)}{[b(x)]^2}\right) \\
&= \frac{a'(x)}{b(x)} - \frac{a(x)b'(x)}{[b(x)]^2} \\
&= \frac{a'(x)b(x) - a(x)b'(x)}{[b(x)]^2}
\end{align*}
$$

The minus sign, and the asymmetry that distinguishes this from the product rule, both come from differentiating the reciprocal.
:::

:::example Tangent and cotangent
The tangent is a quotient of functions whose derivatives are known:

$$
\begin{align*}
\tan'(x) &= \frac{\cos x \cos x - \sin x(-\sin x)}{\cos^2 x} \\
&= \frac{\cos^2 x + \sin^2 x}{\cos^2 x} \\
&= \frac{1}{\cos^2 x} = \sec^2 x
\end{align*}
$$

using the Pythagorean identity in the numerator. The result is undefined where $\cos x = 0$, that is at $x = (2k+1)\frac{\pi}{2}$ for $k \in \mathbb{Z}$, which is exactly where $\tan$ itself is undefined.

The cotangent goes the same way, with the numerator collapsing to $-1$ this time:

$$
\begin{align*}
\cot'(x) &= \frac{\sin x(-\sin x) - \cos x \cos x}{\sin^2 x} \\
&= \frac{-(\sin^2 x + \cos^2 x)}{\sin^2 x} \\
&= -\frac{1}{\sin^2 x} = -\csc^2 x
\end{align*}
$$

undefined where $\sin x = 0$, at $x = k\pi$.
:::

## Power rule

$$
f(x) = x^n \implies f'(x) = nx^{n-1}
$$

The exponent drops in front as a coefficient and the remaining exponent decreases by one.

:::proof
By [[mathematical-induction|induction]] on $n$, using the product rule.

The base case $n = 1$ is the linear function, with $f'(x) = 1 = 1 \cdot x^0$.

Assume $(x^k)' = kx^{k-1}$. Splitting off one factor and applying the product rule:

$$
\begin{align*}
(x^{k+1})' &= (x \cdot x^k)' \\
&= 1 \cdot x^k + x \cdot kx^{k-1} \\
&= x^k + kx^k \\
&= (k+1)x^k
\end{align*}
$$

which is the claim at $k+1$. The two terms combining into $k+1$ is the induction doing its work, one term from differentiating the split-off $x$ and $k$ from the hypothesis.
:::

The chain rule extends this from $n \in \mathbb{N}$ to every real exponent, as below.

:::example
$f(x) = x^5$ gives $f'(x) = 5x^4$.
:::

## Inverse function rule

If $f$ is [[inverse-function-theorem|invertible]], differentiable at $x_0$ with $f'(x_0) \neq 0$, and $y_0 = f(x_0)$, then $f^{-1}$ is differentiable at $y_0$ with

$$
(f^{-1})'(y_0) = \frac{1}{f'(x_0)}
$$

Reflecting a graph in the diagonal swaps rise and run, so the slope inverts. The condition $f'(x_0) \neq 0$ is what keeps the reflected tangent from being vertical.

:::example
For $f(x) = x^2$ on $x \geq 0$, with $f'(x) = 2x$, the inverse is $f^{-1}(y) = \sqrt y$ and

$$
(f^{-1})'(y) = \frac{1}{2x_0} = \frac{1}{2\sqrt y}
$$
:::

:::example The logarithm
For $f(x) = e^x$, with $f'(x) = e^x$, the inverse is $\ln$, and expressing $x_0$ through $y$ gives the derivative in terms of $y$ alone:

$$
(\ln)'(y) = \frac{1}{e^{\ln y}} = \frac{1}{y}
$$

The derivative of the logarithm is a rational function, which is the fact behind almost every logarithmic integral.
:::

## Chain rule

The chain rule differentiates a composition, and it is the rule that does the most work in practice. For $f: D \to E$ and $g: E \to \mathbb{R}$:

$$
(g \circ h)'(x) = g'(h(x)) \cdot h'(x)
$$

The outer function is differentiated at the inner function's value, then multiplied by the inner derivative. Rates compose by multiplying: if $h$ changes three times as fast as $x$ and $g$ changes twice as fast as $h$, then $g \circ h$ changes six times as fast as $x$.

This is the rule that [[backpropagation|backpropagation]] is built on, where a deep network is one long composition and training needs the derivative of the whole with respect to every parameter inside it.

:::example
$$
f(x) = \exp(x^3 + \sin x)
$$

Take $g(x) = \exp(x)$ and $h(x) = x^3 + \sin x$, so $g'(x) = \exp(x)$ and $h'(x) = 3x^2 + \cos x$:

$$
f'(x) = \exp(x^3 + \sin x)\cdot(3x^2 + \cos x)
$$

A large exponent changes nothing structurally:

$$
f(x) = (17x^7 + x^5 + 2 + e^x)^{2025}
$$

with $g(x) = x^{2025}$ and $h(x) = 17x^7 + x^5 + 2 + e^x$:

$$
f'(x) = 2025(17x^7 + x^5 + 2 + e^x)^{2024}\cdot(119x^6 + 5x^4 + e^x)
$$
:::

### The power rule for real exponents

The chain rule extends the power rule from natural numbers to every real exponent, using the [[inverse-function-theorem#properties-of-the-logarithm|definition of a general power]]:

$$
f(x) = x^n = \exp(n\ln x) \qquad (x > 0)
$$

With $g(x) = \exp(x)$ and $h(x) = n\ln x$, so $h'(x) = \frac{n}{x}$:

$$
\begin{align*}
f'(x) &= \exp(n\ln x)\cdot \frac{n}{x} \\
&= x^n \cdot \frac{n}{x} \\
&= nx^{n-1}
\end{align*}
$$

The same formula, now for every $n \in \mathbb{R}$.

:::example Negative exponents
For $f(x) = \frac{1}{x^2}$ the quotient rule gives

$$
\begin{align*}
f'(x) &= \frac{0 \cdot x^2 - 1 \cdot 2x}{(x^2)^2} \\
&= \frac{-2x}{x^4} = -\frac{2}{x^3}
\end{align*}
$$

and the power rule on $f(x) = x^{-2}$ gives the same in one step:

$$
f'(x) = -2x^{-3} = -\frac{2}{x^3}
$$
:::

:::example Fractional exponents
For $f(x) = \sqrt[3]{x} = x^{1/3}$:

$$
f'(x) = \frac{1}{3}x^{-2/3} = \frac{1}{3\sqrt[3]{x^2}}
$$

Roots need no rule of their own, being powers with fractional exponents.
:::

## Higher order derivatives

Differentiating the derivative gives more information about the shape of the graph. $f$ is **$n$ times differentiable** for $n \geq 2$ when its $(n-1)$-th derivative is differentiable, and the **$n$-th derivative** is

$$
f^{(n)}(x) = \left(f^{(n-1)}\right)'(x)
$$

$f$ is **$n$ times continuously differentiable** when $f^{(n)}$ is also continuous. These classes are named $C^1, C^2, \dots, C^k$, and the degree of differentiability is called the **smoothness** of the function. Infinitely differentiable functions form $C^\infty$, the **smooth** functions. Since differentiability implies continuity, the classes nest:

$$
C^\infty \subset \dots \subset C^2 \subset C^1 \subset C^0
$$

with $C^0$ the merely continuous functions.

The rules carry upwards, with one surprise:

- **Sums** are termwise, $(f+g)^{(n)} = f^{(n)} + g^{(n)}$.
- **Products** need the **general Leibniz rule**, which distributes $n$ differentiations across two factors in every possible way:

$$
(fg)^{(n)}(x) = \sum_{k=0}^{n} \binom{n}{k} f^{(k)}(x)\,g^{(n-k)}(x)
$$

  The [[binomial-coefficient|binomial coefficients]] appear for the same reason as in $(a+b)^n$: each of the $n$ differentiations lands on one factor or the other, and $\binom{n}{k}$ counts the ways to hit $f$ exactly $k$ times.

- **Quotients** stay in the class, so if $b(x) \neq 0$ throughout $D$ then $\frac{a}{b}$ is $n$ times differentiable wherever $a$ and $b$ are.
- **Compositions** stay in the class too, so $g \circ f$ is $n$ times differentiable when both parts are.
