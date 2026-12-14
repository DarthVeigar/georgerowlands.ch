---
title: Order Relations
type: concept
created: 2026-08-10
updated: 2026-08-10
tags: [math, theory]
status: draft
sources: ["src:2b157c2353"]
---

# Order Relations

The [[equivalence-relations]] abstract what "the same as" means. Order relations do the same for "less than or equal to", and they are built from the properties on [[relations]] with a single substitution: antisymmetry replaces symmetry.

## Partial order

A **partial order** on a set $X$ is a homogeneous relation $R$ that is reflexive, antisymmetric and transitive. It is also called a weak order, and because it expresses an ordering it is almost always written $\leq$ rather than $R$. The pair $P = (X, R)$, or $(X, \leq)$, is a **partially ordered set**, universally shortened to **poset**.

Spelled out, for all $a, b, c \in X$:

- **Reflexivity:** $a \leq a$.
- **Antisymmetry:** if $a \leq b$ and $b \leq a$, then $a = b$.
- **Transitivity:** if $a \leq b$ and $b \leq c$, then $a \leq c$.

Each matches the everyday reading of the symbol:

- anything is less than or equal to itself, because it is equal to itself,
- if two things are each at most the other, they are the same thing,
- being below something that is below a third thing puts you below the third.

The single change from an equivalence relation carries all the weight. Symmetry says that $a \equiv b$ makes $b \equiv a$ with no consequence for whether $a$ and $b$ are equal, so an equivalence relation can hold in both directions between genuinely different elements. Antisymmetry forbids that: two-way comparison forces equality. An equivalence relation groups elements, and a partial order ranks them.

The word **partial** flags what is not required. Nothing says every pair of elements must be comparable, so a poset may contain elements $a$ and $b$ with neither $a \leq b$ nor $b \leq a$. Such elements are **incomparable**.

:::example
On $X = \{1,2,3,4,5\}$, all three of these are partial orders.

- $R = \{(1,1),(2,2),(3,3),(4,4),(5,5)\}$, the identity relation, where no two distinct elements are comparable at all.
- $R = \{(1,2),\allowbreak(2,3),\allowbreak(3,4),\allowbreak(4,5),\allowbreak(1,3),\allowbreak(1,4),\allowbreak(1,5),\allowbreak(2,4),\allowbreak(2,5),\allowbreak(3,5)\}$ together with the five loops, which is the usual ordering of the numbers.
- $R = \{(1,2),(2,3),(3,4),(1,3),(1,4),(2,4)\}$ together with the loops, which orders $1$ through $4$ and leaves $5$ related to nothing but itself.

The third is the interesting one. That $5$ is incomparable to everything else does not disqualify it, since reflexivity, antisymmetry and transitivity are all still satisfied. This is exactly what "partial" allows.
:::

:::example Subset inclusion is a partial order
On the power set $\mathcal{P}(X)$ of any set, the relation $\subseteq$ from [[sets]] is a partial order.

- Reflexive, since $A \subseteq A$.
- Antisymmetric, since $A \subseteq B$ and $B \subseteq A$ together mean $A$ and $B$ have exactly the same elements, so $A = B$. This is the standard method for proving two sets equal.
- Transitive, since an element of $A$ is an element of $B$ and hence of $C$.

It is emphatically not total. Taking $X = \{1,2\}$, the subsets $\{1\}$ and $\{2\}$ are incomparable, since neither contains the other.
:::

:::example Divisibility is a partial order
On $\mathbb{N}^+$, the relation $a \mid b$, read "$a$ divides $b$", is a partial order. Every number divides itself, two numbers that divide each other are equal, and divisors of divisors are divisors.

It is not total either. Neither $2 \mid 3$ nor $3 \mid 2$ holds, so those two are incomparable, while $2 \mid 4$ and $3 \mid 6$ are comparisons that do hold.
:::

## Strict partial order

