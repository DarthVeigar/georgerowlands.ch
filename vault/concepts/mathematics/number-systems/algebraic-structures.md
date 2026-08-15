---
title: Algebraic Structures
type: concept
created: 2026-08-10
updated: 2026-08-10
tags: [math, theory]
status: draft
sources: ["src:b6292e0de2"]
---

# Algebraic Structures

An **algebraic structure** is a non-empty set together with one or more operations on it. The set may hold numbers, [[functions]], [[matrices]], strings, or anything else, and the structure is the pair: the elements plus the rules for combining them.

The reason to name such pairs is leverage. Once a system is recognized as a group, or a ring, or a field, every theorem proved about that kind of structure applies to it immediately, and no proof has to be repeated. The named structures form a hierarchy in which each level adds one requirement to the level below, so identifying the highest level a system reaches says exactly what can be assumed about it.

## Operations

An **operation** takes zero or more inputs, called operands or arguments, and returns a well-defined output. The number of inputs is its **arity**.

Most operations of interest are **binary**, of arity 2, such as addition and multiplication. **Unary** operations of arity 1 include negation and taking a reciprocal. An operation of arity 0, a **nullary** operation, takes no input and is therefore just a constant, which is a useful way to see identity elements when writing structures down uniformly.

### Closure

An operation $*$ on a set $S$ is **closed** when combining elements of $S$ never leaves $S$:

$$
\forall a, b \in S,\ a * b \in S
$$

Closure is what makes an operation belong to the set rather than merely being performable on its elements. It is the property that fails at each step of the chain of [[number-sets]], and repairing it is what forces each extension.

:::example
Addition and multiplication are closed on $\mathbb{Z}$: adding or multiplying two integers gives an integer.

Division is not closed on $\mathbb{Z}$, since

$$
2 \div 3 = 0.\overline{6} \notin \mathbb{Z}
$$

so division is an operation that can be performed on integers without being an operation *on* the integers.
:::

### Binary and n-ary operations

A **binary operation** on $S$ is a function from ordered pairs of elements back into the same set:

$$
*: S \times S \to S
$$

Written this way, closure is not an extra condition but part of the definition, since the codomain is $S$. The domain $S \times S$ is the Cartesian product from [[sets]], which is what records that the operation takes its two arguments in a fixed order.

:::example
- Addition on the integers: $+ : \mathbb{Z} \times \mathbb{Z} \to \mathbb{Z}$.
- Multiplication on the reals: $\cdot : \mathbb{R} \times \mathbb{R} \to \mathbb{R}$.
- Composition of functions from a set $X$ to itself: $\circ : X^X \times X^X \to X^X$, writing $X^X$ for the set of all such functions.
:::

An **n-ary operation** takes $n$ inputs, and in general it need not return an element of the same set:

$$
f : S^n \to T
$$

When $T = S$ the operation is closed, and that is the case the structures below are built from.

:::example
- Unary, $n = 1$: negation on the integers, $-: \mathbb{Z} \to \mathbb{Z}$.
- Ternary, $n = 3$: the conditional expression of a programming language, taking a boolean and two values.
- Nullary, $n = 0$: a constant, such as the number $1$ regarded as an operation with no arguments.
:::

### Operations are functions

Since an operation is literally a function, the vocabulary of [[functions]] applies to it, and it is worth being clear about how the two sets of words relate, because they describe different axes of the same object.

Closure is a statement about the **codomain**. Saying the image of $*$ lands inside $S$ is saying the function may be declared with codomain $S$, which is the distinction between image and codomain made on the functions page.

Injectivity and surjectivity, applied to an operation directly, say little. Addition on $\mathbb{Z}$, seen as a function $\mathbb{Z} \times \mathbb{Z} \to \mathbb{Z}$, is surjective, since every integer is a sum, and wildly non-injective, since $1 + 3$ and $2 + 2$ collide. Almost every operation behaves this way, so the properties do not separate the structures.

What does carry information is fixing one argument. For $g \in S$, the **left translation** $\lambda_g : S \to S$ defined by $\lambda_g(a) = g * a$ is an ordinary one-argument function, and its bijectivity is exactly the question of whether $g$ can be cancelled and undone. In a group every translation is a bijection, with inverse $\lambda_{g^{-1}}$, which is why every row of a group's composition table is a rearrangement of the elements with no repeats.

So the two vocabularies are orthogonal. Commutativity, associativity and distributivity constrain how the arguments of an operation may be rearranged. Injective, surjective and bijective describe how a function distributes its outputs. The point where they meet is invertibility, which the next sections build toward.

