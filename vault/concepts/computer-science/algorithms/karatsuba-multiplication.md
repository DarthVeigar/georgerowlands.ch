---
title: Karatsuba Multiplication
type: concept
created: 2026-09-10
updated: 2026-09-10
tags: [theory, math]
status: draft
sources: ["src:f1309d818c"]
---

# Karatsuba Multiplication

Multiplying two numbers is the standard first exercise in [[analysis-of-algorithms|algorithm analysis]], because everyone already knows an algorithm for it and nobody has ever asked what it costs. It also happens to be a case where the obvious method is not the best one, which was not discovered until 1960.

Throughout, the operation being counted is the multiplication of two **single digits**. Counting whole-number multiplications would be circular here, since a whole-number multiplication is the thing being analysed.

## The method everyone learns

The schoolbook method multiplies each digit of the first number by each digit of the second, shifting each row of partial products left according to the position of the digit that produced it, then adds the rows.

Two details make the analysis cleaner without changing anything. Numbers of different lengths are padded with leading zeros so both have $n$ digits, which costs nothing. Signs are handled separately: multiply the magnitudes, then attach a minus sign if exactly one input was negative.

![Long multiplication of 123 by 456, shown both as the schoolbook column layout and as a three by three grid of digit products, with the bottom-right two by two block marked as the smaller sub-problem and the remaining leading row and column marked as the extra products.|720](../../../assets/karatsuba-multiplication/long-multiplication.svg)

Counting only the digit multiplications gives an immediate pattern:

$$
\begin{align*}
T(1) &= 1 \\
T(2) &= 4 \\
T(3) &= 9 \\
T(4) &= 16 \\
T(n) &= n^2
\end{align*}
$$

The grid makes the reason plain: every digit of one number meets every digit of the other exactly once, so there are $n \times n$ products.

The same answer arrives as a [[solving-recurrences|recurrence]], which is worth doing because the recursive view is what Karatsuba later attacks. Multiplying two $n$-digit numbers contains the problem of multiplying their last $n-1$ digits. In $123 \cdot 456$, the sub-problem $23 \cdot 56$ accounts for $T(2)$ of the products. What remains is the work involving the two leading digits: the leading digit of the second number against the trailing $n-1$ digits of the first, which is $n-1$ products, and the leading digit of the first number against all $n$ digits of the second, which is $n$ more. So

$$
T(n) = T(n-1) + 2n - 1 \qquad T(1) = 1
$$

and telescoping this recurrence returns the closed form $T(n) = n^2$. Either way, standard multiplication is $O(n^2)$, witnessed by $c = 1$ and $n_0 = 1$ in $T(n) \leq c \cdot n^2$.

## Karatsuba's algorithm

In 1960 Andrey Kolmogorov ran a seminar at Moscow State University where he conjectured that $n^2$ was the best any multiplication algorithm could do. Anatoly Karatsuba, then a student, refuted the conjecture within about a week. The method was published in 1962.

The insight is that multiplications are expensive and additions are cheap, so trading several additions for one multiplication is a good deal, and the trade compounds when applied recursively.

Split each $n$-digit number in half, taking $n$ to be a power of two so the halves are exact:

$$
x = 10^{n/2}a + b, \qquad y = 10^{n/2}c + d
$$

where $a$ and $c$ are the leading halves and $b$ and $d$ are the trailing halves. Expanding the product gives three coefficients:

$$
x \cdot y = 10^{n} \, ac + 10^{n/2}(ad + bc) + bd
$$

Computed directly this needs four half-size multiplications: $ac$, $ad$, $bc$, $bd$. Working $62 \cdot 37$ by hand shows them directly, one per row of the schoolbook layout, which is where the naming of $a$, $b$, $c$ and $d$ comes from:

![The product 62 times 37 worked out by hand, with the digits labelled a and b above 62 and c and d above 37, and each of the four partial-product rows annotated with the pair of digits that produced it: b times d, a times d, b times c, and a times c.|420](../../../assets/karatsuba-multiplication/four-digit-products.png)

But the middle coefficient does not have to be computed as two separate products, because