Replacing "less than or equal to" with "strictly less than" gives a **strict partial order**, also called a strong order, written $<$. It is irreflexive, asymmetric and transitive:

- **Irreflexivity:** $a < a$ never holds.
- **Asymmetry:** if $a < b$ then $b < a$ does not hold.
- **Transitivity:** if $a < b$ and $b < c$, then $a < c$.

Again each matches the everyday reading, with "not less than itself" replacing "at most itself".

Asymmetry and antisymmetry are easy to confuse and say different things. Asymmetry forbids two-way comparison outright. Antisymmetry permits it and concludes that the elements are equal. Only one of these is compatible with reflexivity, which is why the weak order uses antisymmetry and the strict order uses asymmetry.

The two kinds of order carry the same information, and each is recoverable from the other:

$$
a < b \iff a \leq b \land a \neq b
\qquad\qquad
a \leq b \iff a < b \lor a = b
$$

So nothing is lost by working with whichever is more convenient. Strict orders make cleaner statements about ranking, and weak orders compose better with equality.

:::example
On $X = \{1,2,3,4,5\}$, compare two candidates.

- $R = \{(1,2),(2,3),(3,4),(4,5)\}$ is not a strict partial order, because transitivity fails: $1 < 2$ and $2 < 3$ are present but $(1,3)$ is missing.
- $R = \{(1,2),(2,3),(3,4),(1,3),(1,4),(2,4)\}$ is one, being the strict ordering of $1$ through $4$ with every implied pair listed and $5$ left incomparable.

Transitivity is the property most often violated by accident, since it demands that every short cut appear explicitly, and the number of required pairs grows quickly with the size of the set.
:::

## Total order

A **total order** is a partial order in which every pair of elements is comparable:

$$
\forall a, b \in X,\ a \leq b \lor b \leq a
$$

This extra condition is called **totality** or connexity. Note that it implies reflexivity, by taking $b = a$, so a total order can equally be defined as a transitive, antisymmetric, total relation.

:::example
The natural numbers under $\leq$ form a total order. Given any two, one of them is at most the other, with no exceptions.

The power set of $X$ under $\subseteq$ does not. With $X = \{1,2\}$, the comparison $\{1\} \subseteq \{1,2\}$ holds, but $\{1\}$ and $\{2\}$ are incomparable in both directions. Containment simply says nothing about how those two subsets are related.
:::

## Hasse diagrams

A poset can be drawn as a graph with the elements as vertices and the relation as edges, but drawing every pair is unreadable: reflexivity puts a loop on every vertex and transitivity adds an edge for every short cut. A **Hasse diagram** draws only what cannot be inferred.

The edges it keeps are the **cover relations**. An element $b$ covers $a$ when $a \leq b$, the two are distinct, and there is no $c$ strictly between them, meaning no $c$ with $a \leq c \leq b$ other than $a$ and $b$ themselves. Loops are dropped as implied by reflexivity, short cuts are dropped as implied by transitivity, and direction is conveyed by drawing the larger element higher rather than by arrowheads.

![A Hasse diagram keeps only what cannot be inferred: no loops, no short cuts, and height instead of arrowheads, leaving the cover relations of $\subseteq$ on the subsets of $\{1,2,3\}$.|320](../../../assets/order-relations/power-set-hasse.webp)

The power set of $\{1,2,3\}$ under $\subseteq$ shows the effect. There is no edge from $\emptyset$ straight to $\{1,2,3\}$, even though the containment holds, because the singletons and pairs lie between them. Incomparability is visible too: $\{1\}$ and $\{2\}$ sit at the same height with no path running from one to the other.

For a total order the diagram collapses to a single line, since every pair is comparable and each element covers exactly one other. This is why a total order is also called a **linear order**.

![With every pair comparable there is nothing to draw side by side: the Hasse diagram of a total order collapses to one chain, which is why it is also called a linear order.|240](../../../assets/order-relations/total-order-hasse.webp)

