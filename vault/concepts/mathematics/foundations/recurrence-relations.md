---
title: Recurrence Relations
type: concept
created: 2026-08-10
updated: 2026-08-10
tags: [math, theory]
status: draft
sources: ["src:8affc41d3e"]
---

# Recurrence Relations

A **recurrence relation** defines a sequence by saying how each term is built from the ones before it, rather than by giving a formula for the term directly:

$$
a_n = f(n, a_{n-1}, a_{n-2}, \ldots, a_{n-k}) \quad \text{for } n \geq k
$$

Here $n$ is the index, $a_n$ is the $n$-th term, and $a_{n-1}, \ldots, a_{n-k}$ are the previous terms the rule is allowed to look at. How far back it reaches is the **order** of the recurrence.

A **first-order** recurrence looks only at the immediately preceding term:

$$
\begin{align*}
a_n = &f(n, a_{n-1}) \quad \text{for } n \geq 1 \\
&f: \mathbb{N} \times X \to X
\end{align*}
$$

where $X$ is the set the sequence takes values in. In general, an order-$k$ recurrence is a [[functions|function]] of the index and the last $k$ terms:

$$
\begin{align*}
a_n = &f(n, a_{n-1}, a_{n-2}, \ldots, a_{n-k}) \quad \text{for } n \geq k \\
&f: \mathbb{N} \times X^k \to X
\end{align*}
$$

:::warning
A recurrence alone does not determine a sequence. It says how to continue, not where to start, so an order-$k$ recurrence needs $k$ **initial conditions**, the first $k$ terms given outright.

The count is the same one that governs base cases in [[mathematical-induction]], and for the same reason: the rule reaches back $k$ places, so the bottom $k$ places have to already exist for it to have anything to stand on.
:::

:::example
The Fibonacci sequence is the standard second-order recurrence, with two initial conditions as the order demands:

$$
\begin{align*}
a_0 &= 0 \\
a_1 &= 1 \\
a_n &= a_{n-1} + a_{n-2}
\end{align*}
$$

Recurrences are naturally drawn as a call tree, showing which earlier terms each computation needs.

![A recursion tree for f of 6, branching into f of 5 and f of 4, each branching again down to the base cases f of 1 and f of 0. Subtrees such as f of 3 appear several times in different branches.|620](../../../assets/recurrence-relations/fibonacci-call-tree.png)

The definition translates directly into code:

```java
public int fib(int n) {
    if (n <= 1)
        return n;
    return fib(n - 1) + fib(n - 2);
}
```

which is correct and unusably slow, taking $O(2^n)$ time. The tree shows why: $f(3)$ appears in three separate places and is recomputed from scratch each time, and the duplication compounds at every level. Storing each result the first time it is computed collapses the tree to one node per index and brings the cost down to $O(n)$, which is the basic move of dynamic programming.

The factorial is a first-order recurrence, so one initial condition suffices:

$$
\begin{align*}
a_0 &= 1 \\
a_n &= n \cdot a_{n-1}
\end{align*}
$$

which is the familiar $0! = 1$ and $n! = n \cdot (n-1)!$ of [[factorial]].
:::

## Closed forms

The reason to care about a recurrence is usually that a **closed form** is wanted: a formula giving $a_n$ from $n$ alone, without computing everything before it. Finding one is a separate problem from stating the recurrence, and verifying one is a third.

Verification is the easy part, and it is exactly what induction is for. Given a candidate formula, check it against the initial conditions and then show that substituting it into the recurrence reproduces itself one step further on. The worked example on [[mathematical-induction]] does this for $a_n = 3a_{n-1} - 2a_{n-2}$ with $a_0 = 1$ and $a_1 = 2$, confirming the closed form $a_n = 2^n$.

Finding the closed form in the first place has a systematic method for the important special case of a **linear homogeneous recurrence with constant coefficients**,

$$
a_n = c_1 a_{n-1} + c_2 a_{n-2} + \cdots + c_k a_{n-k}
$$

where the terms appear only to the first power and the coefficients do not depend on $n$. Guessing $a_n = r^n$ and dividing through by $r^{n-k}$ turns the recurrence into a polynomial equation in $r$, the characteristic equation, whose roots supply the building blocks of the general solution. The initial conditions then fix the constants. For the example above the characteristic equation is $r^2 = 3r - 2$, with roots $r = 1$ and $r = 2$, so every solution has the form $\alpha \cdot 1^n + \beta \cdot 2^n$, and the two initial conditions pin down $\alpha = 0$ and $\beta = 1$.

Recurrences also appear where no closed form is being sought. The running time of a recursive algorithm satisfies a recurrence in the input size, and Pascal's rule

$$
\binom{n}{k} = \binom{n-1}{k-1} + \binom{n-1}{k}
$$

is a two-index recurrence whose closed form is the [[binomial-coefficient]] itself, derived combinatorially rather than by solving anything.
