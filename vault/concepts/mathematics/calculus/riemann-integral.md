---
title: Riemann Integral
type: concept
created: 2026-08-28
updated: 2026-08-28
tags: [math, theory]
status: draft
sources: ["src:1b58264144"]
---

# Riemann Integral

The [[differentiable-functions|derivative]] came from one question, what is the slope at a point. The integral comes from two.

The first is **area**: given $f$ and an interval $[a,b]$, what is the area between the graph and the $x$-axis? That question produces the Riemann integral, and this page.

The second is **inversion**: given $f'$, can the original $f$ be recovered? That produces the [[antiderivatives|antiderivative]], and the recovery is not unique, since $F(x) = x$, $x+3$ and $x-5$ all have derivative $1$. The [[antiderivatives#fundamental-theorem-of-calculus|fundamental theorem of calculus]] is the discovery that these two questions have the same answer.

## From rectangles to Riemann sums

Area is known for one function without any theory. A constant $f(x) = c$ on $[a,b]$ encloses a rectangle:

$$
A = c \cdot (b-a)
$$

At $c = 0$ the area is $0$, which is right for a segment lying on the axis. At $c < 0$ the area comes out negative, since $b - a > 0$, and that sign is kept rather than corrected. The integral measures **signed** area, counting the region below the axis negatively.

A **step function**, constant on finitely many subintervals, is handled by adding rectangles:

$$
A = c_1(b_1 - a_1) + c_2(b_2 - a_2) + \dots + c_n(b_n - a_n)
$$

Writing $I_i = [a_i, b_i]$ and using the indicator function

$$
\chi_{I_i}(x) = \begin{cases} 1 & x \in I_i \\ 0 & \text{otherwise} \end{cases}
$$

the step function and its area become

$$
g(x) = \sum_{i=1}^{n} c_i \chi_{I_i}(x)
\qquad\qquad
A = \sum_{i=1}^{n} c_i (b_i - a_i)
$$

Everything else is an approximation of a general $f$ by step functions of this kind.

### Partitions

For $f: [a,b] \to \mathbb{R}$ with $I = [a,b]$, a **partition** $P$ of $I$ is a finite set of points including both endpoints:

$$
P = \{a = x_0 < x_1 < \dots < x_n = b\}
$$

and $\mathcal{P}(I)$ denotes the set of all of them. Finiteness is essential, since each point of $P$ marks the edge of a rectangle and there must be finitely many rectangles to add.

The $i$-th subinterval is $I_i = [x_{i-1}, x_i]$, its width is

$$
\Delta x_i = x_i - x_{i-1}
$$

and the **norm** of the partition is its widest subinterval:

$$
\lVert P \rVert = \max_{1 \leq i \leq n} \Delta x_i
$$

A **sample point** $\xi_i \in I_i$ is chosen in each subinterval, with $\xi = \{\xi_1, \dots, \xi_n\}$, and the **Riemann sum** uses the function's value there as the height of the $i$-th rectangle:

$$
S(f, P, \xi) = \sum_{i=1}^{n} f(\xi_i)\,\Delta x_i
$$

This is the area of a step function approximating $f$. Refining the partition should improve the approximation, and making that precise is the content of the definition below.

### The five rules

The value of a Riemann sum depends on where the sample points are taken. Five choices are standard.

The first three place the sample at a fixed position within each subinterval, so the rectangles touch the graph at the left edge, the right edge, or the middle:

$$
S_{\text{left}}(f,P) = \sum_{i=1}^{n} f(x_{i-1})\,\Delta x_i
$$

$$
S_{\text{right}}(f,P) = \sum_{i=1}^{n} f(x_i)\,\Delta x_i
$$

$$
S_{\text{mid}}(f,P) = \sum_{i=1}^{n} f(m_i)\,\Delta x_i, \qquad m_i = \frac{x_{i-1}+x_i}{2}
$$

The other two are the ones the definition is built on, because they bracket every possible choice. The **upper** and **lower** Riemann sums take the highest and lowest values the function reaches on each subinterval:

$$
S_{\text{upper}}(f,P) = \sum_{i=1}^{n} \left(\sup_{x \in I_i} f(x)\right)\Delta x_i
$$

