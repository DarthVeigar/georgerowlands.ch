---
title: Double Series
type: concept
created: 2026-08-28
updated: 2026-08-28
tags: [math, theory]
status: draft
sources: ["src:4d2a408523"]
---

# Double Series

A **double series** sums a doubly indexed sequence $c_{ij}$, which is naturally pictured as an infinite matrix:

$$
\sum_{i=0}^{\infty} \sum_{j=0}^{\infty} c_{ij}
$$

Its partial sums are the totals over finite rectangles:

$$
S_{m,n} = \sum_{i=0}^{m} \sum_{j=0}^{n} c_{ij}
$$

For a finite matrix the order of summation is free, and [[summation#properties|swapping two finite sums]] costs nothing. Infinitely many terms remove that freedom: **the value of a double series can depend on the order of summation unless it converges absolutely**, for the same reason a [[absolute-convergence#the-riemann-rearrangement-theorem|rearrangement can change the value]] of a single conditionally convergent series.

There are three natural orders.

**Row-wise.** Sum along each row first, then add the row totals:

$$
U_i = \sum_{j=0}^{\infty} c_{ij}
\qquad\Longrightarrow\qquad
\sum_{i=0}^{\infty} U_i = \sum_{i=0}^{\infty} \sum_{j=0}^{\infty} c_{ij}
$$

**Column-wise.** Sum down each column first, then add the column totals:

$$
V_j = \sum_{i=0}^{\infty} c_{ij}
\qquad\Longrightarrow\qquad
\sum_{j=0}^{\infty} V_j = \sum_{j=0}^{\infty} \sum_{i=0}^{\infty} c_{ij}
$$

**By linear ordering.** Enumerate the entries in any single sequence, using a bijection $\sigma: \mathbb{N} \to \mathbb{N}^2$, $k \mapsto (i,j)$, and sum the resulting ordinary series:

$$
\sum_{k=0}^{\infty} b_k = \sum_{k=0}^{\infty} c_{\sigma(k)}
$$

:::example Rows and columns disagreeing
Take

$$
c_{ij} = \begin{cases}
1 & \text{if } i = j \\
-1 & \text{if } j = i+1 \\
0 & \text{otherwise}
\end{cases}
$$

so the matrix has $1$ on the diagonal and $-1$ just to the right of it:

$$
\begin{bmatrix}
1 & -1 & 0 & 0 & 0 & \dots \\
0 & 1 & -1 & 0 & 0 & \dots \\
0 & 0 & 1 & -1 & 0 & \dots \\
0 & 0 & 0 & 1 & -1 & \dots \\
\vdots & \vdots & \vdots & \vdots & \vdots & \ddots
\end{bmatrix}
$$

**By rows:** every row contains one $1$ and one $-1$, so each row totals $0$, and the sum is $0$.

**By columns:** the first column contains only the leading $1$, so it totals $1$. Every later column contains a $-1$ from the row above and a $1$ on the diagonal, so it totals $0$. The sum is $1$.

The same entries give $0$ or $1$ depending only on the order they are gathered in. The series is not absolutely convergent, since each row contributes $2$ to the absolute total:

$$
\sum_{i,j} |c_{ij}| = \sum_{i=0}^{\infty} \big(|1| + |-1|\big) = \infty
$$

which is precisely the hypothesis that the next theorem requires.
:::

## Fubini's theorem

A double series **converges absolutely** when the absolute values have a finite total, so there is an $M \in \mathbb{R}$ with

$$
\sum_{i=0}^{\infty} \sum_{j=0}^{\infty} |c_{ij}| \leq M < \infty
$$

Fubini's theorem for series says that this is enough to make the order irrelevant. The row-wise and column-wise sums both converge absolutely, and every linear ordering converges, all to the same value:

$$
\sum_{k=0}^{\infty} c_{\sigma(k)} = \sum_{i=0}^{\infty} \sum_{j=0}^{\infty} c_{ij} = \sum_{j=0}^{\infty} \sum_{i=0}^{\infty} c_{ij}
$$

Absolute convergence is what makes a double sum behave like a finite one.

## Cauchy product

Multiplying two series is a double series in disguise, and the natural way to organise it comes from polynomials.

Multiplying two polynomials collects, for each power of $x$, every pair of coefficients whose indices add to that power:

$$
P(x) = a_0 + a_1x + \dots + a_nx^n
\qquad
Q(x) = b_0 + b_1x + \dots + b_nx^n
$$

$$
P(x)Q(x) = a_0b_0 + (a_0b_1 + a_1b_0)x + (a_0b_2 + a_1b_1 + a_2b_0)x^2 + \dots = \sum_{k=0}^{2n} c_k x^k
$$

with

$$
c_k = \sum_{j=0}^{k} a_j b_{k-j}
$$

The **Cauchy product** of two series takes the same rule as its definition. For $\sum_{n=0}^{\infty} a_n$ and $\sum_{n=0}^{\infty} b_n$, it is the series with terms

$$
c_n = \sum_{k=0}^{n} a_k b_{n-k}
$$

so that

$$
\sum_{n=0}^{\infty} c_n = \sum_{n=0}^{\infty} \left(\sum_{k=0}^{n} a_k b_{n-k}\right)
$$

Each $c_n$ gathers the products whose indices add to $n$, which sweeps the infinite matrix of all products $a_k b_l$ along its anti-diagonals.

The product of two convergent series need not converge, and two divergent series can have a convergent Cauchy product. Absolute convergence again fixes everything:

**If $\sum a_n$ and $\sum b_n$ both converge absolutely, then $\sum c_n$ converges absolutely and its sum is the product of the sums:**

$$
\sum_{n=0}^{\infty} c_n = \left(\sum_{n=0}^{\infty} a_n\right)\left(\sum_{n=0}^{\infty} b_n\right)
$$

:::proof
Write $A = \sum_{n=0}^{\infty} |a_n|$ and $B = \sum_{n=0}^{\infty} |b_n|$, both finite by hypothesis.

The triangle inequality bounds each term of the product:

$$
|c_n| = \left|\sum_{k=0}^{n} a_k b_{n-k}\right| \leq \sum_{k=0}^{n} |a_k||b_{n-k}|
$$

Summing over $n$ sweeps every anti-diagonal, and the anti-diagonals partition $\mathbb{N}^2$, so each pair $(k,l)$ is counted exactly once:

$$
\sum_{n=0}^{\infty} |c_n| \leq \sum_{n=0}^{\infty} \sum_{k=0}^{n} |a_k||b_{n-k}| = \sum_{k=0}^{\infty} |a_k| \sum_{l=0}^{\infty} |b_l| = AB < \infty
$$

so the Cauchy product converges absolutely, and by Fubini the anti-diagonal ordering may be used.

For the value, take partial sums $S_N = \sum_{n=0}^{N} a_n$ and $T_N = \sum_{n=0}^{N} b_n$. Their product is a sum over a square:

$$
S_N T_N = \sum_{n=0}^{N}\sum_{m=0}^{N} a_n b_m
$$

Regrouping that square by anti-diagonals $k = n+m$ gives

$$
S_N T_N = \sum_{k=0}^{2N} \left(\sum_{j=\max(0,\,k-N)}^{\min(k,\,N)} a_j b_{k-j}\right)
$$

For $k \leq N$ the inner sum is already the full $c_k$, and the clipped upper diagonals are what absolute convergence controls as $N$ grows. Letting $N \to \infty$, the left side tends to $ST$ and the right to $\sum_k c_k$.
:::

:::example Two convergent series whose product diverges
$$
a_n = b_n = (-1)^n \frac{1}{\sqrt{n+1}}
$$

Both converge by the [[absolute-convergence#alternating-series-test|alternating series test]], since $\frac{1}{\sqrt{n+1}}$ decreases to $0$. Neither converges absolutely, since $\sum \frac{1}{\sqrt{n+1}}$ is a $p$-series with $p = \frac12 \leq 1$.

The Cauchy product terms are

$$
c_n = \sum_{k=0}^{n} (-1)^k \frac{1}{\sqrt{k+1}} \cdot (-1)^{n-k} \frac{1}{\sqrt{n-k+1}}
$$

and the signs collapse, since $(-1)^k(-1)^{n-k} = (-1)^n$ regardless of $k$:

$$
c_n = (-1)^n \sum_{k=0}^{n} \frac{1}{\sqrt{(k+1)(n-k+1)}}
$$

Each factor in the product under the root is at most $n+1$, so the product is at most $(n+1)^2$ and each summand is therefore at least $\frac{1}{n+1}$:

$$
(k+1)(n-k+1) \leq (n+1)^2
\qquad\Longrightarrow\qquad
\frac{1}{\sqrt{(k+1)(n-k+1)}} \geq \frac{1}{n+1}
$$

There are $n+1$ summands, so

$$
|c_n| \geq (n+1) \cdot \frac{1}{n+1} = 1
$$

The terms never shrink below $1$ in magnitude, so they fail the necessary condition and the Cauchy product diverges. Two convergent series can therefore have a divergent product, and absolute convergence is not a convenience in the theorem above but a requirement.
:::

:::example The exponential functional equation
The [[convergence-tests#exponential-series|exponential series]] converges absolutely for every argument, so the theorem applies to it:

$$
\exp(x) = \sum_{n=0}^{\infty} \frac{x^n}{n!}
\qquad\qquad
\exp(y) = \sum_{n=0}^{\infty} \frac{y^n}{n!}
$$

Its Cauchy product has terms

$$
c_n = \sum_{k=0}^{n} \frac{x^k}{k!} \cdot \frac{y^{n-k}}{(n-k)!}
$$

Multiplying and dividing by $n!$ turns the two factorials into a binomial coefficient, and the binomial theorem collapses the sum:

$$
c_n = \frac{1}{n!}\sum_{k=0}^{n} \binom{n}{k} x^k y^{n-k} = \frac{(x+y)^n}{n!}
$$

So the product of the two series is the exponential series again, at the summed argument:

$$
\exp(x)\exp(y) = \sum_{n=0}^{\infty} \frac{(x+y)^n}{n!} = \exp(x+y)
$$

The exponential turns addition into multiplication, and the [[binomial-coefficient|binomial coefficients]] hidden in the anti-diagonals are the reason.
:::
