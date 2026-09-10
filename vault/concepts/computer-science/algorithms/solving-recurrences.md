---
title: Solving Recurrences
type: concept
created: 2026-09-10
updated: 2026-09-10
tags: [theory, math]
status: draft
sources: ["src:f1309d818c"]
---

# Solving Recurrences

A recursive algorithm does not hand you its running time directly. What it hands you is a [[recurrence-relations|recurrence]]: an equation giving the work on an input of size $n$ in terms of the work on smaller inputs, plus whatever the current call does itself. An algorithm that reduces the problem by one and then scans the input costs

$$
T(n) = T(n-1) + 2n \qquad T(0) = 0
$$

This determines every value, and it hides the growth rate completely. Whether $T$ is linear or quadratic is not visible in the equation, so it has to be converted into a **closed form**, a formula for $T(n)$ in terms of $n$ alone, before [[analysis-of-algorithms|asymptotic analysis]] can classify it.

Recurrences of this shape are sums in disguise. The one above accumulates $2n$, then $2(n-1)$, then $2(n-2)$, and so on down to the base case, so it is the sum of the first $n$ even numbers with an extra step. Two methods turn such a recurrence into a closed form: telescoping, which works generally but by hand, and the master theorem, which is instant but only for one specific shape.

## Telescoping

Telescoping expands the recurrence into itself a few times, until the pattern of what accumulates becomes visible, and then closes it by working out how many expansions reach the base case.

The bookkeeping is easier if each expansion is numbered. Writing $k$ for the number of times the recurrence has been substituted into itself, and tracking the term that is about to be expanded next:

$$
\begin{align*}
k=1 \quad T(n) &= \textcolor{red}{T(n-1)} + 2n \\
k=2 \quad T(n) &= \textcolor{red}{T(n-2) + 2(n-1)} + 2n \\
&= \textcolor{green}{T(n-2)} + 2(2n) - 2 \\
k=3 \quad T(n) &= \textcolor{green}{T(n-3) + 2(n-2)} + 2(2n) - 2 \\
&= \textcolor{orange}{T(n-3)} + 3(2n) - 4 - 2 \\
k=4 \quad T(n) &= \textcolor{orange}{T(n-4) + 2(n-3)} + 3(2n) - 4 - 2 \\
&= T(n-4) + 4(2n) - 6 - 4 - 2
\end{align*}
$$

Two of the three parts are now clear. The recursive term has dropped to $T(n-k)$, and the $2n$ term has been collected $k$ times. The subtractions are the fiddly part: at $k=2$ they are $-2(1)$, at $k=3$ they are $-2(2+1)$, and at $k=4$ they are $-2(3+2+1)$, so at step $k$ they total $-2\sum_{i=1}^{k-1} i$. That gives the general expansion:

$$
T(n) = T(n-k) + k(2n) - 2 \sum_{i=1}^{k-1} i
$$

The $k$ has to go, since a closed form may only mention $n$. It goes by asking when the recursion stops. The base case is at $T(0)$, reached when $n - k = 0$, so $k = n$. Substituting that, and using $T(0) = 0$:

$$
\begin{align*}
T(n) &= T(0) + n(2n) - 2 \sum_{i=1}^{n-1} i \\
&= 2n^2 - 2\left(\frac{n(n-1)}{2}\right) \\
&= 2n^2 - n^2 + n \\
&= n^2 + n
\end{align*}
$$

Expanding a few terms and reading off a pattern is a guess, however well motivated, so the result is a conjecture until it is checked. [[mathematical-induction|Induction]] is what checks it.

:::proof The closed form is correct
Claim: $T(n) = n^2 + n$ solves $T(n) = T(n-1) + 2n$ with $T(0) = 0$.

1. **Base case.** $T(0) = 0^2 + 0 = 0$, which matches the given initial condition.
2. **Inductive hypothesis.** Assume $T(k) = k^2 + k$ for some $k \geq 0$.
3. **Inductive step.** Apply the recurrence at $k+1$ and substitute the hypothesis:

$$
T(k+1) = T(k) + 2(k+1) = k^2 + k + 2k + 2 = k^2 + 3k + 2 = (k+1)^2 + (k+1)
$$

which is the claim at $k+1$. By induction it holds for all $n \geq 0$.
:::

With the closed form verified, suppressing the lower-order term gives the growth rate: this algorithm is $O(n^2)$.

:::info Sums worth memorizing
Telescoping keeps producing the same handful of sums, and recognizing them is most of the work. The one that appears above is the sum of the first $n$ natural numbers:

$$
\sum_{i=1}^{n} i = \frac{n(n+1)}{2}
$$

The expansion needed the sum up to $n-1$ rather than $n$, which is the same sum with its last term removed:

$$
\sum_{i=1}^{n-1} i = \frac{n(n+1)}{2} - n = \frac{n(n+1) - 2n}{2} = \frac{n(n-1)}{2}
$$

Shifting the upper limit by one is worth doing this explicitly rather than by eye, since an off-by-one here changes the constant on the leading term. [[summation]] collects the other standard closed forms and the rules for splitting and shifting an index.
:::

