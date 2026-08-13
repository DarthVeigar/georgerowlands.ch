---
title: Countability
type: concept
created: 2026-08-10
updated: 2026-08-11
tags: [math, theory]
status: draft
sources: ["src:1110f9f699"]
---

# Countability

Counting a finite set is easy, and the answer is a number. Counting an infinite one needs a decision about what "the same size" is going to mean, and once that decision is made the results stop being obvious: some infinite sets turn out to be the same size as a proper subset of themselves, and some infinite sets turn out to be strictly larger than others.

## Infinity

Infinity, written $\infty$, is not a number. It is not a real number in particular, so $\infty \notin \mathbb{R}$, and it is not an element of any of the sets on [[number-sets]]. It is a concept describing a quantity that grows without bound. What makes it confusing is that the same symbol is used for two related but different jobs.

In calculus it is shorthand inside a limit. Writing $\lim_{x \to \infty} f(x) = \infty$ does not evaluate anything at infinity, it says that $f(x)$ can be made as large as desired by taking $x$ large enough. The symbol is part of the sentence, not a value being computed with.

In set theory it describes size. A set is infinite when it has more elements than any finite set, and the rest of this page is about the fact that this single word covers several genuinely different sizes.

### Arithmetic with infinity

Some arithmetic can be done with $\infty$, in the extended real line where it is added to $\mathbb{R}$ as a formal symbol. Each rule below is really a statement about limits, and each one holds because nothing finite can change an unbounded quantity.

- **Addition:** $\infty + a = \infty$ for any real $a$, since no finite amount reaches the end of something endless. Likewise $\infty + \infty = \infty$ and $-\infty + a = -\infty$.
- **Subtraction:** $\infty - a = \infty$ and $-\infty - a = -\infty$, which is addition with a sign.
- **Multiplication:** $\infty \cdot a = \infty$ for $a > 0$ and $-\infty$ for $a < 0$, with the sign rules behaving as expected, so $\infty \cdot \infty = \infty$ and $(-\infty) \cdot (-\infty) = \infty$.
- **Division:** $\tfrac{\infty}{a} = \pm\infty$ following the sign of $a$, and $\tfrac{a}{\infty} = 0$ for any real $a$, since dividing a fixed amount into ever more pieces makes each piece vanish.

Four combinations have no consistent value and are called **indeterminate forms**:

$$
\infty - \infty
\qquad
\infty \cdot 0
\qquad
\frac{\infty}{\infty}
\qquad
\frac{0}{0}
$$

They are undefined not from squeamishness but because the answer depends on how the quantities got large. Both $n$ and $n^2$ tend to infinity, and $n^2 - n$ tends to infinity while $n - n$ is zero throughout, so $\infty - \infty$ would need two different values at once. Which one occurs is decided by the specific limit, and l'Hôpital's rule is a tool for resolving the quotient forms.

## Finite sets

A set is **finite** when its elements can be counted off and the count is a natural number. Made precise, $A$ is finite when there is a bijection, in the sense of [[functions]], between $A$ and $\{1, 2, \ldots, n\}$ for some $n \in \mathbb{N}$. That bijection is literally the act of counting: it points at each element once and assigns it a position. The number $n$ is the cardinality $|A|$ from [[sets]]. With $n = 0$ the right-hand set is empty, so the empty set is finite with cardinality $0$.

![Counting is a pairing, and the number counted to is the last position it uses. The pairing stops, which is the only thing separating this figure from the two after it, and where it stops is the cardinality.|560](../../../assets/countability/finite-count.webp)

Building the definition on bijections rather than on counting is what lets it be extended. Two sets are **equinumerous**, or of equal cardinality, when a bijection exists between them, and that phrasing never mentions a number:

$$
|A| = |B| \iff \text{there is a bijection } f: A \to B
$$

This is an [[equivalence-relations|equivalence relation]], since the identity function gives reflexivity, inverting a bijection gives symmetry, and composing two gives transitivity. Its classes are the cardinalities, and for finite sets they are labeled by the natural numbers. For infinite sets they are labeled by something new.

:::example
Finite sets:

- $\{1,2,3,4,5\}$, matched against $\{1,\ldots,5\}$ by the identity.
- $\{2,4,6,8,10\}$, matched by $2k \mapsto k$.
- The letters of the Latin alphabet, matched by alphabetical position.
- $\emptyset$, matched against the empty set.

Not finite:

- $\mathbb{N}$, $\mathbb{Z}$ and $\mathbb{R}$, none of which can be exhausted by any $\{1,\ldots,n\}$.
:::

## Infinite sets

A set is **infinite** when it is not finite, so no $\{1,\ldots,n\}$ is large enough to match it. Informally, it is any set whose listing ends in "$\ldots$".

