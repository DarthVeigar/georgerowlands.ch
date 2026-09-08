---
title: Sequences
type: concept
created: 2026-08-28
updated: 2026-08-29
tags: [math, theory]
status: draft
sources: ["src:fae3443ab2"]
---

# Sequences

A sequence is a list of objects. Unlike a [[sets|set]], the order matters, and the same object may appear as often as it likes. The objects are called the **elements** or **terms** of the sequence, and they are usually written between round or square brackets, or simply separated by commas:

$$
(a_1, a_2, a_3, \dots, a_n)
\qquad
[a_1, a_2, a_3, \dots, a_n]
\qquad
a_1, a_2, a_3, \dots, a_n
$$

A sequence may have no elements at all, in which case it is the **empty sequence** $()$. The number of elements is the **length**, which can be finite or infinite.

:::example
- $(1, 2, 3, 4, 5)$ has 5 elements.
- $(1, 1, 1, 1, 1)$ has 5 elements, all of them the number $1$. In a set the repetition would collapse to $\{1\}$.
- $(1, 2, 3, \dots)$ is infinite.
- $()$ is empty.
:::

## Indexing

The elements are indexed by natural numbers, where the index records the position. The first index is usually $1$ in mathematics and $0$ in computer science, so a page has to say which it means. Everything below counts from $1$.

Indexing is what lets a sequence be defined as a function on the naturals:

$$
a:\ \mathbb{N} \to \mathbb{R}, \qquad n \mapsto a_n
$$

The function $a$ sends an index to the element sitting at that position, so a real sequence is nothing more than a real-valued [[functions|function]] whose domain happens to be $\mathbb{N}$. That view is worth keeping, because it is what allows results about functions to be pointed at sequences later.

The index is written as a subscript, so $a_n$ is the $n$-th element. The whole sequence is written $(a_n)_{n \in \mathbb{N}}$, with common variations $(a_n)_{n=1}^{\infty}$ and $(a_n)_{n \geq 1}$ when the starting index matters.

## Forms of sequences

A sequence can be defined in three ways: by listing it, by a formula, or recursively.

### Enumeration

An **enumerated** sequence is defined by writing its elements out. This is the most direct way, and it works for short sequences or for ones whose pattern is obvious enough to continue with an ellipsis.

:::example
- $(1, 2, 3, 4, 5)$
- $(1, 1, 1, 1, 1)$
- $(1, -1, 1, -1, 1, -1, \dots)$
- $(1, 2, 4, 8, 16, \dots)$
:::

:::warning The ellipsis is not a definition
The "$\dots$" in $(1, 2, 4, 8, 16, \dots)$ is an instruction to the reader, not a mathematical symbol. It says "continue the pattern", and it leaves the reader to decide which pattern that is.

No finite list determines a continuation. Whatever the first $k$ terms are, infinitely many sequences agree on all of them and disagree afterwards, so the ellipsis cannot be doing the defining work.

The doubling reading of $1, 2, 4, 8, 16$ says the next term is $32$. But those are also the first five values of the number of regions cut out of a disc by all the chords joining $n$ points on its circle,

$$
r(n) = \binom{n}{4} + \binom{n}{2} + 1
$$

whose sixth value is $31$, not $32$. Both readings are consistent with everything written down, and only a stated rule separates them, which is what the [[binomial-coefficient|formula]] above supplies.