## Properties of operations

Which structure a system belongs to is decided entirely by which of the following its operations satisfy. The first three constrain how operands may be rearranged, and the last two demand that particular elements exist.

### Commutativity

An operation is **commutative** when the order of its operands does not matter:

$$
a * b = b * a \quad \text{for all } a, b \in S
$$

:::example
Addition and multiplication are commutative:

$$
\begin{align*}
2 + 3 &= 3 + 2 = 5 \\
2 \cdot 3 &= 3 \cdot 2 = 6
\end{align*}
$$

Subtraction and division are not:

$$
\begin{align*}
2 - 3 = -1 &\neq 1 = 3 - 2 \\
2 \div 3 = 0.\overline{6} &\neq 1.5 = 3 \div 2
\end{align*}
$$

Neither is composition of functions or multiplication of [[matrices]], which is why so much of linear algebra has to keep track of which side a factor sits on.
:::

### Associativity

An operation is **associative** when the grouping of its operands does not matter:

$$
a * (b * c) = (a * b) * c \quad \text{for all } a, b, c \in S
$$

The order of the operands is unchanged here, only the bracketing. This is the property that lets brackets be dropped altogether and $a * b * c$ be written unambiguously.

:::example
Addition and multiplication are associative:

$$
\begin{align*}
2 + (3 + 4) &= (2 + 3) + 4 = 9 \\
2 \cdot (3 \cdot 4) &= (2 \cdot 3) \cdot 4 = 24
\end{align*}
$$

Subtraction and division are not:

$$
\begin{align*}
2 - (3 - 4) = 3 &\neq -5 = (2 - 3) - 4 \\
2 \div (3 \div 4) \approx 2.67 &\neq 0.1\overline{6} \approx (2 \div 3) \div 4
\end{align*}
$$
:::

### Distributivity

Distributivity relates two operations rather than constraining one. An operation $*$ is **distributive** over an operation $+$ when it can be pushed inside from either side:

$$
a * (b + c) = (a * b) + (a * c)
\qquad\qquad
(b + c) * a = (b * a) + (c * a)
$$

Picture it as copying the outer operand onto each operand of the inner operation.

When only the first identity holds the operation is **left distributive**, and when only the second holds it is **right distributive**. The distinction is empty for a commutative operation and matters as soon as one is not, which is why ring axioms state both halves.

:::example
Multiplication distributes over addition:

$$
2 \cdot (3 + 4) = (2 \cdot 3) + (2 \cdot 4) = 14
$$

Division does not distribute over addition:

$$
2 \div (3 + 4) = \tfrac{2}{7}
\qquad\text{while}\qquad
(2 \div 3) + (2 \div 4) = \tfrac{7}{6}
$$
:::

### Identity elements

An **identity element** for $*$ is an element $e \in S$ that leaves every other element unchanged:

$$
e * a = a * e = a \quad \text{for all } a \in S
$$

Unlike the previous properties, this one asserts that a particular element exists, so it is a condition on the pair $(S, *)$ and not on the operation's shape alone. Whether an identity exists can depend on the set: addition on $\mathbb{N}$ has the identity $0$ if $0$ is included in $\mathbb{N}$ and none if it is not.

An identity is unique when it exists. If $e$ and $e'$ were both identities then $e = e * e' = e'$, evaluating the same product two ways.

:::example
- $0$ is the identity for addition, since $a + 0 = a$.
- $1$ is the identity for multiplication, since $a \cdot 1 = a$.
- The identity matrix $\mathbf{I}$ is the identity for matrix multiplication.
- The empty string is the identity for string concatenation.
- The identity function is the identity for function composition.
:::

### Inverse elements

Given an identity $e$, an element $a$ has an **inverse** $a^{-1}$ when combining the two returns the identity:

$$
a * a^{-1} = a^{-1} * a = e
$$

An inverse undoes what an element does, and demanding that every element have one is the single most consequential requirement in this subject, because it is what makes equations solvable. From $a * x = b$, applying $a^{-1}$ on the left gives $x = a^{-1} * b$, and without inverses no such step exists.

When the operation is associative, inverses are also unique, by the same argument used for the additive inverse on [[real-numbers]]: if $b$ and $c$ are both inverses of $a$, then

$$
b = b * e = b * (a * c) = (b * a) * c = e * c = c
$$