Infinite sets break a rule that finite sets obey. On [[sets]] a proper subset was strictly smaller than its superset, and for infinite sets that fails outright: the even numbers $E = \{2, 4, 6, \ldots\}$ are a proper subset of $\mathbb{N}$, and yet halving, $2k \mapsto k$, pairs $E$ off with the whole of $\mathbb{N}$. So there are exactly as many even numbers as natural numbers, and this is not a paradox but the price of defining size by matching. Being matchable with a proper subset of itself is in fact an alternative definition of infinite.

![Halving gives every even number exactly one natural number and every natural number exactly one even number, so the rows pair off with nothing left over on either side. The marked entries of the lower row are the upper row over again, which is $E$ sitting inside the very set it has just been matched with.|660](../../../assets/countability/evens-bijection.webp)

## Countable sets

Some infinite sets can still be counted off, provided the counting is allowed to run forever. A set is **countably infinite** when there is a bijection between it and $\mathbb{N}$, which is to say its elements can be arranged in an infinite list $a_1, a_2, a_3, \ldots$ in which every element appears exactly once. A set is **countable** when it is finite or countably infinite.

The list is the whole idea. Providing one is providing the bijection, since the position in the list is the natural number assigned to the element. What matters is that every element appears at some finite position, and an enumeration that never reaches certain elements is not a valid one.

![Alternating outward from $0$ is what makes this list valid: each hop crosses zero and reaches one step further, so every integer arrives at a finite position. Setting off in one direction only would enumerate the positives perfectly and never come back for anything negative.|700](../../../assets/countability/integers-listed.webp)

:::example
- $\mathbb{N}$ is countable by the identity.
- $\mathbb{Z}$ is countable, which is the first surprise, since it looks twice as long as $\mathbb{N}$. Listing it in the order $0, 1, -1, 2, -2, \ldots$ alternates between the two directions and reaches every integer at a finite position. As a formula, the bijection $f: \mathbb{Z} \to \mathbb{N}^+$ is

  $$
  f(n) = \begin{cases} 2n & n \geq 1 \\ -2n + 1 & n \leq 0 \end{cases}
  $$

  sending the positives to the even numbers and the rest to the odd ones, so $f(0) = 1$, $f(1) = 2$, $f(-1) = 3$, $f(2) = 4$ and so on.
- The even numbers are countable by halving, $2k \mapsto k$, and the odd numbers by $2k - 1 \mapsto k$, each pairing off with $\mathbb{N}$ as the figure above does.
- The primes are countable, being an infinite subset of $\mathbb{N}$, and every infinite subset of a countable set is countable: keep the list and delete the entries that are not in the subset, and what remains is still a list.
:::

The rationals are countable too, which is a bigger surprise, since between any two of them lies another. Arrange the fractions $\tfrac{p}{q}$ in a grid with $p$ along one axis and $q$ along the other, then walk the grid along its diagonals rather than along a row, skipping any fraction already seen in lower terms. Every fraction sits at a finite position in some finite diagonal, so every one is reached. Walking a row instead would never finish the first row, which is why the diagonal order is the point.

![A diagonal holds finitely many fractions, so walking one diagonal at a time reaches every $\tfrac{p}{q}$ after finitely many steps, at the position marked beside it. Struck entries are values already listed in lower terms, and the first row alone would consume the whole list without ever reaching $\tfrac{2}{1}$.|540](../../../assets/countability/rationals-diagonal-walk.webp)

The skipping deserves a word, since throwing entries away could in principle break an enumeration. It does not, for the same reason the primes were countable above: deleting entries from a list leaves a list, because the survivors keep their order and move up to fill the gaps, so each still sits at a finite position.

Nothing even has to be deleted. The walk hands out positions by a formula, since $\tfrac{p}{q}$ lies on the diagonal $d = p + q$, the diagonals before it hold $1 + 2 + \cdots + (d - 2)$ cells, and it is the $p$-th cell of its own:

$$
N\!\left(\tfrac{p}{q}\right) = \frac{(p + q - 2)(p + q - 1)}{2} + p
$$

giving $N(\tfrac{1}{1}) = 1$, $N(\tfrac{1}{2}) = 2$, $N(\tfrac{2}{1}) = 3$, $N(\tfrac{1}{3}) = 4$, which is the numbering in the figure. Restricted to fractions in lowest terms $N$ is injective, and an injection into $\mathbb{N}$ is all that countability asks: it matches $\mathbb{Q}^+$ with a subset of $\mathbb{N}$, and every subset of a countable set is countable. The skipped cells are simply positions that go unused.

That handles the positive rationals, and the rest come from the trick already used for $\mathbb{Z}$: start at $0$ and alternate between the positive list and its negative mirror.