So enumeration with an ellipsis is shorthand for a definition given elsewhere. The other two forms are the ones that actually define, and the same caution applies wherever an ellipsis appears, including inside a [[summation#what-the-ellipsis-stands-for|sum]].
:::

### Formula

A **closed form** gives the $n$-th element directly from the index, so any term can be computed without computing the ones before it.

:::example
- $a_n = n$
- $a_n = n^2$
- $a_n = (-1)^n$
- $a_n = 2^n$
:::

### Recursively

A **recursive** definition gives the $n$-th element in terms of earlier ones. It needs base cases fixing the first few elements, and a recursive step producing the next from those already known, exactly as in a [[recurrence-relations|recurrence relation]].

The price is that reaching $a_{100}$ means computing all ninety-nine terms before it, unless the recursion can be solved into a closed form.

:::example
- $a_1 = 1$, $a_{n+1} = a_n + 1$ gives $(1, 2, 3, 4, 5, \dots)$
- $a_1 = 1$, $a_{n+1} = a_n^2 + 1$ gives $(1, 2, 5, 26, \dots)$
- $a_1 = 1$, $a_{n+1} = 2a_n$ gives $(1, 2, 4, 8, 16, \dots)$
- $a_1 = 1$, $a_2 = 1$, $a_{n+2} = a_{n+1} + a_n$ gives the Fibonacci sequence $(1, 1, 2, 3, 5, 8, 13, \dots)$
:::

## What the three forms reach

Three ways of defining a sequence invite two questions. Does every sequence have a recursive definition, and can every recursive definition be turned into a closed form? Both answers are negative, and for different reasons.

### Not every sequence satisfies a recurrence

A **first-order** recurrence $a_{n+1} = g(a_n)$ asks the current term to determine the next one by itself. A sequence that revisits a value and then continues differently defeats that immediately. Take

$$
(1, 2, 1, 3, 1, 4, \dots), \qquad a_{2k-1} = 1, \quad a_{2k} = k+1
$$

Here $a_1 = a_3 = 1$ while $a_2 = 2$ and $a_4 = 3$. Any $g$ would have to satisfy $g(1) = 2$ and $g(1) = 3$ at once, and a [[functions|function]] assigns one output per input, so no such $g$ exists.

Raising the order postpones this rather than answering it. What kills a recurrence of order $k$ is a repeated *window* of $k$ consecutive terms followed by different continuations, and a sequence that never repeats a value admits some rule trivially: define $g(a_n) := a_{n+1}$, which is well defined precisely because no value occurs twice.

That triviality is the point. The question worth asking is not whether a rule exists in the abstract, but whether one can be **written down**, and the next argument settles that.

### Almost no sequence can be written down at all

A formula, a recurrence, or a program is a finite string of symbols drawn from a finite alphabet. There are only [[countability|countably many]] such strings, since they can be listed by length and then alphabetically.

The sequences of $0$s and $1$s alone are already uncountable, which is exactly what [[countability#cantors-diagonal-argument|Cantor's diagonal argument]] shows: given any list of such sequences, flipping the $n$-th entry of the $n$-th sequence builds one that differs from every entry of the list.

A countable supply of descriptions cannot cover an uncountable collection of sequences. So **almost every sequence has no finite description of any kind**, neither a closed form nor a recurrence nor an algorithm. The three forms above reach a vanishingly small part of what exists, and every sequence anyone writes down is by construction one of the exceptional describable ones.

The argument gives no example, and it cannot: naming a specific undescribable sequence would describe it. It is a pure counting argument, and the gap it opens between objects and descriptions is what [[kolmogorov-complexity]] measures.

### From recurrence to closed form

The second question needs care, because it is not well posed until the permitted vocabulary is fixed. A recurrence already determines $a_n$ for each $n$, so admitting "whatever that recurrence computes" as a closed form would make the answer trivially yes. Asking for a closed form means asking for one built from an agreed stock of operations, and widening that stock changes the answer.

With the vocabulary fixed, one important case always succeeds. A **linear homogeneous recurrence with constant coefficients** can be solved by the characteristic equation, worked through on [[recurrence-relations#closed-forms]]. Fibonacci is the standard instance, whose closed form is Binet's formula

$$
a_n = \frac{1}{\sqrt 5}\left(\left(\frac{1+\sqrt 5}{2}\right)^{\!n} - \left(\frac{1-\sqrt 5}{2}\right)^{\!n}\right)
$$

where the irrational parts cancel at every $n$ to leave an integer.

Outside that case there is no general method, and failure can be genuine rather than a lack of ingenuity. For the class of hypergeometric closed forms, Petkovšek's algorithm decides the question outright: it returns a solution when one exists and a proof that none does otherwise. So "this recurrence has no closed form" is a provable statement once the class is named, not an admission of defeat.

A recurrence such as $a_{n+1} = a_n^2 + 1$ from the examples above is the usual sort of case. Its terms square at every step, so they grow doubly exponentially, and no closed form in the elementary functions is known.

## Equality

Two sequences are equal when they have the same length and agree position by position. Both halves of that need saying, since the second presumes the two are indexed the same way, and the first is a condition rather than an assumption.

A sequence is a function, so the strict reading is function equality, meaning the same domain and the same value at every point of it. Writing the index sets explicitly, for $(a_i)_{i \in I}$ and $(b_j)_{j \in J}$:

$$
(a_i)_{i \in I} = (b_j)_{j \in J}
\iff
I = J \ \text{ and } \ a_i = b_i \ \text{ for all } i \in I
$$

The condition on the index sets is what makes agreement in **length** part of the definition. Sequences of different lengths carry different index sets, so they fail before any element is looked at, and the values are only reached once the indices match. It also covers infinite sequences, where "same length" is not a claim about a number.

### Re-indexing

Read literally, $I = J$ is stricter than it should be. The list $1, 2, 3$ indexed from $1$ and the same list indexed from $0$ have index sets $\{1,2,3\}$ and $\{0,1,2\}$, so they are different functions, and yet they are plainly the same list. Where an index set starts is a convention, as the mathematicians' $1$ and the computer scientists' $0$ above already say.

What "the same list" needs is not that the index sets coincide but that they can be matched up **in order**, by a strictly increasing bijection $\sigma: I \to J$ with

$$
a_i = b_{\sigma(i)} \qquad \text{for all } i \in I
$$

Shifting the start by one is the case $\sigma(i) = i - 1$.

The increasing part is doing real work, because a bare bijection would only match the *number* of positions and could permute them, and $(1,2,3)$ and $(3,2,1)$ have index sets of the same size.

So when is same size enough? Exactly when it forces an order-preserving match, and for the index sets used here it always does:

- **Finite index sets.** Every finite totally ordered set of size $n$ is order-isomorphic to $\{1,\dots,n\}$, so two finite index sets of the same size can always be matched up in order. Same size and order-isomorphic say the same thing.
- **Index sets inside $\mathbb{N}$.** Every infinite subset of $\mathbb{N}$ is order-isomorphic to $\mathbb{N}$, by listing its elements in increasing order. So among subsets of $\mathbb{N}$, which is every index set on this page, same size is again exactly the right condition.

Size stops being enough once index sets are allowed that $\mathbb{N}$ does not contain. Indexing by $\mathbb{Z}$ gives a sequence running infinitely in both directions, and $\mathbb{Z}$ has the same cardinality as $\mathbb{N}$, so bijections between them exist. None is increasing: $\mathbb{N}$ has a first element and $\mathbb{Z}$ has none, and an increasing bijection would have to carry one to the other. A bi-infinite list is not a re-indexing of an ordinary one, however well the positions can be counted against each other.

For sequences as this page uses them, then, same size is the condition, and once a starting index is fixed the two readings agree and equality is the position-by-position test:

$$
(a_1, \dots, a_n) = (b_1, \dots, b_n) \iff a_i = b_i \ \text{ for all } i,\ 1 \leq i \leq n
$$

:::example
- $(1, 2, 3) = (1, 2, 3)$: same size, and the values agree at every position.
- $(1, 2, 3) \neq (3, 2, 1)$: same size, so the values get compared, and they differ at the first and third positions. A bijection between the index sets exists that would match the values up, and it is not increasing, which is exactly what the condition rules out.
- $(1, 2, 3) \neq (1, 2, 3, 4)$: three positions against four, so no bijection exists at all. That the first three agree is irrelevant, since the comparison never reaches them.
- $(a_i)_{i \in \{1,2,3\}} = (b_j)_{j \in \{0,1,2\}}$ with $a_1 = b_0$, $a_2 = b_1$, $a_3 = b_2$: different index sets, matched in order by $\sigma(i) = i-1$, so the same list written from a different starting index.
:::

## Ordered pairs and tuples

An **ordered pair** is a sequence of exactly two elements. It is the standard way to name a point in the plane, where the two entries are the $x$ and $y$ coordinates in the Cartesian coordinate system.

![An ordered pair (x, y) fixes a point in the plane: the first entry is read along the horizontal axis, the second along the vertical.|400](../../../assets/sequences/ordered-pair.png)

The same idea extends to any finite number of entries, giving an **$n$-tuple**, a sequence of exactly $n$ elements. In linear algebra an $n$-tuple is one way of writing a [[vectors|vector]]: a point in three-dimensional space is a 3-tuple, laid out as a row that is normally transposed into a column.

![An n-tuple lists n coordinates, one per dimension, which is how a vector in n-dimensional space is written out.|400](../../../assets/sequences/n-tuple.png)

## Monotonic sequences

The behaviour of a sequence can be read off from how its terms change. Some sequences only ever climb, others only ever fall, and these are the **monotonic** ones:

- $(a_n)$ is **monotonically increasing** when $a_n \leq a_{n+1}$ for all $n \geq 1$, and **strictly monotonically increasing** when $a_n < a_{n+1}$ for all $n \geq 1$,
- $(a_n)$ is **monotonically decreasing** when $a_n \geq a_{n+1}$ for all $n \geq 1$, and **strictly monotonically decreasing** when $a_n > a_{n+1}$ for all $n \geq 1$.

Increasing is also called non-decreasing, and decreasing non-increasing, which is the more honest name given that equal consecutive terms are allowed. A sequence that is one or the other is simply called monotonic.

Plotting the terms makes the property visible. If the heights never come back down the sequence is increasing, and if they never go up it is decreasing. Strictness means the plot never sits at the same level twice in a row.

![Two sequences plotted by index: one whose terms never decrease, and one whose terms never increase.|500](../../../assets/sequences/monotonic.png)

:::note
The definition above asks about every $n \geq 1$. When the interest is in long-run behaviour, such as convergence as $n \to \infty$, the first few terms are irrelevant and the condition is only imposed from some index $K$ onwards, written $n \geq K$. A sequence can misbehave for a hundred terms and still count as monotonic in this weaker sense.
:::

:::example
- $a_n = n^2$ is strictly monotonically increasing.
- $b_n = \frac{1}{n}$ is strictly monotonically decreasing.
- $c_n = (-1)^n$ is neither.
- $d_n = 1$ is both increasing and decreasing, and strictly neither.
:::

Claiming monotonicity is easy, and proving it takes one of three arguments.

The **difference** of consecutive terms is the most direct. If $a_{n+1} - a_n \geq 0$ for all $n$ the sequence is increasing, and if $a_{n+1} - a_n \leq 0$ it is decreasing, with strict inequalities giving the strict versions.

:::example Difference of consecutive terms
To show $a_n = \frac{1}{n}$ is strictly monotonically decreasing, show $a_{n+1} - a_n < 0$ for all $n \in \mathbb{N}$:

$$
\begin{align*}
a_{n+1} - a_n &= \frac{1}{n+1} - \frac{1}{n} \\
&= \frac{n - (n+1)}{n(n+1)} \\
&= \frac{-1}{n(n+1)} < 0
\end{align*}
$$

The numerator is negative and the denominator is positive for every $n \in \mathbb{N}$, so the difference is negative throughout.
:::

The **ratio** of consecutive terms works when all terms are positive. Dividing by a positive number preserves the inequality, so $\frac{a_{n+1}}{a_n} > 1$ means increasing and $\frac{a_{n+1}}{a_n} < 1$ means decreasing. The positivity is not decoration: for $a_n = -2^n$ the ratio is $2 > 1$ while the sequence falls.

:::example Difference and ratio compared
Take $a_n = \frac{2^n}{3^n}$. First by the difference, putting both terms over the common denominator $3^{n+1}$:

$$
\begin{align*}
a_{n+1} - a_n &= \frac{2^{n+1}}{3^{n+1}} - \frac{2^n}{3^n} \\
&= \frac{2^{n+1} - 3 \cdot 2^n}{3^{n+1}} \\
&= \frac{2^n(2 - 3)}{3^{n+1}} \\
&= -\frac{2^n}{3^{n+1}} < 0
\end{align*}
$$

Now by the ratio, which is cleaner because the powers cancel outright:

$$
\begin{align*}
\frac{a_{n+1}}{a_n} &= \frac{2^{n+1}}{3^{n+1}} \cdot \frac{3^n}{2^n} \\
&= \frac{2 \cdot 2^n \cdot 3^n}{3 \cdot 3^n \cdot 2^n} \\
&= \frac{2}{3} < 1
\end{align*}
$$

Both give the same verdict, and the ratio does it without ever needing a common denominator.
:::

The **derivative** is the third route, and it borrows from later material. A sequence is defined only at integers, so it has no derivative of its own. What can be differentiated is a real function $f$ that agrees with the sequence, $f(n) = a_n$ for every $n$. If $f' > 0$ on $[1, \infty)$ then $f$ is increasing there, and the sequence, being a sample of $f$ at the integers, increases with it. The link between the sign of a derivative and monotonicity is established on [[mean-value-theorem]].

:::example
Extend $a_n = n^2$ to $f(x) = x^2$ on $[1, \infty)$. Then $f'(x) = 2x > 0$ for every $x \geq 1$, so $f$ is strictly increasing on that interval and $a_n = f(n)$ is strictly monotonically increasing.
:::

## Bounded sequences

The second property worth reading off a sequence is whether it stays inside a fixed range. This is the notion of a [[supremum-and-infimum|bound]] applied to the set of values the sequence takes:

- $(a_n)$ is **bounded above** when there is a $c \in \mathbb{R}$ with $a_n \leq c$ for all $n$, and $c$ is an upper bound of the sequence,
- $(a_n)$ is **bounded below** when there is a $c \in \mathbb{R}$ with $a_n \geq c$ for all $n$, and $c$ is a lower bound.

A sequence bounded on both sides is **bounded**.

Boundedness is as visible in a plot as monotonicity. If a horizontal line can be drawn with every term below it the sequence is bounded above, and a pair of lines trapping every term means it is bounded.

![On the left every term stays below a single horizontal line, so the sequence is bounded above. On the right the terms are trapped between two lines, so the sequence is bounded.|500](../../../assets/sequences/bounded.gif)

The practical approach is to write out a few terms and look for the pattern. All-positive terms are bounded below by $0$, all-negative terms are bounded above by $0$, and terms oscillating between two values are bounded by them. Comparison also transfers a bound: if $a_n \leq b_n$ for all $n$ and $(b_n)$ is bounded above, then $(a_n)$ is bounded above too. Once a candidate bound is guessed, [[mathematical-induction|induction]] is usually the way to confirm it.

Boundedness turns out to be one half of the main tool for proving that a sequence has a limit, which is the subject of [[convergent-sequences]].

:::example
The starting index matters here, since a sequence beginning at $n = 0$ and the same formula beginning at $n = 1$ can have different bounds.

- $a_n = n^2$ is bounded below by $0$, and unbounded above.
- $a_n = -n$ is bounded above by $0$, and unbounded below.
- $a_n = -2n^2 + 4$ gives $2, -4, -14, -28, \dots$, bounded above by $2$.
- $a_n = \frac{1}{n}$ is bounded below by $0$ and above by $1$.
- $a_n = n - 5$ gives $-4, -3, -2, \dots$ from $n = 1$, bounded below by $-4$.
- $a_n = (-1)^n$ gives $-1, 1, -1, 1, \dots$, bounded below by $-1$ and above by $1$.
- $a_n = (-1)^n n^2$ gives $-1, 4, -9, 16, \dots$, bounded in neither direction, because the terms alternate in sign while growing in magnitude.
:::
