---
title: Analysis of Algorithms
type: concept
created: 2026-09-10
updated: 2026-09-10
tags: [theory, math]
status: draft
sources: ["src:f1309d818c"]
---

# Analysis of Algorithms

Comparing two algorithms, or finding the part of one worth improving, needs a way to say how much work each does. The obvious way is to run them: feed both a range of input sizes and time the result.

That measurement answers a different question than the one being asked. A benchmark reports how this implementation performed on this machine, with this compiler, this cache, this operating system deciding when to interrupt it. Move any of those and the ranking can flip. What a benchmark cannot tell you is how the algorithm behaves at a size you have not run yet, which is exactly what you need to know before committing to it.

So the analysis is done abstractly instead, in terms of two resources:

- **time complexity**, the number of basic operations performed as a function of the input size,
- **space complexity**, the amount of memory used as a function of the input size.

Space is the easier of the two to state. An algorithm might work in place, using a fixed number of extra variables no matter how large the input is, or it might need a full copy of the input, or something in between. Time needs a decision about what counts as one operation.

## Which operations get counted

Not every machine instruction costs the same, so counting all of them equally would be as arbitrary as counting none. The convention is to count the **expensive** operations, which for most algorithms means multiplications, comparisons, and data movements such as swaps, and to ignore the cheap ones such as additions and index arithmetic.

The words cheap and expensive are relative to real hardware, and the gap is smaller than the convention suggests. On Intel's Sandy Bridge, an integer addition takes about 3 cycles and a multiplication about 5. That is not a large ratio, and it moves with every processor generation. SIMD instructions complicate it further by performing several operations at once, so the cost of a single multiplication depends on whether it travels with seven others.

The convention survives this because the choice of what to count only ever changes the answer by a constant factor, and constant factors are what the analysis is built to discard. Counting comparisons rather than all operations might undercount by a factor of five, and a factor of five never turns quadratic growth into linear growth. What the choice does affect is honesty about *which* input the count refers to: analysis is usually done on the **worst case**, the input of a given size that costs the most, because a guarantee that holds for every input is worth more than an average over a distribution of inputs that nobody can justify.

:::warning Counting operations assumes each one is cheap in the input
Charging one unit per multiplication is only reasonable while the numbers being multiplied fit in a machine word. Once values grow with the input, as they do when multiplying thousand-digit integers, a multiplication is itself an algorithm with its own cost, and the count has to descend a level. That is exactly the situation on [[karatsuba-multiplication]], where the operation being counted is the multiplication of two single digits. [[computational-complexity]] calls the two conventions uniform cost and logarithmic cost.
:::

## The standard growth functions

Asymptotic analysis expresses the work as a function of the input size $n$ and then compares that function against a small set of benchmarks. In increasing order of growth:

| Name | Function |
| --- | --- |
| Constant | $O(1)$ |
| Logarithmic | $O(\log n)$ |
| Linear | $O(n)$ |
| Log-linear | $O(n \log n)$ |
| Quadratic | $O(n^2)$ |
| Cubic | $O(n^3)$ |
| Polynomial | $O(n^k)$ |
| Exponential | $O(2^n)$ |
| Factorial | $O(n!)$ |

To place an algorithm, find the smallest benchmark $g(n)$ that its work function $f(n)$ never outgrows by more than a constant factor, and write $f(n) \in O(g(n))$, said "$f$ is big O of $g$". [[computational-complexity]] gives the formal definitions of $O$, $\Omega$ and $\Theta$, why constant factors provably cannot matter, and where the practical line between polynomial and exponential is drawn.

The working rule most people carry away is shorter:

> Suppress the constants and the lower-order terms.

That rule is a consequence of the definition rather than a separate convention. The definition asks only that *some* constant $c$ and *some* threshold $n_0$ exist. Multiplying $f$ by a constant, or adding a term that grows more slowly, can always be absorbed by choosing a larger $c$ or a later $n_0$, so neither can change which set $f$ belongs to.

:::warning The threshold is rarely 1
The two halves of the definition are easy to state and easy to get wrong together. Showing $f(n) = 5n^2 + 3n + 7$ is in $O(n^2)$ means producing a $c$ and an $n_0$ that actually work, and the natural-looking pair $c = 6$, $n_0 = 1$ does not: the claim $5n^2 + 3n + 7 \leq 6n^2$ reduces to $3n + 7 \leq n^2$, which is false at $n = 1$, at $n = 2$, and still false at $n = 4$. It first holds at $n = 5$.

$$
5n^2 + 3n + 7 \leq 6n^2 \qquad \text{for all } n \geq 5
$$

Taking a larger constant buys a smaller threshold. With $c = 7$ the requirement becomes $3n + 7 \leq 2n^2$, true from $n = 3$:

$$
5n^2 + 3n + 7 \leq 7n^2 \qquad \text{for all } n \geq 3
$$

Either pair proves the membership, which is the point: the constant and the threshold trade against each other, and neither is unique. What is not free is skipping the check. A pair has to be exhibited, and $n_0 = 1$ usually is not one.

Some cases genuinely do hold from the start. For $f(n) = n^3 - n$ the lower-order term is subtracted rather than added, so $n^3 - n \leq n^3$ holds for every $n \geq 1$, and $c = 1$, $n_0 = 1$ suffices.
:::

## Why exponential means base two

The table names one exponential, $2^n$, and one polynomial, $n^k$, and treats the polynomial's exponent as significant while ignoring the exponential's base. That asymmetry is not an oversight.

Changing the base of an exponential rescales the exponent, and a rescaled exponent is a constant factor in disguise:

$$
3^n = \left(2^{\log_2 3}\right)^n = 2^{n \log_2 3}
$$

Since $\log_2 3 \approx 1.585$ is a constant, $3^n$ and $2^n$ differ by a constant in the exponent, and every exponential is $O(2^{cn})$ for some $c$. The whole family shares one growth class, so naming the base adds nothing.

Changing the exponent of a polynomial is a different operation. There is no constant $c$ with $n^3 \leq c \cdot n^2$ for all large $n$, because

$$
\frac{n^3}{n^2} = n
$$

and $n$ grows without bound. The gap between $n^2$ and $n^3$ is a factor of $n$, not a factor of anything fixed, so $n^3 \notin O(n^2)$ and the exponent has to be named.

## Getting to a growth function

The analysis above assumes the work function $f(n)$ is already in hand. For a loop-based algorithm it usually is, by counting iterations. For a recursive one it is not: what falls out naturally is a **recurrence**, an equation expressing the work on an input of size $n$ in terms of the work on smaller inputs, such as $T(n) = T(n-1) + 2n$ or $T(n) = 3T(n/2)$.

A recurrence determines every value but hides the growth rate, so it has to be turned into a closed form first. [[solving-recurrences]] covers the two standard ways of doing that, telescoping and the master theorem, and [[karatsuba-multiplication]] applies both to a case where the answer overturned a long-standing assumption about how fast multiplication can be.