$$
ad + bc = ac + bd + (a-b)(d-c)
$$

which is checked by expanding the right side: $(a-b)(d-c) = ad - ac - bd + bc$, and adding $ac + bd$ cancels both, leaving $ad + bc$. Since $ac$ and $bd$ are needed anyway, the middle coefficient costs only the one extra product $(a-b)(d-c)$. Substituting:

$$
(10^{n/2}a + b)(10^{n/2}c + d) = 10^{n}\,\textcolor{red}{ac} + 10^{n/2}\textcolor{red}{ac} + 10^{n/2}\textcolor{green}{bd} + \textcolor{green}{bd} + 10^{n/2}\textcolor{orange}{(a-b)(d-c)}
$$

so the whole product is assembled from three recursive multiplications and some shifts and additions:

- $\textcolor{red}{a \cdot c}$
- $\textcolor{green}{b \cdot d}$
- $\textcolor{orange}{(a - b) \cdot (d - c)}$

![One Karatsuba step: two numbers each split into a leading and a trailing half, feeding three recursive products a times c, b times d, and a minus b times d minus c, which recombine with shifts and additions into the full product.|720](../../../assets/karatsuba-multiplication/karatsuba-split.svg)

:::info Other groupings of the same trick
The identity above is not the only one that works. The most commonly printed version uses $(a+b)(c+d) - ac - bd = ad + bc$, which buys the middle coefficient with one extra product in exactly the same way. Any grouping that recovers $ad + bc$ from $ac$, $bd$ and one further product will do; which one is used is a matter of taste, and of whether the implementation prefers to risk negative intermediates or larger ones.
:::

## What it costs

Counting only multiplications, and writing $n = 2^k$, one step replaces a problem of size $2^k$ with three of size $2^{k-1}$:

$$
T(2^k) = \begin{cases}
1 & \text{if } k = 0 \\
3\,T(2^{k-1}) & \text{if } k > 0
\end{cases}
$$

A single-digit multiplication is one operation, and each halving triples the number of subproblems while halving their size. Telescoping this is straightforward, since nothing accumulates except the factor of three:

$$
\begin{align*}
l=1 \quad T(2^k) &= 3T(2^{k-1}) \\
l=2 \quad T(2^k) &= 3\left(3T(2^{k-2})\right) = 3^2T(2^{k-2}) \\
l=3 \quad T(2^k) &= 3^2\left(3T(2^{k-3})\right) = 3^3T(2^{k-3}) \\
l=4 \quad T(2^k) &= 3^3\left(3T(2^{k-4})\right) = 3^4T(2^{k-4})
\end{align*}
$$

After $l$ expansions the factor is $3^l$ and the argument is $2^{k-l}$, so the base case is reached at $l = k$:

$$
T(2^k) = 3^k\,T(2^0) = 3^k
$$

:::proof The closed form is correct
Claim: $T(2^k) = 3^k$ solves $T(2^k) = 3T(2^{k-1})$ with $T(1) = 1$.

1. **Base case.** $T(1) = T(2^0) = 1 = 3^0$.
2. **Inductive hypothesis.** Assume $T(2^k) = 3^k$ for some $k \geq 0$.
3. **Inductive step.** $T(2^{k+1}) = 3\,T(2^k) = 3 \cdot 3^k = 3^{k+1}$, which is the claim at $k+1$.

By [[mathematical-induction|induction]] it holds for all $k \geq 0$.
:::

The answer is still in terms of $k$, and the complexity has to be in terms of $n$. Since $n = 2^k$, taking $\log_2$ of both sides gives $k = \log_2 n$, and substituting turns the exponential in $k$ into a polynomial in $n$:

$$
T(n) = 3^{\log_2 n} = \left(2^{\log_2 3}\right)^{\log_2 n} = 2^{\log_2 3 \cdot \log_2 n} = n^{\log_2 3} \approx n^{1.58}
$$

The middle step rewrites the base $3$ as $2^{\log_2 3}$, using $a^{\log_a b} = b$, and the last step reads $2^{\log_2 n}$ back as $n$.

