---
title: Equivalence Relations
type: concept
created: 2026-08-10
updated: 2026-08-10
tags: [math, theory]
status: draft
sources: ["src:9e32e6d5b1"]
---

# Equivalence Relations

Equality is the strictest way two things can be alike, and most of the time it is stricter than needed. Two fractions written differently are the same number, two integers leaving the same remainder behave identically under modular arithmetic, and two documents with the same word counts are interchangeable to a bag-of-words model. An **equivalence relation** captures "alike in the way that matters here", and it turns out that three of the properties on [[relations]] are exactly what is needed.

A relation $R$ on a set $A$ is an equivalence relation when it is reflexive, symmetric and transitive. When the relation is clear from context it is written $a \equiv b$ or $a \sim b$ instead of $aRb$, and $a \equiv_R b$ or $a \sim_R b$ when it is not:

- $\forall a \in A,\ a \equiv_R a$ (reflexive),
- $\forall a,b \in A,\ a \equiv_R b \implies b \equiv_R a$ (symmetric),
- $\forall a,b,c \in A,\ a \equiv_R b \land b \equiv_R c \implies a \equiv_R c$ (transitive).

Each condition matches an expectation that the word "equivalent" carries in ordinary use:

- anything is equivalent to itself (reflexive),
- if one thing is equivalent to another, that other is equivalent to the first (symmetric),
- if one thing is equivalent to a second and the second to a third, the first is equivalent to the third (transitive).

Dropping any one of the three breaks the analogy, and the properties are independent, so none of them follows from the other two.

:::example
On $A = \{1,2,3\}$, the relation

$$
R = \{(1,1), (2,2), (3,3), (2,3), (3,2)\}
$$

is an equivalence relation.

- Reflexive, since $(1,1), (2,2), (3,3) \in R$.
- Symmetric, since $(2,3)$ and $(3,2)$ are both present, and no other off-diagonal pair is in $R$ at all.
- Transitive, since the only chains available are $2 \to 3 \to 2$ and $3 \to 2 \to 3$, whose short cuts $(2,2)$ and $(3,3)$ are present.

Note that $(1,2)$ and $(2,1)$ are both absent, and symmetry is satisfied by that: the condition only demands a reverse pair when the forward pair exists.
:::

## Equivalence classes

Given an equivalence relation $R$ on $A$, the **equivalence class** of an element $a$ is the set of everything equivalent to it, written $[a]$ when the relation is clear and $[a]_R$ when it is not:

$$
[a]_R = \{b \in A \mid a \equiv_R b\}
$$

Reflexivity guarantees $a \in [a]_R$, so no class is empty and every element belongs to at least one. What makes classes useful is that every element belongs to exactly **one**: for any $a, b \in A$,

- if $a \equiv_R b$ then $[a]_R = [b]_R$,
- if $a \not\equiv_R b$ then $[a]_R \cap [b]_R = \emptyset$.

Two classes are therefore either identical or disjoint, and never partially overlapping. That is precisely the definition of a partition on [[sets]], so an equivalence relation cuts $A$ into non-overlapping blocks that use it up.

Drawn in the two representations from [[relations]], that cutting is the whole shape of the thing. The digraph falls apart into separate clusters, each of them complete, and the matrix becomes block diagonal.

![A five-element relation shown as a matrix beside its digraph. The matrix is block diagonal, with a three by three block of ones for 1, 2, 3 and a two by two block for 4, 5. The digraph is two separate clusters, each outlined and labeled with its class, carrying a loop at every node and a two-way arrow between every pair.|800](../../../assets/equivalence-relations/equivalence-blocks.webp)

Each property is responsible for one feature of that picture. Reflexivity puts the loop on every node, symmetry makes every arrow two-way, and transitivity fills each cluster in, since any two elements joined through a third must be joined directly. Nothing then connects one cluster to another, because a single arrow across would drag the two clusters into one.

:::proof
Both statements follow from the three defining properties, with each property doing a distinct job.

**If $a \equiv_R b$ then $[a]_R = [b]_R$.** Take $x \in [a]_R$, so $a \equiv_R x$. From $a \equiv_R b$ and symmetry, $b \equiv_R a$, and transitivity applied to $b \equiv_R a$ and $a \equiv_R x$ gives $b \equiv_R x$, so $x \in [b]_R$. That shows $[a]_R \subseteq [b]_R$, and exchanging the roles of $a$ and $b$, which symmetry permits, gives the reverse inclusion. The two sets are therefore equal.

**If $a \not\equiv_R b$ then the classes are disjoint.** Suppose instead some $x$ lies in both, so $a \equiv_R x$ and $b \equiv_R x$. By symmetry $x \equiv_R b$, and by transitivity $a \equiv_R b$, contradicting the assumption. So no such $x$ exists.

Together with $a \in [a]_R$ from reflexivity, every element lies in exactly one class. $\blacksquare$
:::

The set of all classes is the **quotient set**, written $A / R$ and read "$A$ modulo $R$". Passing from $A$ to $A/R$ is the act of deliberately forgetting the distinctions the relation calls irrelevant, and it is one of the most common constructions in mathematics.

