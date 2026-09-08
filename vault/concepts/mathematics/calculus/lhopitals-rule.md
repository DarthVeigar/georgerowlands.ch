---
title: L'Hôpital's Rule
type: concept
created: 2026-08-28
updated: 2026-08-28
tags: [math]
status: draft
sources: ["src:5e8d5436c4", "src:77d07eb5b4"]
---

# L'Hôpital's Rule

The [[limits-of-functions#limit-laws|limit laws]] fail on indeterminate forms. A quotient whose numerator and denominator both tend to $0$, or both to $\infty$, can converge to anything at all, because the answer depends on which part collapses faster. L'Hôpital's rule reads that off from the derivatives, replacing a quotient of functions with a quotient of their rates of change.

The rule rests on a strengthening of the [[mean-value-theorem|mean value theorem]] to two functions at once.

## Extended mean value theorem

The mean value theorem says that for $f$ continuous on $[a,b]$ and differentiable on $(a,b)$ there is a $\xi \in (a,b)$ with

$$
f'(\xi) = \frac{f(b)-f(a)}{b-a}
$$

The **extended** (or Cauchy) version compares two functions on the same interval. If $f$ and $g$ are continuous on $[a,b]$, differentiable on $(a,b)$, and $g'(x) \neq 0$ throughout $(a,b)$, then there is a $\xi \in (a,b)$ with

$$
g'(\xi)\big(f(b)-f(a)\big) = f'(\xi)\big(g(b)-g(a)\big)
$$

and when $g(b) \neq g(a)$ this rearranges into the form that matters:

$$
\frac{f(b)-f(a)}{g(b)-g(a)} = \frac{f'(\xi)}{g'(\xi)}
$$

The **ratio** of the two average rates of change is achieved as the ratio of their instantaneous rates, at a single shared point. Taking $g(x) = x$ recovers the ordinary theorem, since then $g' = 1$ and the denominators become $b - a$.

:::proof
Apply Rolle's theorem to a combination built to have equal endpoint values:

$$
h(x) = \big(g(b)-g(a)\big)f(x) - \big(f(b)-f(a)\big)g(x)
$$

Evaluating at both ends gives the same thing, since the cross terms match:

$$
h(a) = h(b) = f(a)g(b) - g(a)f(b)
$$

$h$ inherits continuity on $[a,b]$ and differentiability on $(a,b)$ from $f$ and $g$, so [[mean-value-theorem#rolles-theorem|Rolle's theorem]] gives a $\xi \in (a,b)$ with $h'(\xi) = 0$:

$$
\begin{align*}
0 &= \big(g(b)-g(a)\big)f'(\xi) - \big(f(b)-f(a)\big)g'(\xi) \\
\big(g(b)-g(a)\big)f'(\xi) &= \big(f(b)-f(a)\big)g'(\xi)
\end{align*}
$$

which is the claim, and dividing gives the ratio form.
:::

## The rule

Let $f, g: [a,b] \to \mathbb{R}$ be differentiable on $(a,b)$ with

- $g'(x) \neq 0$ for all $x \in (a,b)$,
- $\lim_{x \to b^-} f(x) = \lim_{x \to b^-} g(x) = 0$, or both limits are $\pm\infty$,
- $\lim_{x \to b^-} \frac{f'(x)}{g'(x)} = L$ exists, finite or $\pm\infty$.

Then

$$
\lim_{x \to b^-} \frac{f(x)}{g(x)} = \lim_{x \to b^-} \frac{f'(x)}{g'(x)} = L
$$

The same holds for right-hand limits $x \to a^+$, for two-sided limits, and for $b = \pm\infty$ with the interval adjusted.

The extended mean value theorem is what connects the two ratios: near the point, the ratio of the functions is the ratio of their average changes, which the theorem converts into a ratio of derivatives at some interior point that is dragged along as the limit is taken.

Three cautions come with it.

1. **Only indeterminate forms.** The rule applies to $\frac{0}{0}$ and $\frac{\pm\infty}{\pm\infty}$. Applied to a determinate form it gives the wrong answer, so the form has to be checked before differentiating, every time.
2. **Other forms must be rewritten first.** Expressions of the form $0 \cdot \infty$, $\infty - \infty$, $0^0$, $1^\infty$ or $\infty^0$ are indeterminate but not quotients. Taking a reciprocal turns a product into a quotient, and taking a logarithm turns an exponential form into a product, which can then be turned into a quotient.
3. **The rule may be applied repeatedly**, as long as the conditions hold again at each step, which they must be rechecked for.

:::example Logarithm against any power
For $a > 0$:

$$
\lim_{x \to \infty} \frac{\ln x}{x^a}
$$

Both parts tend to $\infty$, so the form is $\frac{\infty}{\infty}$:

$$
\begin{align*}
\lim_{x \to \infty} \frac{\ln x}{x^a}
&= \lim_{x \to \infty} \frac{\frac{1}{x}}{ax^{a-1}} \\
&= \lim_{x \to \infty} \frac{1}{ax^a} \\
&= 0
\end{align*}
$$

The logarithm grows more slowly than every power of $x$, however small the exponent. This is the continuous counterpart of $\frac{n^b}{r^n} \to 0$ from [[monotone-convergence#geometric-sequences|geometric sequences]], and both are why logarithmic factors are negligible against polynomial ones in [[computational-complexity|complexity analysis]].
:::

:::example Rewriting a product
$$
\lim_{x \to 0^+} x\ln x
$$

The form is $0 \cdot (-\infty)$, which is indeterminate and not a quotient. Moving $x$ into the denominator as $\frac1x$ makes it one:

$$
\lim_{x \to 0^+} x\ln x = \lim_{x \to 0^+} \frac{\ln x}{\frac{1}{x}}
$$

Now the form is $\frac{-\infty}{\infty}$ and the rule applies:

$$
\begin{align*}
\lim_{x \to 0^+} \frac{\ln x}{\frac{1}{x}}
&= \lim_{x \to 0^+} \frac{\frac{1}{x}}{-\frac{1}{x^2}} \\
&= \lim_{x \to 0^+} (-x) \\
&= 0
\end{align*}
$$

The derivatives simplify to something elementary, which is the usual sign that the rewriting was the right one. Moving $\ln x$ into the denominator instead would have produced a worse expression.
:::

:::example Two routes to the same limit
$$
\lim_{x \to 1} \frac{x^3-1}{x^2-1}
$$

Both parts vanish at $x = 1$, giving $\frac{0}{0}$. Differentiating top and bottom:

$$
\begin{align*}
\lim_{x \to 1} \frac{x^3-1}{x^2-1}
&= \lim_{x \to 1} \frac{3x^2}{2x} \\
&= \lim_{x \to 1} \frac{3x}{2} = \frac{3}{2}
\end{align*}
$$

Factoring reaches the same place without any derivatives, since the shared root is exactly the factor causing the trouble:

$$
\begin{align*}
\lim_{x \to 1} \frac{x^3-1}{x^2-1}
&= \lim_{x \to 1} \frac{(x-1)(x^2+x+1)}{(x-1)(x+1)} \\
&= \lim_{x \to 1} \frac{x^2+x+1}{x+1} \\
&= \frac{3}{2}
\end{align*}
$$

Substituting $x = 1$ at the start is what fails, because the expression is undefined there. Both methods remove the common vanishing factor, one by cancelling it and the other by differentiating past it.
:::
