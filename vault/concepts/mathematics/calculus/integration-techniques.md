---
title: Integration Techniques
type: concept
created: 2026-08-28
updated: 2026-08-28
tags: [math]
status: draft
sources: ["src:1b58264144"]
---

# Integration Techniques

Differentiation is mechanical: the [[derivative-rules|rules]] decompose any expression until only known derivatives remain. Integration has no such procedure. What it has are techniques, each one a differentiation rule run backwards, and choosing which to apply is a matter of recognising the shape of the integrand.

## Integration by parts

Integration by parts inverts the [[derivative-rules#product-rule|product rule]], and handles integrands that are a product of something easy to differentiate and something easy to integrate, such as $x e^x$.

$$
\int f(x)g'(x)\,dx = f(x)g(x) - \int f'(x)g(x)\,dx
$$

and for a definite integral:

$$
\int_a^b f(x)g'(x)\,dx = \big[f(x)g(x)\big]_a^b - \int_a^b f'(x)g(x)\,dx
$$

The integral is not solved outright, it is traded for another one. The technique pays off only when the new integral is easier than the old, which is what makes the split into $f$ and $g'$ the entire skill.

:::proof
Start from the product rule and isolate one of the two terms:

$$
\begin{align*}
\big(f(x)g(x)\big)' &= f'(x)g(x) + f(x)g'(x) \\
f(x)g'(x) &= \big(f(x)g(x)\big)' - f'(x)g(x)
\end{align*}
$$

Integrating both sides, and using that integrating a derivative returns the function by the [[antiderivatives#fundamental-theorem-of-calculus|fundamental theorem]]:

$$
\begin{align*}
\int f(x)g'(x)\,dx &= \int \big(f(x)g(x)\big)'\,dx - \int f'(x)g(x)\,dx \\
&= f(x)g(x) - \int f'(x)g(x)\,dx
\end{align*}
$$

For the definite version, the first integral evaluates to $\big[f(x)g(x)\big]_a^b$ instead.
:::

:::example A product of a polynomial and an exponential
$$
\int_0^1 x e^x\,dx
$$

Take $f(x) = x$ and $g'(x) = e^x$, so that $f'(x) = 1$ and $g(x) = e^x$. Differentiating $x$ removes it entirely, which is the point of the choice:

$$
\begin{align*}
\int_0^1 x e^x\,dx
&= \big[xe^x\big]_0^1 - \int_0^1 1 \cdot e^x\,dx \\
&= (1 \cdot e - 0) - \big[e^x\big]_0^1 \\
&= e - (e - 1) \\
&= 1
\end{align*}
$$

The other split is legal and useless. Taking $f(x) = e^x$ and $g'(x) = x$ gives $g(x) = \frac{x^2}{2}$, and the remaining integral is

$$
\int_0^1 e^x x\,dx = \left[e^x\frac{x^2}{2}\right]_0^1 - \int_0^1 e^x\frac{x^2}{2}\,dx = \frac{e}{2} - \frac{1}{2}\int_0^1 x^2 e^x\,dx
$$

The polynomial factor has gained a degree rather than lost one, so the new integral is harder. The rule of thumb: differentiate the factor that simplifies, integrate the one that does not get worse.
:::

:::example Integrating the logarithm by inventing a product
$\ln(x)$ is not a product, and multiplying by $1$ makes it one:

$$
\int \ln(x)\,dx = \int \ln(x) \cdot 1\,dx
$$

Take $f(x) = \ln(x)$ and $g'(x) = 1$, so $f'(x) = \frac{1}{x}$ and $g(x) = x$. The reciprocal then cancels against $x$:

$$
\begin{align*}
\int \ln(x)\,dx &= x\ln(x) - \int \frac{1}{x}\cdot x\,dx \\
&= x\ln(x) - \int 1\,dx \\
&= x\ln(x) - x + C
\end{align*}
$$

The trick works whenever a function is easy to differentiate and hard to integrate, which is exactly when the factor of $1$ should be the part that gets integrated.
:::

## Integration by substitution

Substitution, also called u-substitution or change of variables, inverts the [[derivative-rules#chain-rule|chain rule]]. It applies when the integrand is a composition multiplied by the inner function's derivative:

$$
\int f(g(x))\,g'(x)\,dx
$$

For $g: [a,b] \to \mathbb{R}$ continuously differentiable with $g([a,b]) \subseteq I$, and $f: I \to \mathbb{R}$ continuous:

$$
\int_a^b f(g(x))\,g'(x)\,dx = \int_{g(a)}^{g(b)} f(u)\,du
$$

and for indefinite integrals, with a back-substitution at the end:

$$
\int f(g(x))\,g'(x)\,dx = \int f(u)\,du = F(u) + C = F(g(x)) + C
$$

Substitution relabels the axis. The point $x = a$ becomes $u = g(a)$, the point $x = b$ becomes $u = g(b)$, and the differential transforms by the chain rule:

$$
du = g'(x)\,dx \qquad\Longleftrightarrow\qquad \frac{du}{dx} = g'(x)
$$

The limits must be relabelled along with the variable. Forgetting that is the standard error, and it is avoided entirely in the indefinite case, where there are no limits and the substitution is undone at the end instead.

:::proof
$f$ is continuous, so it has an antiderivative $H$. Applying the chain rule to the composition $H \circ g$ produces the integrand exactly:

$$
(H \circ g)'(x) = H'(g(x))\,g'(x) = f(g(x))\,g'(x)
$$

So the integrand is a derivative, and the fundamental theorem evaluates it:

$$
\begin{align*}
\int_a^b f(g(x))\,g'(x)\,dx &= \int_a^b (H \circ g)'(x)\,dx \\
&= H(g(b)) - H(g(a)) \\
&= \int_{g(a)}^{g(b)} f(u)\,du
\end{align*}
$$

the last step being the fundamental theorem again, now applied to $f$ with $H$ as its antiderivative.
:::

:::example A composition with its derivative present
$$
\int_0^1 (1+x^2)^{2025}\,2x\,dx
$$

Set $u = 1 + x^2$, so $du = 2x\,dx$, which is precisely the factor sitting in the integrand. The limits move to $u(0) = 1$ and $u(1) = 2$:

$$
\int_0^1 (1+x^2)^{2025}\,2x\,dx = \int_1^2 u^{2025}\,du
$$

and what remains is a power:

$$
\int_1^2 u^{2025}\,du = \left[\frac{u^{2026}}{2026}\right]_1^2 = \frac{2^{2026}-1}{2026}
$$

Expanding the original integrand would have produced thousands of terms. The substitution succeeds because $2x$ was already there.
:::

:::example When the derivative is present up to a constant
$$
\int (2x^3+1)^7 x^2\,dx
$$

Set $u = 2x^3 + 1$, so $\frac{du}{dx} = 6x^2$ and $dx = \frac{du}{6x^2}$. The integrand carries $x^2$ rather than $6x^2$, and the constant is no obstacle since constants factor out:

$$
\begin{align*}
\int (2x^3+1)^7 x^2\,dx &= \int u^7 x^2 \frac{du}{6x^2} \\
&= \frac{1}{6}\int u^7\,du \\
&= \frac{1}{6}\cdot\frac{u^8}{8} + C
\end{align*}
$$

Back-substituting:

$$
\frac{(2x^3+1)^8}{48} + C
$$

An indefinite integral can always be checked by differentiating, and the chain rule returns the integrand:

$$
\left(\frac{(2x^3+1)^8}{48}\right)' = \frac{8(2x^3+1)^7 \cdot 6x^2}{48} = (2x^3+1)^7 x^2
$$
:::

:::example A root
$$
\int_0^1 x\sqrt{1+x^2}\,dx
$$

Set $u = 1+x^2$ with $du = 2x\,dx$, and relabel the limits: $x = 0$ gives $u = 1$, and $x = 1$ gives $u = 2$.

$$
\int_0^1 x\sqrt{1+x^2}\,dx = \int_1^2 \sqrt u\,\frac{du}{2} = \frac{1}{2}\int_1^2 u^{1/2}\,du
$$

Since $\left(\frac{2}{3}u^{3/2}\right)' = u^{1/2}$:

$$
\frac{1}{2}\left[\frac{2}{3}u^{3/2}\right]_1^2 = \frac{1}{3}\left(2^{3/2} - 1\right) = \frac{2\sqrt 2 - 1}{3}
$$
:::

:::example An indefinite substitution
$$
\int x e^{x^2}\,dx
$$

which no elementary rule touches directly. Set $u = x^2$, so $du = 2x\,dx$. The integrand has $x$ where $2x$ is wanted, and again the constant is harmless:

$$
\int x e^{x^2}\,dx = \int x e^u \frac{du}{2x} = \frac{1}{2}\int e^u\,du = \frac{1}{2}e^u + C
$$

Because this is indefinite, the limits need no attention and the substitution is undone instead:

$$
\frac{1}{2}e^{x^2} + C
$$

Note how narrow the success is. The nearby $\int e^{x^2}\,dx$, without the factor of $x$, has no elementary antiderivative at all.
:::

## Integration using partial fractions

Rational functions are integrated by decomposing them into simpler fractions, each of which is integrable in closed form, and then applying [[riemann-integral#linearity|linearity]].

The method applies directly only to **proper** rational functions, where the denominator's degree exceeds the numerator's:

$$
\text{proper: } f(x) = \frac{x^3+x^2+x+1}{x^4+3x+3}
\qquad\qquad
\text{improper: } f(x) = \frac{x^3+x^2+x+1}{x^2+5x+1}
$$

An improper one is first split by polynomial division into a polynomial part plus a proper remainder, which is always possible. The denominator is then factored into linear factors by finding its roots, the decomposition into partial fractions is carried out, and the sum rule integrates the pieces separately.

This section is a sketch rather than a worked treatment, and the decomposition step itself is not developed here.