$$
S_{\text{lower}}(f,P) = \sum_{i=1}^{n} \left(\inf_{x \in I_i} f(x)\right)\Delta x_i
$$

No sample point can do better or worse than these, so every Riemann sum is caught between them:

$$
S_{\text{lower}}(f,P) \leq S(f,P,\xi) \leq S_{\text{upper}}(f,P)
$$

**Boundedness of $f$ is required** for any of this to mean anything. An unbounded $f$ has an infinite supremum on some subinterval, and the upper sum is then infinite. With $|f(x)| \leq M$ throughout, each subinterval's extremes are trapped,

$$
-M \leq \inf_{x \in I_i} f(x) \leq \sup_{x \in I_i} f(x) \leq M
$$

and the whole chain is confined to a box of height $2M$:

$$
-M(b-a) \leq S_{\text{lower}}(f,P) \leq S(f,P,\xi) \leq S_{\text{upper}}(f,P) \leq M(b-a)
$$

### Refinement

A partition $Q$ **refines** $P$ when $P \subset Q$, so $Q$ has all of $P$'s points and more. Splitting a subinterval can only lower a supremum and raise an infimum on the pieces, so refining squeezes the two sums towards each other:

$$
S_{\text{lower}}(f,P) \leq S_{\text{lower}}(f,Q) \leq S(f,Q,\xi) \leq S_{\text{upper}}(f,Q) \leq S_{\text{upper}}(f,P)
$$

Lower sums only rise and upper sums only fall. Any two partitions also have a common refinement, their union, so any two can be compared through it.

The bracket therefore tightens monotonically as partitions refine, and taking the best of each side gives the **lower** and **upper Riemann integrals**:

$$
S_{\text{lower}}(f) = \sup_{P \in \mathcal{P}(I)} S_{\text{lower}}(f,P)
\qquad\qquad
S_{\text{upper}}(f) = \inf_{P \in \mathcal{P}(I)} S_{\text{upper}}(f,P)
$$

Since every lower sum is below every upper sum, the two never cross:

$$
S_{\text{lower}}(f) \leq S_{\text{upper}}(f)
$$

## The integral

$f$ is **Riemann integrable** on $[a,b]$ when the two agree:

$$
S_{\text{lower}}(f) = S_{\text{upper}}(f)
$$

and the shared value is the **Riemann integral**:

$$
\int_a^b f(x)\,dx = S_{\text{lower}}(f) = S_{\text{upper}}(f)
$$

The symbol $\int$ is a stylised long "S" for sum, and $dx$ marks the width of a subinterval shrinking to nothing, as $\Delta x_i$ does. The terminology: $f$ is the **integrand**, $[a,b]$ the **integration interval**, $a$ and $b$ the **lower** and **upper limits of integration**, and $x$ the **variable of integration**. Both limits being fixed makes this a **definite integral**.

:::example The constant function
For $f(x) = c$, every subinterval has the same supremum and infimum:

$$
\sup_{x \in I_i} f(x) = \inf_{x \in I_i} f(x) = c
$$

so both sums collapse to the same telescoping total, for **every** partition:

$$
S_{\text{upper}}(f,P) = \sum_{i=1}^{n} c\,\Delta x_i = c\sum_{i=1}^{n}\Delta x_i = c(b-a) = S_{\text{lower}}(f,P)
$$

Taking the infimum and supremum over partitions changes nothing, so

$$
\int_a^b c\,dx = c(b-a)
$$

recovering the rectangle the whole construction started from.
:::

:::example A function that is not integrable
The [[continuous-functions|Dirichlet function]] on $[0,1]$:

$$
g(x) = \begin{cases} 1 & x \in \mathbb{Q} \\ 0 & x \notin \mathbb{Q} \end{cases}
$$

is bounded, taking only the values $0$ and $1$, and continuous nowhere.

Every subinterval, however short, contains both rationals and irrationals, since both are dense. So on every $I_i$:

$$
\sup_{x \in I_i} g(x) = 1, \qquad \inf_{x \in I_i} g(x) = 0
$$

and the two sums are constant across all partitions:

$$
S_{\text{upper}}(g,P) = \sum_{i=1}^{n} 1 \cdot \Delta x_i = 1
\qquad\qquad
S_{\text{lower}}(g,P) = 0
$$