Most posets look like neither of those. Divisibility on $\{1,2,3,4,6,8,12\}$ has levels of different widths, a pair of edges that cross, and two elements at the top with nothing above either:

![A typical poset is neither a chain nor a cube: divisibility on $\{1,2,3,4,6,8,12\}$ has levels of different widths, two maximal elements, and a crossing that is pure layout, since only height carries the order.|420](../../../assets/order-relations/divisibility-hasse.webp)

Nothing there is drawn wrongly. Only height carries meaning in a Hasse diagram, so whether an element sits left or right says nothing about the order, and a crossing is an artefact of the layout rather than a fact about the poset. This one would disappear by drawing $6$ on the right, though there are posets whose diagrams cannot be drawn without crossings at all.

## Extreme elements

Posets have two different notions of "at the top", and they coincide only when the order is total.

An element $m \in X$ is **maximal** when nothing is strictly above it, so no $x \in X$ has $m < x$. It is the **greatest** element when it is above everything, so $x \leq m$ for all $x \in X$. **Minimal** and **least** are defined the same way downwards.

The difference is what happens with incomparable elements. A maximal element is merely unbeaten, and a poset can have many of them sitting side by side, each incomparable to the others. A greatest element beats everything, which forces it to be comparable to everything, and there can be at most one. Uniqueness follows from antisymmetry: if $m$ and $m'$ were both greatest then $m \leq m'$ and $m' \leq m$, so $m = m'$.

![One top against two is the whole distinction: on the left $d$ is greatest because everything sits below it, while on the right $c$ and $d$ are each maximal, unbeaten but incomparable, so neither is greatest.|560](../../../assets/order-relations/maximal-versus-greatest.webp)

On the left $d$ is greatest, since everything lies below it. On the right $c$ and $d$ are both maximal, since nothing sits above either, and neither is greatest, since neither sits above the other. The divisibility diagram above is the same situation with $8$ and $12$ at the top.

:::example
In the Hasse diagram of $\mathcal{P}(\{1,2,3\})$ above, $\{1,2,3\}$ is greatest and $\emptyset$ is least, since containment relates them to everything.

Now delete the top element and keep the rest. The three pairs $\{1,2\}$, $\{1,3\}$ and $\{2,3\}$ are each maximal, because nothing left is strictly above them, and none of them is greatest, because no pair contains another. So this poset has three maximal elements and no greatest element.

In a total order the distinction disappears. Nothing can be unbeaten without also being comparable to everything, so maximal and greatest mean the same thing.
:::

For a set of numbers, the greatest and least elements are exactly the maximum and minimum, and the closely related notions of least upper bound and greatest lower bound, which exist in many cases where a maximum does not, are on [[supremum-and-infimum]].

A total order in which **every** non-empty subset has a least element is a **well-order**. The natural numbers are the standard example, and that property is what makes [[mathematical-induction]] work. The reals under $\leq$ are totally ordered and not well-ordered, since the open interval $(0,1)$ has no least element.

## Ordering the real numbers

The relation $\leq$ on $\mathbb{R}$ is the motivating example, and it is a total order:

$$
\begin{align*}
\text{Reflexivity:} \quad & a \leq a \text{ for all } a \in \mathbb{R} \\
\text{Transitivity:} \quad & a \leq b \text{ and } b \leq c \implies a \leq c \\
\text{Antisymmetry:} \quad & a \leq b \text{ and } b \leq a \implies a = b \\
\text{Totality:} \quad & a \leq b \text{ or } b \leq a \text{ for all } a, b \in \mathbb{R}
\end{align*}
$$

The rationals $\mathbb{Q}$ satisfy exactly these four conditions too, so at this level of description the two are indistinguishable as ordered sets. Everything that separates them lives outside order theory: how the order interacts with addition and multiplication, the completeness property that $\mathbb{Q}$ fails, and the consequences drawn from the two together, including the Archimedean property, the existence of square roots and Young's inequality. All of that is on [[real-numbers]].