:::example
- Under addition on $\mathbb{Z}$, the inverse of $a$ is $-a$, and every integer has one.
- Under multiplication on $\mathbb{R}$, the inverse of $a$ is $\tfrac{1}{a}$, and every real except $0$ has one. Zero is the permanent exception, since $0 \cdot x = 0$ can never equal $1$.
- Under multiplication on $\mathbb{Z}$, only $1$ and $-1$ have inverses, since $\tfrac{1}{a}$ is otherwise not an integer.
- Under matrix multiplication, only the invertible matrices have one, as [[matrix-inverse]] describes.
:::

This is where having an inverse element and being a bijective function turn out to be the same statement. Take $X^X$, the functions from a set to itself, with composition as the operation and the identity function as $e$. An element $f$ of this structure has an inverse exactly when there is a $g$ with $f \circ g = g \circ f = \mathrm{id}$, which is precisely the definition of $f$ being a bijection with inverse function $g$. So the invertible elements of the composition structure are the bijections, and the two vocabularies name one thing.

## The hierarchy of structures

Each structure below is the previous one plus one axiom. Reading down the list is watching a set become progressively better behaved, and the point at which a given system stops is what it can be assumed to satisfy.

### Magma

A **magma** is a set with a closed binary operation, and nothing more is required. It is the weakest structure worth naming, and it is mostly useful as a starting point.

Subtraction on $\mathbb{Z}$ is a magma: closed, and neither associative nor commutative, with no identity that works on both sides.

### Semigroup

A **semigroup**, sometimes called a half-group, is an associative magma. Associativity alone buys unambiguous expressions, so a product of many elements can be written without brackets and evaluated in any grouping, which is what makes parallel and incremental evaluation possible.

A semigroup that is also commutative is a **commutative semigroup**, or an abelian semigroup, after Niels Henrik Abel. The word abelian attaches to commutativity throughout algebra.

The positive integers under addition form a semigroup, with no identity available since $0$ is excluded.

### Monoid

A **monoid** is a semigroup with an identity element, so it sits between semigroups and groups: everything a group requires except inverses.

Monoids are the structure computing runs on. Strings under concatenation form a monoid with the empty string as identity, which is the free monoid at the base of [[formal-languages]]. Functions from a set to itself form a monoid under composition, as above. Lists under concatenation, matrices under multiplication, and booleans under conjunction are all monoids. The pattern that makes them worth naming is that an associative operation with an identity is exactly what a fold or reduce needs: the identity gives the starting value for an empty input, and associativity means the work can be split across chunks and combined afterwards in any order.

The natural numbers under addition form a monoid, with identity $0$ and no inverses, since $-a$ leaves the set.

### Group

A **group** is a monoid in which every element has an inverse. Its four axioms are sometimes remembered as CAIN: **c**losure, **a**ssociativity, **i**dentity, i**n**verse.

This is the level at which equations become solvable, and groups are consequently the most studied structure in algebra. A group that is also commutative is an **abelian group**.

:::example
- $(\mathbb{Z}, +)$ is an abelian group: closed, associative, identity $0$, inverse $-a$, and commutative.
- $(\mathbb{R} \setminus \{0\}, \cdot)$ is an abelian group. Zero has to be removed, since it is the one element with no multiplicative inverse.
- The invertible $n \times n$ matrices under multiplication form a group that is **not** abelian, since matrix multiplication does not commute.
- The bijections from a set to itself form a group under composition, by the invertibility argument above. This is the symmetric group, and for a finite set its elements are the permutations.
- $(\mathbb{N}, +)$ is not a group, having no inverses.
:::

A **cyclic group** is one generated by a single element $g$, meaning every element is $g$ combined with itself some number of times. The integers under addition are cyclic, generated by $1$, and so is $\mathbb{Z}/n\mathbb{Z}$ under addition, generated by the class of $1$. Whether a finite group is cyclic can be read off its composition table by checking whether the powers of some single element exhaust the group.

### Semiring

Everything above carried one operation. A **semiring** is the first structure with two, written $+$ and $\cdot$, requiring:

- a commutative monoid under $+$, with identity $0$,
- a monoid under $\cdot$, with identity $1$,
- multiplication distributing over addition on both sides,
- $0$ annihilating, so $0 \cdot a = a \cdot 0 = 0$.

What is missing compared to a ring is **additive inverses**: there is no subtraction. That absence is a feature rather than a defect, because it lets the structure cover operations for which subtraction makes no sense.