So Karatsuba multiplication is $O(n^{1.58})$ against the schoolbook method's $O(n^2)$. The gap is not dramatic at small sizes, and the extra additions and bookkeeping mean the simple method wins below a crossover point of a few dozen digits, which is why real big-integer libraries switch methods by size rather than committing to one. Above that point the gap widens without limit.

:::info The same answer from the master theorem
Counting only multiplications keeps the arithmetic clean but understates the algorithm, since each step also performs additions, subtractions and shifts on $n$-digit numbers, costing $\Theta(n)$. The honest recurrence is therefore

$$
T(n) = 3\,T\!\left(\frac{n}{2}\right) + \Theta(n)
$$

which is exactly the form the [[solving-recurrences|master theorem]] handles. Here $a = 3$, $b = 2$, and $c_{\text{crit}} = \log_2 3 \approx 1.585$. The combining cost $\Theta(n)$ grows more slowly than $n^{1.585}$, so this is case 1 and $T(n) = \Theta(n^{\log_2 3})$. The linear overhead does not change the answer, which is the substantive point: the recursion branches faster than the combining work grows, so the leaves dominate and the additions are genuinely free.
:::

:::example Two products by hand
Take $62 \cdot 37$, so $n = 2$ with $a = 6$, $b = 2$ from the first number and $c = 3$, $d = 7$ from the second.

$$
\begin{align*}
62 \cdot 37 &= (10^{2/2} \cdot 6 + 2)(10^{2/2} \cdot 3 + 7) \\
&= 10^2 \,\textcolor{red}{6 \cdot 3} + 10^{2/2}\,\textcolor{red}{6 \cdot 3} + 10^{2/2}\,\textcolor{green}{2 \cdot 7} + \textcolor{green}{2 \cdot 7} + 10^{2/2}\,\textcolor{orange}{(6-2)(7-3)} \\
&= 10^2 \cdot \textcolor{red}{18} + 10 \cdot \textcolor{red}{18} + 10 \cdot \textcolor{green}{14} + \textcolor{green}{14} + 10 \cdot \textcolor{orange}{16} \\
&= 1800 + 180 + 140 + 14 + 160 \\
&= 2294
\end{align*}
$$

Three digit multiplications were used, $6 \cdot 3$, $2 \cdot 7$ and $4 \cdot 4$, where the schoolbook method needs four.

Four-digit numbers work the same way, with the three products now being two-digit multiplications that recurse in turn. For $6237 \cdot 5898$, split as $a = 62$, $b = 37$, $c = 58$, $d = 98$:

$$
\begin{align*}
6237 \cdot 5898 &= 10^4\,\textcolor{red}{62 \cdot 58} + 10^{2}\,\textcolor{red}{62 \cdot 58} + 10^{2}\,\textcolor{green}{37 \cdot 98} + \textcolor{green}{37 \cdot 98} + 10^{2}\,\textcolor{orange}{(62-37)(98-58)}
\end{align*}
$$

and the first of those three is itself a Karatsuba step, with $a = 6$, $b = 2$, $c = 5$, $d = 8$:

$$
\begin{align*}
\textcolor{red}{62 \cdot 58} &= 10^2 \cdot 6 \cdot 5 + 10 \cdot 6 \cdot 5 + 10 \cdot 2 \cdot 8 + 2 \cdot 8 + 10\,(6-2)(8-5) \\
&= 3000 + 300 + 160 + 16 + 120 \\
&= 3596
\end{align*}
$$

The other two, $37 \cdot 98$ and $25 \cdot 40$, unfold the same way. Nine digit multiplications in total, against the sixteen the schoolbook method would need.
:::

## Where this leads

Karatsuba is the first member of a family. Splitting into three parts instead of two and applying the same trick harder gives Toom-Cook, and pushing the idea to its limit gives the Schönhage-Strassen algorithm, which multiplies via the fast Fourier transform in $O(n \log n \log \log n)$. The broader lesson is the one the [[solving-recurrences|master theorem]] formalizes: in a divide-and-conquer algorithm, removing a single subproblem from each step changes the exponent of the running time, not merely its constant, because the saving is taken again at every level of the recursion.