![The set A holding five elements grouped into two outlined classes, an arrow pointing right, and the quotient set A over R holding just two points, labeled with those classes.|620](../../../assets/equivalence-relations/quotient-set.webp)

What the arrow does is worth stating plainly: each block on the left becomes a single element on the right. Five things become two, and everything the relation treated as the same has been made literally identical.

:::example
For $A = \{1,2,3\}$ with the relation $R$ above, the classes are

$$
[1]_R = \{1\}
\qquad
[2]_R = \{2,3\}
\qquad
[3]_R = \{2,3\}
$$

so $[2]_R = [3]_R$, and $[1]_R$ is disjoint from it. The quotient set is $A/R = \big\{\{1\}, \{2,3\}\big\}$, which is a partition of $A$ into two blocks.

Note that $[2]_R$ and $[3]_R$ are two names for one block. A class has as many names as it has members, and picking one member to name it by is choosing a **representative**.
:::

The correspondence runs both ways. Every equivalence relation produces a partition, as just shown, and every partition produces an equivalence relation, by declaring two elements equivalent when they lie in the same block. Checking the three properties for that relation is immediate: an element shares a block with itself, sharing is mutual, and if $a$ shares with $b$ and $b$ with $c$, then all three are in the block containing $b$. Equivalence relations and partitions are two descriptions of the same thing.

## Congruence modulo n

The most important example is arithmetic with remainders. Fix an integer $n > 0$. Two integers are **congruent modulo $n$** when their difference is a multiple of $n$:

$$
a \equiv b \pmod{n} \iff n \mid (a - b)
$$

where $n \mid m$ means $n$ divides $m$. Equivalently, $a$ and $b$ leave the same remainder on division by $n$.

:::proof
This is an equivalence relation on $\mathbb{Z}$, and each property comes from a fact about divisibility.

- **Reflexive:** $a - a = 0 = n \cdot 0$, so $n \mid (a-a)$.
- **Symmetric:** if $a - b = nk$ then $b - a = n(-k)$, so a multiple of $n$ stays one when negated.
- **Transitive:** if $a - b = nk$ and $b - c = nl$, then adding gives $a - c = n(k+l)$, so a sum of multiples of $n$ is a multiple of $n$.
:::

The classes are the **residue classes**, one for each possible remainder $0, 1, \ldots, n-1$, and the quotient set is written $\mathbb{Z}/n\mathbb{Z}$. Counting through the integers walks the classes in a cycle, returning to the start every $n$ steps, which is why there are exactly $n$ of them no matter how far the integers run in either direction.

![Three points arranged in a triangle, labeled with the classes 0, 1 and 2 and each listing its members, with curved arrows cycling from one to the next labeled plus one.|520](../../../assets/equivalence-relations/congruence-mod-3.webp)

:::example
Modulo $3$, the integers split into three classes:

$$
\begin{align*}
[0] &= \{\ldots, -6, -3, 0, 3, 6, \ldots\} \\
[1] &= \{\ldots, -5, -2, 1, 4, 7, \ldots\} \\
[2] &= \{\ldots, -4, -1, 2, 5, 8, \ldots\}
\end{align*}
$$

Every integer appears in exactly one, and the three blocks together are all of $\mathbb{Z}$, as the partition result promises. Note that $[0]$, $[3]$ and $[-3]$ all name the same class.
:::

What makes this example carry weight beyond the definition is that arithmetic survives the quotient. If $a \equiv a'$ and $b \equiv b'$ modulo $n$, then

$$
a + b \equiv a' + b' \pmod n
\qquad\text{and}\qquad
ab \equiv a'b' \pmod n
$$

so addition and multiplication can be performed on classes by picking any representatives, doing the arithmetic, and taking the class of the answer. The result does not depend on which representatives were chosen. An equivalence relation compatible with the operations in this way is called a congruence, and it turns $\mathbb{Z}/n\mathbb{Z}$ into an algebraic structure in its own right, the finite rings and fields discussed on [[algebraic-structures]]. Modular arithmetic in this form is the arithmetic that public-key cryptography runs on.

The same idea appears whenever a computation deliberately collapses distinctions. A hash function sends keys to buckets, and "hashes to the same bucket" is an equivalence relation whose classes are the buckets, which is why a hash table can treat a whole class as one slot and why collisions are exactly non-equal keys landing in one class.

## Other examples

- **Logical equivalence.** The relation $p \equiv q$ on statements, from [[propositional-logic]], is an equivalence relation, and its classes group together all the ways of writing the same truth table. That is why $\lnot p \lor q$ may be substituted for $p \implies q$ anywhere.
- **Equal fractions.** On pairs of integers with non-zero second entry, declaring $(p,q) \sim (r,s)$ when $ps = qr$ is an equivalence relation, and the rational numbers of [[number-sets]] are its classes. This is what makes $\tfrac{3}{4}$ and $\tfrac{6}{8}$ the same number rather than merely equal in value.
- **Same cardinality.** Declaring two sets equivalent when a bijection exists between them is an equivalence relation, and its classes are the cardinalities. This is the definition [[countability]] is built on.
- **Same parity**, the relation on [[relations]], whose two classes are the even and odd integers, which is congruence modulo $2$.