Refining never narrows the gap, so $S_{\text{upper}}(g) = 1 \neq 0 = S_{\text{lower}}(g)$ and $g$ is not Riemann integrable. Boundedness alone is not enough, and some regularity is needed.
:::

## Riemann's criterion

Checking the definition means computing two suprema over all partitions. Riemann's criterion replaces that with the existence of a single good partition, much as the [[cauchy-sequences|Cauchy criterion]] replaces a limit with a condition on the terms.

A bounded $f: [a,b] \to \mathbb{R}$ is Riemann integrable if and only if

$$
\forall \varepsilon > 0\ \exists P \in \mathcal{P}([a,b]): \quad S_{\text{upper}}(f,P) - S_{\text{lower}}(f,P) < \varepsilon
$$

The gap between the two sums can be made as small as desired by choosing the partition well. Only one partition per $\varepsilon$ is needed, which is what makes the criterion usable.

:::proof
**Integrable implies the criterion.** Suppose $S_{\text{lower}}(f) = S_{\text{upper}}(f) = A$ and let $\varepsilon > 0$. Since $A$ is the infimum of the upper sums, some $P_1$ has

$$
S_{\text{upper}}(f,P_1) < A + \tfrac{\varepsilon}{2}
$$

and since $A$ is the supremum of the lower sums, some $P_2$ has

$$
S_{\text{lower}}(f,P_2) > A - \tfrac{\varepsilon}{2}
$$

Take $P = P_1 \cup P_2$, the common refinement, which inherits both bounds because refining moves each sum in the helpful direction:

$$
S_{\text{lower}}(f,P) \geq S_{\text{lower}}(f,P_2) > A - \tfrac{\varepsilon}{2},
\qquad
S_{\text{upper}}(f,P) \leq S_{\text{upper}}(f,P_1) < A + \tfrac{\varepsilon}{2}
$$

so the gap is under $\varepsilon$. The common refinement is what lets two separately chosen partitions be used at once.

**The criterion implies integrable.** Write $L = S_{\text{lower}}(f)$ and $U = S_{\text{upper}}(f)$, with $L \leq U$ always. For any $\varepsilon > 0$ the criterion supplies a $P$ with

$$
U - L \leq S_{\text{upper}}(f,P) - S_{\text{lower}}(f,P) < \varepsilon
$$

the first inequality holding because $L$ is at least this partition's lower sum and $U$ at most its upper sum. A non-negative number below every $\varepsilon$ is zero, so $U = L$.
:::

The criterion also justifies the other common description of the integral, as a limit of Riemann sums along any sequence of partitions whose norms shrink to zero:

$$
\int_a^b f(x)\,dx = \lim_{n \to \infty} S(f, P_n, \xi^{(n)})
$$

for any choice of sample points, since the upper-lower gap vanishing forces all choices to agree.

:::example Integrating the identity from the definition
Take $f(x) = x$ on $[a,b]$ with the uniform partition of $n$ pieces, each of width $h = \frac{b-a}{n}$, so $x_i = a + ih$.