The construction settles something the intuition gets wrong. **Density**, the property that between any two elements of a set lies another, has nothing to do with countability: $\mathbb{Q}$ is dense and countable. Whatever makes $\mathbb{R}$ bigger, it is not that its elements are packed closely together.

## Uncountable sets

Every set so far has turned out to be countable, several of them against expectation and only once the right order was found. That run ends here, with sets for which no order works at all.

A set is **uncountable** when it is infinite and no list of its elements exists. That claim is stronger than it sounds. It is not that no list has been found, but that none can be, so it has to defeat every enumeration anyone could ever propose, including the clever ones that rescued $\mathbb{Z}$ and $\mathbb{Q}$. Ruling out an infinity of unseen attempts is what makes uncountability hard to establish, and Cantor's first proof of one came in 1874, with the sharper argument below following in 1891.

The real numbers are the standard example, and the wrong reason for believing it is worth clearing away first.

![Each line marks the multiples of one power of ten, and each step magnifies the gap between two neighbouring marks. That gap holds nothing at all at the resolution above it and nine marks at the next, and the same happens again a level down. These are only the decimal fractions, a thin sliver of $\mathbb{Q}$, and even they never run out.|520](../../../assets/countability/zooming-the-rationals.webp)

Zooming in forever is the usual intuition offered for why $\mathbb{R}$ is uncountable, and it does not work, since $\mathbb{Q}$ behaves the same way under a microscope and is countable. Made precise, $\tfrac{3}{10}$ and $\tfrac{4}{10}$ are neighbours among the tenths with nothing between them, and yet $[0.3, 0.4]$ holds nine numbers of the form $\tfrac{k}{100}$, ninety-nine of the form $\tfrac{k}{1000}$, nine hundred and ninety-nine of the form $\tfrac{k}{10^4}$, and so on without end. That undersells it, since between any two rationals $a < b$ sits $\tfrac{a + b}{2}$, so no interval however short is ever exhausted, by decimal fractions or by anything else. That is the density noted above, and $\mathbb{R}$ has no more of it than $\mathbb{Q}$ does.

So an actual proof has to work differently, and show that **every** proposed list of reals misses one. Cantor found the way to do it.

### Cantor's diagonal argument

Defeating every list at once sounds impossible, and the way through is not to try them one by one. Take an arbitrary list as given, whatever it happens to be, and build from the list itself a number it cannot contain. The construction is allowed to read the list, which is the only thing distinguishing one attempt from another, so an argument that works against an arbitrary list works against all of them.

What to build is the idea. A real number in $(0,1)$ is a sequence of decimal digits, so a list of them is a grid, one number per row. Reading that grid down its diagonal takes the first digit of the first number, the second digit of the second, and so on, meeting every row exactly once and each in a different place. Changing every digit met along the way produces a number that differs from row $i$ in place $i$, for every $i$ at once, and differing in one place is enough.

:::proof
The interval $(0,1)$ is uncountable, and so is $\mathbb{R}$.

Suppose for the sake of contradiction that the reals in $(0,1)$ can be listed as $x_1, x_2, x_3, \ldots$, and write each in decimal:

$$
\begin{align*}
x_1 &= 0.\,d_{11}\,d_{12}\,d_{13}\,d_{14}\ldots \\
x_2 &= 0.\,d_{21}\,d_{22}\,d_{23}\,d_{24}\ldots \\
x_3 &= 0.\,d_{31}\,d_{32}\,d_{33}\,d_{34}\ldots \\
&\;\;\vdots
\end{align*}
$$

where $d_{ij}$ is the $j$-th digit of the $i$-th number. Now build a new number $y = 0.\,e_1 e_2 e_3 \ldots$ by walking down the diagonal and changing every digit it meets:

$$
e_i = \begin{cases} 5 & \text{if } d_{ii} \neq 5 \\ 4 & \text{if } d_{ii} = 5 \end{cases}
$$

Then $y$ is a real number in $(0,1)$, since it is a decimal expansion beginning $0.$ with digits that are never all zero and never all nine.

But $y$ cannot be anywhere in the list. It is not $x_1$, because their first digits differ by construction. It is not $x_2$, because their second digits differ. In general it is not $x_i$ for any $i$, because they differ at the $i$-th digit. Restricting the digits to $4$ and $5$ avoids the one loophole in this argument, namely that $0.4999\ldots$ and $0.5000\ldots$ are the same number, since no number built this way ends in all nines or all zeros.

So the list, which was supposed to contain every real in $(0,1)$, misses $y$. Since the list was arbitrary, no list can work.