:::example
- $(\mathbb{N}, +, \cdot)$ is a semiring and not a ring, since $-3$ is not a natural number.
- The **Boolean semiring** $(\{0,1\}, \lor, \land)$ takes disjunction as addition and conjunction as multiplication. It is a semiring and not a ring because $1 \lor x = 1$ for every $x$, so $1$ has no additive inverse.
- The **probability semiring** $(\mathbb{R}_{\geq 0}, +, \cdot)$ is the one weighted models usually run in.
- The **tropical semiring** $(\mathbb{R} \cup \{\infty\}, \min, +)$ takes minimum as addition, with identity $\infty$, and ordinary addition as multiplication, with identity $0$. Distributivity here reads $\min(a,b) + c = \min(a+c, b+c)$, which is true.
:::

The tropical example is why the structure is worth naming rather than being a curiosity. The weighted extensions of [[finite-automata]] and [[context-free-languages]] combine the weight along a path by multiplying and combine competing paths by adding, and neither step ever needs to subtract. Stating the machinery over an arbitrary semiring means one construction covers several algorithms at once: in the probability semiring the stringsum is a probability, and in the tropical semiring the same computation returns the cheapest path, which is the Viterbi and shortest-path calculation.

:::warning
The word semiring is overloaded. In measure theory a **semiring of sets** is a collection of sets closed under intersection whose differences break into finitely many members, which is the sense used on [[probability-spaces]]. It is a condition on a family of sets rather than a pair of operations, and the two notions are unrelated beyond the name.
:::

### Ring

A **ring** is a semiring whose addition has inverses, so subtraction becomes available. The requirements are:

- an abelian group under $+$, giving $0$ and negatives,
- a monoid under $\cdot$, so multiplication is closed, associative and has a $1$,
- multiplication distributes over addition on both sides.

Addition is therefore fully invertible while multiplication is not, which is exactly the asymmetry of the integers, the motivating example.

:::warning
Conventions differ on whether a ring must have a multiplicative identity. Most modern texts require it and call a structure without one a rng or a non-unital ring, while older texts require only a semigroup under multiplication and say "ring with unity" when they want the identity. The convention here is that a ring has a $1$. Check which one a source uses before applying a theorem from it.
:::

A **commutative ring** is one whose multiplication also commutes. The integers $(\mathbb{Z}, +, \cdot)$ are the standard example, and polynomials with real coefficients are another. Square matrices under the usual operations form a ring that is not commutative.

### Integral domain

An **integral domain** is a commutative ring with $1 \neq 0$ and no **zero divisors**, meaning that

$$
ab = 0 \implies a = 0 \text{ or } b = 0
$$

The condition rules out two non-zero elements multiplying to nothing, which is what allows cancellation: from $ab = ac$ with $a \neq 0$ it follows that $b = c$, since $a(b-c) = 0$ forces $b - c = 0$.

The integers are an integral domain. The ring $\mathbb{Z}/6\mathbb{Z}$ is not, since $2 \cdot 3 = 6 \equiv 0$ with neither factor zero, and cancellation genuinely fails there.

### Field

A **field** is an integral domain in which every non-zero element has a multiplicative inverse. Equivalently, it is a commutative ring where both operations are as well behaved as they can be, with $(S, +)$ an abelian group and $(S \setminus \{0\}, \cdot)$ an abelian group as well.

Fields are where ordinary arithmetic works without caveats: adding, subtracting, multiplying and dividing by anything non-zero all stay inside the set. $\mathbb{Q}$, $\mathbb{R}$ and $\mathbb{C}$ are fields, while $\mathbb{Z}$ is not, having no multiplicative inverses.

A **finite field**, also called a Galois field, is a field with finitely many elements. The basic construction is $\mathbb{Z}/p\mathbb{Z}$ for a prime $p$: the residue classes of [[equivalence-relations]] under addition and multiplication modulo $p$. Primality is what makes it a field, since a composite $n = ab$ produces zero divisors and destroys the inverses. Finite fields carry much of modern cryptography and error-correcting codes, because they provide exact arithmetic with no rounding on a finite set of values.

### Vector space

A **vector space** is a set of vectors together with a field of scalars, with vector addition making it an abelian group and scalar multiplication linking the two. The field axioms are precisely what the scalars must satisfy for the vector space axioms on [[vector-spaces]] to be usable, so working over $\mathbb{R}$ or over $\mathbb{C}$ is a choice of field and every general result covers both.