## The master theorem

Telescoping always works and always costs effort. For **divide-and-conquer** algorithms, which split the input into equal parts, recurse on each, and combine the results, the effort is unnecessary: the answer depends on so few features of the recurrence that it can be tabulated.

The master theorem applies to recurrences of exactly this form:

$$
T(n) = a\,T\!\left(\frac{n}{b}\right) + f(n)
$$

where $a \geq 1$ is the number of subproblems, $b > 1$ is the factor by which each subproblem shrinks, and $f(n)$ is the cost of splitting the input and combining the results, everything the call does apart from recursing.

Everything turns on one number, comparing how fast the subproblems multiply against how fast they shrink:

$$
c_{\text{crit}} = \log_b a = \frac{\log_2 a}{\log_2 b} = \frac{\text{log of the number of subproblems}}{\text{log of the relative size of the subproblems}}
$$

The reason a single number decides it is visible in the recursion tree. Level $i$ holds $a^i$ subproblems of size $n/b^i$, so the work at the bottom level grows like $n^{c_{\text{crit}}}$, while the work at the top level is $f(n)$. Whichever dominates determines the total, and the three cases are the three ways that comparison can come out.

![A recursion tree with the root cost f of n, a subproblems of size n over b at the next level, and a to the i subproblems at level i, beside three bar charts showing work per level: growing towards the leaves, flat across levels, and concentrated at the root.|700](../../../assets/solving-recurrences/master-theorem-cases.svg)

**Case 1, the leaves dominate.** If $f(n) = O(n^c)$ for some $c < c_{\text{crit}}$, the combining work is outgrown by the branching, and the bottom level carries the total:

$$
T(n) = \Theta\!\left(n^{c_{\text{crit}}}\right)
$$

**Case 2, the levels balance.** If $f(n) = \Theta\!\left(n^{c_{\text{crit}}} \log^k n\right)$ for some $k \geq 0$, every level costs about the same, and the total is one level's cost times the number of levels:

$$
T(n) = \Theta\!\left(n^{c_{\text{crit}}} \log^{k+1} n\right)
$$

**Case 3, the root dominates.** If $f(n) = \Omega(n^c)$ for some $c > c_{\text{crit}}$, and $f$ additionally satisfies the regularity condition $a\,f(n/b) \leq \kappa f(n)$ for some $\kappa < 1$ and all large $n$, then the top level carries the total:

$$
T(n) = \Theta(f(n))
$$

The regularity condition rules out functions that grow fast but erratically. It holds automatically for the polynomials and polynomial-times-log functions that appear in practice, which is why it is easy to forget it is there.

:::example Reading three familiar algorithms off the theorem
**Binary search** halves the input and does constant work per call, $T(n) = T(n/2) + \Theta(1)$. So $a = 1$, $b = 2$, and $c_{\text{crit}} = \log_2 1 = 0$. Since $f(n) = \Theta(1) = \Theta(n^0)$, this is case 2 with $k = 0$, giving $T(n) = \Theta(\log n)$.

**Merge sort** splits into two halves and merges in linear time, $T(n) = 2T(n/2) + \Theta(n)$. So $a = 2$, $b = 2$, and $c_{\text{crit}} = \log_2 2 = 1$. Since $f(n) = \Theta(n^1)$, this is again case 2 with $k = 0$, giving $T(n) = \Theta(n \log n)$.

**Karatsuba** makes three half-size multiplications and spends linear time on the additions and shifts, $T(n) = 3T(n/2) + \Theta(n)$. So $a = 3$, $b = 2$, and $c_{\text{crit}} = \log_2 3 \approx 1.585$. Since $f(n) = O(n^1)$ with $1 < 1.585$, this is case 1, giving $T(n) = \Theta(n^{\log_2 3})$. [[karatsuba-multiplication]] derives the same answer by telescoping.
:::

## When the master theorem does not apply

The theorem buys its speed by assuming a lot, and a recurrence that misses any of the assumptions falls outside it. The subproblems have to be equal in size, there have to be $a$ of them at every level, and the shrinking has to be by **division**. Three common shapes fail:

- **Subtract and conquer.** $T(n) = T(n-1) + f(n)$ reduces the size by a constant rather than dividing it, so no $b > 1$ exists. Telescoping handles this shape directly, as in the worked example above.
- **Unequal subproblems.** The Fibonacci recurrence $T(n) = T(n-1) + T(n-2) + \Theta(1)$ fails twice over, subtracting rather than dividing and recursing on two *different* sizes.
- **A varying number of subproblems**, where $a$ itself depends on $n$.

For the linear homogeneous cases such as Fibonacci, the method that does work is the **characteristic equation**, which turns the recurrence into a polynomial whose roots generate the closed form and lets the initial conditions fix the constants. [[recurrence-relations]] sets it out. Applied to Fibonacci it produces Binet's formula, whose dominant root is the golden ratio, so the naive recursive implementation costs $\Theta(\varphi^n)$ rather than anything the master theorem could have reported.
