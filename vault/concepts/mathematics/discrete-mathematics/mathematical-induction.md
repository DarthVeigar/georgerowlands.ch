---
title: Mathematical Induction
type: concept
created: 2026-08-10
updated: 2026-08-10
tags: [math, theory]
status: draft
sources: ["src:d70ae4b071"]
---

# Mathematical Induction

Gauss, as a child, was told to add up the first hundred numbers and is said to have produced the answer immediately. The trick generalizes: the sum of the first $n$ natural numbers is

$$
\sum_{i=1}^{n} i = 1 + 2 + 3 + \ldots + n = \frac{n(n+1)}{2}
$$

and the reason is visible if the sum is written twice, once forwards and once backwards.

| | | | | | | |
|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
|$1$| $2$| $3$| $\ldots$| $n-2$| $n-1$| $n$|
|$n$| $n-1$| $n-2$| $\ldots$| $3$| $2$| $1$|
|$n+1$| $n+1$| $n+1$| $\ldots$| $n+1$| $n+1$| $n+1$|

Every column sums to $n+1$ and there are $n$ columns, giving $n(n+1)$. Each number was counted twice, so the answer is half that.

This is an explanation, not a proof. It shows the formula working for a generic picture of a sum, with an "$\ldots$" standing in for the part that was never checked. What is actually being claimed is an infinite list of separate statements,

$$
\begin{align*}
1 &= \frac{1(1+1)}{2} \\
1 + 2 &= \frac{2(2+1)}{2} \\
1 + 2 + 3 &= \frac{3(3+1)}{2} \\
&\;\;\vdots
\end{align*}
$$

and no finite argument can check them one by one. **Mathematical induction** is the technique for exactly this situation.

## The principle

To prove a statement $S_n$ for every natural number $n$, induction asks for two things:

- **Base case:** prove $S_1$ directly.
- **Inductive step:** prove that $S_k \implies S_{k+1}$ for an arbitrary $k$. The assumption $S_k$ made while doing this is the **inductive hypothesis**.

Notice that the inductive step is a conditional, so it is proved by the ordinary methods on [[proofs]]: assume $S_k$, derive $S_{k+1}$. Nothing claims that $S_k$ is actually true while this is being done.

The standard picture is a row of dominoes. Knocking the first one over is the base case, and the guarantee that each falling domino topples its neighbor is the inductive step. With both, every domino falls, no matter how far down the line it stands.

![A row of dominoes labeled with the statements S1, S2, S3 and so on. The first panel lines them up, the second knocks over S1, the third shows the k-th toppling the (k+1)-th, and the fourth shows the whole row fallen.|520](../../../assets/mathematical-induction/falling-dominoes.png)

:::proof
**The statements $S_1, S_2, S_3, \ldots$ are all true.**

Proof:

1. **Base case:** show that $S_1$ is true.
2. **Inductive hypothesis:** assume $S_k$ is true for an arbitrary $k$.
3. **Inductive step:** using that assumption, show $S_{k+1}$ is true.

Therefore $S_n$ holds for all $n$. $\blacksquare$
:::

The base case does not have to be $1$. A claim about all $n \geq 5$ starts its induction at $5$, and the dominoes simply begin further along the line.

:::example
**For all $n \in \mathbb{N}^+$, the sum of the first $n$ natural numbers is $\frac{n(n+1)}{2}$.**

Proof:

1. **Base case:** for $n = 1$ the sum is $1$, and $\frac{1(1+1)}{2} = \frac{2}{2} = 1$. The two agree.
2. **Inductive hypothesis:** assume $\sum_{i=1}^{k} i = \frac{k(k+1)}{2}$ for some $k \geq 1$.
3. **Inductive step:** the sum of the first $k+1$ numbers is the sum of the first $k$ plus the new term, and the hypothesis replaces the first part:

   $$
   \begin{align*}
   \sum_{i=1}^{k+1} i = \left(\sum_{i=1}^{k} i\right) + (k+1)
   &= \frac{k(k+1)}{2} + (k+1) \\
   &= \frac{k(k+1) + 2(k+1)}{2} \\
   &= \frac{(k+1)(k+2)}{2}
   \end{align*}
   $$

   which is the claimed formula with $k+1$ in place of $k$.

Therefore the formula holds for all $n \in \mathbb{N}^+$. $\blacksquare$

The shape of the inductive step is worth extracting, because it repeats in nearly every induction on a sum. Split off the last term to expose a copy of the smaller case, replace that copy using the hypothesis, and then do algebra until the target appears. The only creative part is recognizing what the target looks like with $k+1$ substituted, here $\frac{(k+1)(k+2)}{2}$ rather than $\frac{(k+1)(k+1+1)}{2}$ left unsimplified.
:::

## Why it works

Induction can look like it assumes what it sets out to prove. It does not, and the reason is the **well-ordering principle**: every non-empty set of natural numbers has a least element.

Suppose the base case and inductive step both hold, and yet some $S_n$ is false. Then the set of counterexamples is non-empty, so it has a smallest element $m$. It cannot be that $m$ equals the base case, since that was proved outright. So $m - 1$ is a natural number at or above the base, and it is not a counterexample, because $m$ was the smallest one. So $S_{m-1}$ is true, and the inductive step turns that into $S_m$ being true, contradicting $m$ being a counterexample. No counterexample can exist.