Since $f$ increases, the infimum on each subinterval is at its left endpoint and the supremum at its right, so the lower and upper sums are the left and right rules. The lower sum, using the [[summation#finding-closed-forms|closed form]] for $\sum(i-1)$:

$$
\begin{align*}
S_{\text{lower}}(f,P_n)
&= \sum_{i=1}^{n}\big(a + (i-1)h\big)h \\
&= h\left[na + h\,\frac{(n-1)n}{2}\right] \\
&= (b-a)a + \frac{(b-a)^2}{2}\left(\frac{n-1}{n}\right)
\end{align*}
$$

and the upper sum differs only in summing $i$ rather than $i-1$:

$$
\begin{align*}
S_{\text{upper}}(f,P_n)
&= \sum_{i=1}^{n}(a + ih)h \\
&= h\left[na + h\,\frac{n(n+1)}{2}\right] \\
&= (b-a)a + \frac{(b-a)^2}{2}\left(\frac{n+1}{n}\right)
\end{align*}
$$

The difference is where the criterion is checked, and everything except one term cancels:

$$
S_{\text{upper}}(f,P_n) - S_{\text{lower}}(f,P_n)
= \frac{(b-a)^2}{2}\cdot\frac{2}{n}
= \frac{(b-a)^2}{n}
$$

Given $\varepsilon > 0$, any $n > \frac{(b-a)^2}{\varepsilon}$ makes this smaller, so $f$ is integrable. The value is the common limit:

$$
\begin{align*}
\int_a^b x\,dx
&= \lim_{n \to \infty}\left[(b-a)a + \frac{(b-a)^2}{2}\cdot\frac{n-1}{n}\right] \\
&= (b-a)a + \frac{(b-a)^2}{2} \\
&= \frac{(b-a)(a+b)}{2} = \frac{b^2-a^2}{2}
\end{align*}
$$

which is the area of the trapezium under the line, as expected.
:::

## Monotonic functions are integrable

A monotonic bounded function on $[a,b]$ is Riemann integrable, with no continuity required. The result is close in spirit to [[monotone-convergence|monotone convergence]] for sequences: monotonicity plus boundedness again delivers existence.

:::proof
Take $f$ monotonically increasing. Then the infimum on each subinterval is at its left endpoint and the supremum at its right, so on a uniform partition of width $\frac{b-a}{n}$:

$$
\begin{align*}
S_{\text{upper}}(f,P_n) - S_{\text{lower}}(f,P_n)
&= \sum_{i=1}^{n}\big(f(x_i) - f(x_{i-1})\big)\frac{b-a}{n} \\
&= \frac{b-a}{n}\big(f(x_n) - f(x_0)\big) \\
&= \frac{b-a}{n}\big(f(b) - f(a)\big)
\end{align*}
$$

The sum telescopes: every interior value appears once positively and once negatively, leaving only the endpoints. So the total gap over the whole interval is the total rise of the function, spread over $n$ pieces, and choosing $n$ large makes it smaller than any $\varepsilon$.

Monotonicity is what makes the sum telescope, which is why the argument needs nothing else.
:::

## Properties

Let $\mathcal{R}(I)$ denote the bounded Riemann integrable functions on $I = [a,b]$.

### Linearity

For $f, g \in \mathcal{R}([a,b])$ and $\alpha, \beta \in \mathbb{R}$:

$$
\int_a^b \big(\alpha f(x) + \beta g(x)\big)\,dx = \alpha\int_a^b f(x)\,dx + \beta\int_a^b g(x)\,dx
$$

:::proof
Both halves are visible at the level of Riemann sums, before any limit. For a sum,

$$
S(f+g,P,\xi) = S(f,P,\xi) + S(g,P,\xi)
$$

and for a scalar,

$$
S(\alpha f,P,\xi) = \sum_i \alpha f(\xi_i)\Delta x_i = \alpha\,S(f,P,\xi)
$$

Both are the corresponding [[summation#properties|properties of finite sums]], and they survive the limit by the [[limit-laws|limit laws]].
:::

Linearity makes integration a linear map on the vector space of integrable functions:

$$
\mathcal{I}_{[a,b]}:\ f \longmapsto \int_a^b f(x)\,dx
$$

Products and quotients also stay integrable, with $fg \in \mathcal{R}([a,b])$, and $\frac{f}{g} \in \mathcal{R}([a,b])$ when $g$ does not vanish. Neither gives a formula for the resulting integral, unlike the linear case: $\int fg$ is not $\int f \int g$, and finding it needs [[integration-techniques|integration by parts]].

:::example Polynomials
A polynomial $p(x) = a_0 + a_1x + \dots + a_nx^n$ is a linear combination of powers, each continuous and therefore integrable, so linearity makes $p$ integrable on any $[a,b]$ with no separate argument.

A rational function $\frac{p(x)}{q(x)}$ with $q$ non-vanishing on $[a,b]$ is integrable too, by the quotient result. Evaluating it is another matter, and the method for it is [[integration-techniques#integration-using-partial-fractions|partial fractions]].
:::

### Additivity over subintervals

For $a < c < b$:

$$
\int_a^b f(x)\,dx = \int_a^c f(x)\,dx + \int_c^b f(x)\,dx
$$

The integral is a sum, and a sum splits. Formally, restricting to partitions that contain $c$ loses no generality, since adding $c$ to a partition is a refinement, and such a partition splits into partitions of the two halves.

:::example A piecewise function
$$
f(x) = \begin{cases} x & -1 \leq x \leq 2 \\ 2 & 2 < x \leq 3 \end{cases}
$$

Splitting at the join turns one awkward integral into two easy ones:

$$
\begin{align*}
\int_{-1}^{3} f(x)\,dx &= \int_{-1}^{2} x\,dx + \int_2^3 2\,dx \\
&= \left[\frac{x^2}{2}\right]_{-1}^{2} + 2(3-2) \\
&= \frac{3}{2} + 2 = \frac{7}{2}
\end{align*}
$$

Part of the first piece lies below the axis and contributes negatively, and the formula handles that without special treatment.
:::

### Degenerate intervals and orientation

A **degenerate interval**, $a = b$, gives zero:

$$
\int_a^a f(x)\,dx = 0
$$

since every partition has no width to work with.

Swapping the limits flips the sign:

$$
\int_a^b f(x)\,dx = -\int_b^a f(x)\,dx
$$

because reversing the order of the partition points negates every $\Delta x_i$. This is a convention, chosen so that additivity holds for any three points $a$, $b$, $c$ regardless of their order.

### Inequalities

**Monotonicity.** If $f(x) \leq g(x)$ throughout $[a,b]$, then

$$
\int_a^b f(x)\,dx \leq \int_a^b g(x)\,dx
$$

Every vertical slice of the $f$-area sits inside the corresponding slice of the $g$-area, and the inequality survives summation and the limit. Signs cause no trouble, since the comparison is between signed areas throughout.

**Absolute value.** A triangle inequality for integrals:

$$
\left|\int_a^b f(x)\,dx\right| \leq \int_a^b |f(x)|\,dx
$$

Cancellation between positive and negative parts can only shrink the left side, while the right side counts every contribution positively.

**Cauchy-Schwarz.** The integrable functions form a vector space, and on it

$$
\langle f, g \rangle = \int_a^b f(x)g(x)\,dx
$$

is an [[inner-product|inner product]], with induced norm

$$
\lVert f \rVert = \sqrt{\int_a^b f(x)^2\,dx}
$$

The Cauchy-Schwarz inequality $|\langle f,g\rangle| \leq \lVert f\rVert\,\lVert g\rVert$ then reads

$$
\left|\int_a^b f(x)g(x)\,dx\right| \leq \left(\int_a^b f(x)^2\,dx\right)^{1/2}\left(\int_a^b g(x)^2\,dx\right)^{1/2}
$$

the same inequality that bounds $|\mathbf{v}^\top\mathbf{w}|$ by $\lVert\mathbf{v}\rVert\lVert\mathbf{w}\rVert$ for vectors, with the sum over coordinates replaced by an integral over the interval.

## Mean value theorem for integrals

If $f$ is continuous on $[a,b]$, there is a $c \in [a,b]$ with

$$
\int_a^b f(x)\,dx = f(c)(b-a)
$$

The area under the curve equals that of a rectangle of width $b-a$ whose height is a value the function actually attains. The [[continuity-theorems#extreme-value-theorem|extreme value theorem]] bounds the average between the function's minimum and maximum, and the [[continuity-theorems#intermediate-value-theorem|intermediate value theorem]] then produces a point where it is attained.

Continuity is not optional, and both theorems used above need it.

:::example Where it fails without continuity
$$
f(x) = \begin{cases} 0 & 0 \leq x < \frac12 \\ 1 & \frac12 \leq x \leq 1 \end{cases}
$$

is integrable on $[0,1]$, with a single discontinuity:

$$
\int_0^1 f(x)\,dx = \int_0^{1/2} 0\,dx + \int_{1/2}^{1} 1\,dx = \frac{1}{2}
$$

The theorem would need a $c$ with $f(c) = \frac12$, and $f$ only ever takes the values $0$ and $1$. The average lies between them and is never attained, which is exactly the gap that continuity would close.
:::

The result generalises with a non-negative weight. If $f, g$ are continuous on $[a,b]$ with $g(x) \geq 0$, there is a $c \in [a,b]$ with

$$
\int_a^b f(x)g(x)\,dx = f(c)\int_a^b g(x)\,dx
$$

Taking $g \equiv 1$ recovers the previous statement. The sign condition on $g$ matters: a weight that changed sign could cancel contributions rather than average them.
