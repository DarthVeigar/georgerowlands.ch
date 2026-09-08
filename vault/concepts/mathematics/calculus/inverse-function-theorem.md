---
title: Inverse Function Theorem
type: concept
created: 2026-08-28
updated: 2026-08-28
tags: [math, theory]
status: draft
sources: ["src:af81d9887e"]
---

# Inverse Function Theorem

Inverting a function requires it to be a bijection, and checking bijectivity by hand is usually awkward. For real functions on an interval, [[continuous-functions|continuity]] and strict monotonicity are enough, and they hand back an inverse with the same two properties.

**The theorem.** If $f: I \to \mathbb{R}$ is continuous and strictly monotonic on an interval $I = [a,b]$, then $f$ has an inverse $f^{-1}: f(I) \to I$ that is also continuous and strictly monotonic, increasing if $f$ increases and decreasing if $f$ decreases.

:::proof
**Injective.** Strict monotonicity gives this immediately. For $x \neq y$ one of $x < y$ or $x > y$ holds, and strict monotonicity turns either into a strict inequality between $f(x)$ and $f(y)$, so $f(x) \neq f(y)$.

**Surjective onto its image.** This is where continuity enters, through the [[continuity-theorems#intermediate-value-theorem|intermediate value theorem]]. Take any $y$ in the image $f(I)$, strictly between $f(a)$ and $f(b)$. The theorem supplies a $c \in (a,b)$ with $f(c) = y$, so every value between the endpoint values is hit. Together with monotonicity this makes $f(I)$ exactly the interval with endpoints $f(a)$ and $f(b)$, and $f: I \to f(I)$ is a bijection.

**The inverse is monotonic.** Suppose $f$ is strictly increasing and take $y_1 < y_2$ in $f(I)$. If $f^{-1}(y_1) \geq f^{-1}(y_2)$ then applying the increasing $f$ preserves that ordering and gives $y_1 \geq y_2$, a contradiction. So $f^{-1}(y_1) < f^{-1}(y_2)$ and the inverse increases too. The decreasing case is identical with the inequalities reversed.

**The inverse is continuous.** Use the [[continuous-functions#continuity-as-a-limit-of-sequences|sequential characterisation]]. Let $y_n \to y_0$ in $f(I)$, write $x_n = f^{-1}(y_n)$ and $x_0 = f^{-1}(y_0)$, and suppose $x_n \not\to x_0$. Then some subsequence stays away from $x_0$, and since it lives in the closed bounded interval $I$, [[cauchy-sequences#the-bolzano-weierstrass-theorem|Bolzano-Weierstrass]] gives a further subsequence converging to some $x^* \in I$ with $x^* \neq x_0$. Continuity of $f$ gives

$$
f(x^*) = \lim_k f(x_{n_k}) = \lim_k y_{n_k} = y_0 = f(x_0)
$$

but $f$ is injective, so $x^* = x_0$, contradicting $x^* \neq x_0$. Hence $x_n \to x_0$, which is continuity of $f^{-1}$ at $y_0$.
:::

The theorem extends to open and unbounded intervals, which is what the two examples below need.

:::example Roots as inverses of powers
Take $f: [0,\infty) \to [0,\infty)$ with $f(x) = x^n$ for $n \in \mathbb{N}$. Restricting to the non-negative reals is what makes it monotonic, since on all of $\mathbb{R}$ an even power folds back on itself.

It is continuous, being a polynomial, and strictly increasing, since $0 \leq x_1 < x_2$ gives $x_1^n < x_2^n$. So it has a continuous, strictly increasing inverse

$$
f^{-1}(y) = y^{1/n}
$$

the $n$-th root function. This is how the root function comes to exist at all, rather than being assumed.

Surjectivity has to be argued without using the root, since the root is what is being constructed. For $y = 0$ take $x = 0$. For $y > 0$ define $g(x) = x^n - y$, which is continuous with $g(0) = -y < 0$, while $g(x) \to \infty$ as $x \to \infty$, so $g$ is positive somewhere. The intermediate value theorem then gives an $x_0$ with $g(x_0) = 0$, that is $x_0^n = y$.
:::

:::example The exponential and the logarithm
Take $f: \mathbb{R} \to (0,\infty)$ with $f(x) = e^x = \exp(x)$, defined by the [[convergence-tests#exponential-series|exponential series]]:

$$
e^x = \sum_{n=0}^{\infty} \frac{x^n}{n!} = 1 + x + \frac{x^2}{2!} + \frac{x^3}{3!} + \dots
$$

At once $\exp(0) = 1$, and for $x > 0$ every term is positive so $\exp(x) > 0$. Negative arguments follow from the [[double-series#cauchy-product|functional equation]] $\exp(a)\exp(b) = \exp(a+b)$: taking $b = -a$ gives

$$
\exp(x)\exp(-x) = \exp(0) = 1
$$

so $\exp(x)$ is never zero and $\exp(-x) = \frac{1}{\exp(x)}$. A continuous function that is positive at $0$ and never zero cannot be negative anywhere, since the intermediate value theorem would force a crossing. So $\exp(x) > 0$ for every real $x$.

It is strictly increasing, since $\exp'(x) = e^x > 0$ everywhere, and therefore injective. Its inverse on $(0,\infty)$ is the natural logarithm $\ln$.
:::

## Properties of the logarithm

With $\ln$ defined as the inverse of $\exp$, every logarithm law is a statement about $\exp$ read backwards, using $e^{\ln(x)} = x$ for $x > 0$ and $\ln(e^y) = y$ for all real $y$. The engine throughout is the functional equation $e^{u+v} = e^u e^v$: the logarithm converts multiplication into addition precisely because the exponential converts addition into multiplication.

**Logarithm of $1$.** Since $e^0 = 1$, applying $\ln$ gives

$$
\ln(1) = 0
$$

**Logarithm of a product.** For $x, y > 0$:

$$
\ln(xy) = \ln(x) + \ln(y)
$$

:::proof
$$
e^{\ln(x) + \ln(y)} = e^{\ln(x)} e^{\ln(y)} = xy
$$

Applying $\ln$ to both ends gives $\ln(x) + \ln(y) = \ln(xy)$.
:::

**Logarithm of a quotient.** For $x, y > 0$:

$$
\ln\left(\frac{x}{y}\right) = \ln(x) - \ln(y)
$$

:::proof
$$
e^{\ln(x) - \ln(y)} = e^{\ln(x)} e^{-\ln(y)} = \frac{x}{y}
$$

and applying $\ln$ gives the claim.
:::

**General powers.** For $x > 0$ and $a \in \mathbb{R}$, the definition of a real power is

$$
x^a := e^{a\ln(x)}
$$

This is not a restatement of a known rule but the definition itself. An expression like $2^{\sqrt 2}$ has no meaning as repeated multiplication, and this is what gives it one.

**Logarithm of a power.** For $x > 0$ and $a \in \mathbb{R}$:

$$
\ln(x^a) = a\ln(x)
$$

:::proof
Apply $\ln$ to the definition $x^a = e^{a\ln(x)}$, and the two operations cancel:

$$
\ln(x^a) = \ln\left(e^{a\ln(x)}\right) = a\ln(x)
$$
:::

**Exponent laws.** For $x > 0$ and $a, b \in \mathbb{R}$, both drop out of the definition:

$$
x^a x^b = e^{a\ln(x)} e^{b\ln(x)} = e^{(a+b)\ln(x)} = x^{a+b}
$$

$$
(x^a)^b = e^{b\ln(x^a)} = e^{ab\ln(x)} = x^{ab}
$$

The second uses the power law for the logarithm in its middle step. The familiar rules for integer exponents therefore survive to real ones, and they do so because the exponential and the logarithm are inverse to each other.