Well-ordering and induction are equivalent, in that each can be proved from the other. This is also why induction is a statement about the natural numbers specifically. There is no induction over the reals, because a non-empty set of reals need have no least element, as [[supremum-and-infimum]] shows with the open interval $(0,1)$.

## Strong induction

The ordinary inductive step gets one assumption, $S_k$, and sometimes that is not enough. A proof about $S_{k+1}$ may need to reach further back, to $S_{k-1}$ or to some $S_m$ with $m$ much smaller and not known in advance. **Strong induction** grants all of them at once:

- **Base case:** prove $S_1$, and as many further starting cases as the step requires.
- **Inductive step:** prove that if $S_1, S_2, \ldots, S_k$ all hold, then $S_{k+1}$ holds.

The name suggests a more powerful principle, but the two are equivalent. Applying ordinary induction to the statement "$S_1$ through $S_n$ all hold" gives strong induction, so nothing new has been assumed. What changes is convenience, and the choice between them is decided by what the inductive step actually needs.

:::example
**Every integer $n \geq 2$ is a product of prime numbers.**

Proof by strong induction.

1. **Base case:** $n = 2$ is prime, so it is a product of one prime.
2. **Inductive hypothesis:** assume every integer from $2$ to $k$ is a product of primes.
3. **Inductive step:** consider $k+1$. Either it is prime, in which case it is already such a product, or it is composite, so $k+1 = ab$ with $2 \leq a, b \leq k$. Both $a$ and $b$ fall in the range covered by the hypothesis, so each is a product of primes, and concatenating those factorizations gives one for $k+1$.

Therefore every integer $n \geq 2$ factors into primes. $\blacksquare$

Ordinary induction is useless here. Knowing that $k$ factors into primes says nothing whatsoever about $k+1$, since consecutive integers have unrelated factorizations. What the step needs is the factorizations of $a$ and $b$, two numbers whose size is not known until the factor pair is found, and strong induction is what makes them available.
:::

### Why more than one base case

An inductive step that reaches back $j$ places needs $j$ starting cases, because for small $n$ the step reaches below the base and has nothing to stand on. A step that computes $S_{k+1}$ from $S_k$ and $S_{k-1}$ is fine at $k = 5$, where both are available, but at the very bottom it would need $S_0$, which was never established.

The count is mechanical: give the step whatever it reaches for, and check the smallest case where it is applied.

:::example
**Let $a_0 = 1$, $a_1 = 2$ and $a_n = 3a_{n-1} - 2a_{n-2}$ for $n \geq 2$. Then $a_n = 2^n$ for all $n \in \mathbb{N}$.**

Proof by strong induction.

1. **Base cases:** $a_0 = 1 = 2^0$ and $a_1 = 2 = 2^1$. Both are checked directly.
2. **Inductive hypothesis:** assume $a_m = 2^m$ for all $m \leq k$, where $k \geq 1$.
3. **Inductive step:** since $k + 1 \geq 2$, the recurrence applies, and both $a_k$ and $a_{k-1}$ are covered by the hypothesis:

   $$
   a_{k+1} = 3a_k - 2a_{k-1} = 3 \cdot 2^k - 2 \cdot 2^{k-1} = 3 \cdot 2^k - 2^k = 2 \cdot 2^k = 2^{k+1}
   $$

Therefore $a_n = 2^n$ for all $n$. $\blacksquare$

Dropping the second base case breaks the proof at exactly one place. With only $a_0$ verified, the step at $k+1 = 2$ would need $a_1$, which nothing has established, and the chain never starts. Verifying the correctness of a closed form against a [[recurrence-relations]] definition is the most common use of induction in practice, and the number of base cases always matches the order of the recurrence.
:::

## Smallest counterexample

The **smallest counterexample** method is induction and contradiction combined, and it is the well-ordering argument used directly rather than packaged as a principle. To prove $S_n$ for all $n$: assume some counterexample exists, let $m$ be the smallest one, and derive a contradiction from its minimality. Since $m$ is smallest, $S_{m-1}$ holds, which is the inductive hypothesis arriving through the back door.

The method has the same content as induction and a different feel, and it is often the more natural way to write an argument whose contradiction is easier to see than its construction.

:::example
**Every integer $n \geq 8$ can be written as $3a + 5b$ for some $a, b \in \mathbb{N}$**, which is to say any amount of postage from 8 upwards can be made from 3-cent and 5-cent stamps.

Proof: suppose not, and let $m$ be the smallest integer at least 8 that cannot be written this way.

- Checking the first three values directly: $8 = 3 + 5$, $9 = 3 + 3 + 3$ and $10 = 5 + 5$. So $m \geq 11$.
- Then $m - 3 \geq 8$, and $m - 3 < m$, so by minimality $m - 3$ is not a counterexample and can be written as $3a + 5b$.
- But then $m = 3(a+1) + 5b$, so $m$ can be written that way too.

This contradicts $m$ being a counterexample, so none exists. $\blacksquare$

The three checked values are the base cases in disguise, and they are needed for the same reason as before: the step subtracts 3, so it must not fall below 8, which is only guaranteed once $m \geq 11$.
:::