That settles the interval, and the whole line follows from it. A list of $\mathbb{R}$ would become a list of $(0,1)$ by deleting every entry outside the interval, and deleting entries from a list leaves a list, so $\mathbb{R}$ can have no list either. The two are in fact exactly the same size, since

$$
x \mapsto \tan\!\left(\pi\left(x - \tfrac{1}{2}\right)\right)
$$

is a bijection from $(0,1)$ onto $\mathbb{R}$: it is continuous and strictly increasing on the interval, and it runs from $-\infty$ to $+\infty$ across it, stretching the interval over the entire line. $\blacksquare$
:::

![The list is granted first, complete as claimed, and only then is $y$ built to disagree with it one row at a time: it differs from $x_1$ in the first digit, from $x_2$ in the second, and from $x_i$ in the $i$-th. A single disagreement rules a row out, and every row gets one.|560](../../../assets/countability/diagonal-argument.webp)

The argument is worth remembering as a technique rather than as a fact about $\mathbb{R}$. **Diagonalization** defeats any proposed enumeration by building an object that disagrees with the $i$-th entry in the $i$-th place, and the recipe survives changing what the entries are and what disagreeing with one means, which is why it turns up in such different places.

- Cantor's theorem, below, keeps the diagonal and replaces digits with membership, so the object built is a subset rather than a number.
- [[undecidability]] replaces them with whether a machine accepts its own description, producing a language no Turing machine recognizes, and the halting problem falls to the same move.

In each case the work is finding the right grid and the right way to disagree. The diagonal itself never changes.

:::example
The irrational numbers $\mathbb{R} \setminus \mathbb{Q}$ are uncountable.

The tempting argument, that they are a subset of an uncountable set, does not work: $\mathbb{Q}$ is also a subset of $\mathbb{R}$ and is countable, so being a subset settles nothing.

The correct argument runs the other way. Suppose the irrationals were countable. A union of two countable sets is countable, by interleaving their two lists into one, so $\mathbb{R} = \mathbb{Q} \cup (\mathbb{R} \setminus \mathbb{Q})$ would then be countable as well, contradicting the diagonal argument. So the irrationals are uncountable.

The conclusion is sharper than it looks. The rationals are countable and the irrationals are not, so in the sense of cardinality almost every real number is irrational, even though the rationals are dense.
:::

### Cantor's theorem

Uncountable is not a second and final size, and diagonalization is what shows it. Nothing in the argument above actually depended on digits. What it used was a grid, a way of asking the $i$-th row a yes-or-no question about position $i$, and the freedom to answer the opposite. Subsets supply all three, with membership as the question, and the result is stronger than the one about $\mathbb{R}$: it needs no list to begin with and applies to every set, however large.

:::proof
For any set $A$, there is no surjection from $A$ onto its power set $\mathcal{P}(A)$, so $|\mathcal{P}(A)| > |A|$.

Suppose $f : A \to \mathcal{P}(A)$ is any function. It assigns to each element a subset of $A$, and each element can then be asked a yes-or-no question: is it a member of the subset it was assigned? Collect the ones that say no:

$$
D = \{ a \in A \mid a \notin f(a) \}
$$

$D$ is a subset of $A$, so it is an element of $\mathcal{P}(A)$. Suppose $D = f(d)$ for some $d \in A$. Then asking whether $d \in D$ gives a contradiction either way:

- if $d \in D$, then by the definition of $D$ we have $d \notin f(d) = D$,
- if $d \notin D$, then $d$ satisfies the defining condition, so $d \in D$.

So $D$ is not in the image of $f$, and no function from $A$ can reach every subset. $\blacksquare$
:::

![The same table as before, with membership where the digits were: each row is the subset one element was assigned, each column asks about one element, and $D$ answers the opposite of the boxed cell down the diagonal. So $D$ disagrees with $f(a_i)$ about $a_i$ itself, for every $i$ at once, and is none of the rows.|560](../../../assets/countability/power-set-diagonal.webp)

Applied to $\mathbb{N}$ the theorem gives another proof that $\mathcal{P}(\mathbb{N})$ is uncountable, and applied to its own output over and over it produces an unending tower of strictly larger infinities, $|\mathbb{N}| < |\mathcal{P}(\mathbb{N})| < |\mathcal{P}(\mathcal{P}(\mathbb{N}))| < \cdots$, with no largest one. That is the promised justification for the remark about $\mathcal{P}(\mathbb{R}^2)$ on [[sets]].

The countable-versus-uncountable split has direct consequences wherever objects are described by finite means. There are only countably many finite strings over a finite alphabet, hence only countably many programs, proofs or descriptions, while there are uncountably many real numbers. Most real numbers therefore have no description at all, which is the counting argument behind incompressible strings on [[kolmogorov-complexity]].