Adding an inner product on top gives lengths and angles, as on [[inner-product]], and adding completeness on top of that gives a **Hilbert space**, the setting in which infinite processes over vectors are guaranteed to land somewhere in the space. The details are under [[inner-product#completeness-and-hilbert-spaces|completeness and Hilbert spaces]], and the reproducing kernel Hilbert spaces of [[kernel-methods]] are the case where the vectors are functions.

### Module

A **module** generalizes a vector space by relaxing the scalars from a field to a ring. Everything about the definition is the same, with vectors added to each other and multiplied by scalars, except that the scalars need not have multiplicative inverses.

Dropping that one requirement costs more than it looks. A vector space always has a basis and a well-defined dimension, and a general module has neither, which is why linear algebra is taught over fields.

## Summary of the hierarchy

For the one-operation structures, each row adds exactly one requirement to the row above it.

| Structure | Closed | Associative | Identity | Inverses | Commutative |
| --- | :-: | :-: | :-: | :-: | :-: |
| Magma | yes | | | | |
| Semigroup | yes | yes | | | |
| Monoid | yes | yes | yes | | |
| Group | yes | yes | yes | yes | |
| Abelian group | yes | yes | yes | yes | yes |

The two-operation structures stack on top of these. A semiring is a commutative monoid under addition plus a monoid under multiplication, joined by distributivity. A ring upgrades that additive monoid to an abelian group, and a field upgrades the multiplicative monoid to an abelian group on the non-zero elements.

## Lattices

Not every structure sits on that chain. A **lattice** is a partially ordered set in which every pair of elements has both a least upper bound, called the **join** $a \lor b$, and a greatest lower bound, called the **meet** $a \land b$. It is the idea of [[supremum-and-infimum]] demanded for every pair rather than for a set.

Read as an algebraic structure instead, a lattice is a set with two binary operations that are each commutative, associative and idempotent, and that satisfy the absorption laws

$$
a \lor (a \land b) = a
\qquad\qquad
a \land (a \lor b) = a
$$

The two descriptions are equivalent, and the order is recoverable from the operations, since $a \leq b$ exactly when $a \land b = a$. This is why lattices sit between algebra and [[order-relations]] and belong to neither.

:::example
- The power set of any set, ordered by $\subseteq$, is a lattice with join $\cup$ and meet $\cap$. The Hasse diagram of $\mathcal{P}(\{1,2,3\})$ on [[sets]] is a drawing of this lattice.
- The positive integers ordered by divisibility form a lattice with join $\mathrm{lcm}$ and meet $\gcd$.
- The real numbers under $\leq$ form a lattice with join $\max$ and meet $\min$. Being totally ordered, it is a chain rather than a branching diagram.
:::

A lattice is **distributive** when each operation distributes over the other, and **complemented** when every element $a$ has a complement $a'$ with $a \lor a' = 1$ and $a \land a' = 0$, where $1$ and $0$ are the greatest and least elements. A complemented distributive lattice is a **Boolean algebra**, and that is the precise sense in which logic is algebra: the laws named on [[propositional-logic]], including the absorption pair above, are exactly the Boolean algebra axioms applied to $\{0,1\}$ under $\lor$ and $\land$. The set operations obey them for the same reason, with $\cup$ and $\cap$ in place of the connectives.

## Homomorphisms

Structures are compared by maps that respect them. From the Greek *morphe*, meaning shape, a **homomorphism** is a structure-preserving function between two algebraic structures of the same kind. If both carry an operation $*$, a function $f: S \to T$ is a homomorphism when

$$
f(a * b) = f(a) * f(b)
$$

The equation says that combining first and mapping afterwards gives the same answer as mapping first and combining afterwards, so the operation on the left is being carried faithfully to the operation on the right. Note that the two $*$ symbols denote different operations, one in each structure.

This is exactly the condition of a linear map, where the operations are vector addition and scalar multiplication, so the [[linear-transformations]] are the homomorphisms of vector spaces. The property is worth having because it lets a hard computation be moved to an easier structure and the answer moved back. The logarithm is the standard illustration, being a homomorphism from $(\mathbb{R}^+, \cdot)$ to $(\mathbb{R}, +)$:

$$
\log(ab) = \log(a) + \log(b)
$$

which turns multiplication into addition. That is the whole content of a slide rule, and the same move underlies working with log-probabilities instead of probabilities.

Here the function properties return, and this time they carry names. A homomorphism is a **monomorphism** when it is injective, an **epimorphism** when it is surjective, and an **isomorphism** when it is bijective. One that maps a structure to itself is an **endomorphism**, and a bijective one of those is an **automorphism**. So the classification of [[functions]] and the classification of structure-preserving maps are one classification, applied to maps that happen to respect an operation.

An isomorphism has an inverse that is itself a homomorphism, so the two structures can be translated back and forth without loss. Isomorphic structures are the same structure with different labels on the elements, and proving an isomorphism exists is how two systems that look unrelated are shown to be one system seen twice.
