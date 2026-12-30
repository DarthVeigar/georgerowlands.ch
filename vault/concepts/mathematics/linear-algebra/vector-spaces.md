---
title: Vector spaces
type: concept
created: 2026-07-17
updated: 2026-12-30
tags: [linear-algebra, math, theory]
status: mature
sources: ["src:f7ff8fca5b"]
---

# Vector spaces

Vectors as lists of numbers are one example of a much wider idea. What makes $\mathbb{R}^n$ tractable is not that its elements are lists, it is that they can be added together and multiplied by numbers, and that those two operations obey a familiar arithmetic. A **vector space** is any set with exactly that much structure. Everything provable from the axioms alone then holds for all of them at once: for the [[vectors]] of $\mathbb{R}^n$, for [[matrices]], for polynomials, and for spaces of functions.

## Fields

The scalars in scalar multiplication come from a **field**: a set in which addition, subtraction, multiplication, and division (by anything but zero) are all defined and behave the way arithmetic says they should. The rationals $\mathbb{Q}$, the reals $\mathbb{R}$, and the complex numbers $\mathbb{C}$ are fields. The integers $\mathbb{Z}$ are not, since $1/2$ is no longer an integer.

The field is where the entries of a vector live and where the scalars that multiply it come from, which is precisely why scaling a vector is called scalar multiplication. We write $\mathbb{F}$ for a generic field. In this track $\mathbb{F} = \mathbb{R}$ almost always.

## The vector space axioms

A **vector space** over a field $\mathbb{F}$ is a set $V$ carrying two operations, vector addition $\mathbf{v} + \mathbf{w}$ and scalar multiplication $a\mathbf{v}$, both of which stay inside $V$. The elements of $V$ are then called vectors, whatever they actually are. The operations must satisfy the following axioms for all $\mathbf{u}, \mathbf{v}, \mathbf{w} \in V$ and all $a, b \in \mathbb{F}$, where $\mathbf{0}$ denotes the zero vector and $1$ the multiplicative identity of the field:

1. **Additive identity**: there is a $\mathbf{0} \in V$ with $\mathbf{v} + \mathbf{0} = \mathbf{v}$. Asks for an element that does nothing under addition.
2. **Additive inverse**: every $\mathbf{v}$ has a $-\mathbf{v}$ with $\mathbf{v} + (-\mathbf{v}) = \mathbf{0}$. Asks that every vector can be cancelled.
3. **Commutativity**: $\mathbf{v} + \mathbf{w} = \mathbf{w} + \mathbf{v}$. The order of a sum does not matter.
4. **Associativity**: $(\mathbf{v} + \mathbf{w}) + \mathbf{u} = \mathbf{v} + (\mathbf{w} + \mathbf{u})$. The bracketing of a sum does not matter, so long sums are unambiguous.
5. **Scalar multiplicative identity**: $1 \cdot \mathbf{v} = \mathbf{v}$. Scaling by one changes nothing.
6. **Compatibility with field multiplication**: $(ab)\mathbf{v} = a(b\mathbf{v})$. Multiplying the scalars first or scaling twice in a row comes out the same.
7. **Distributivity over vector addition**: $a(\mathbf{v} + \mathbf{w}) = a\mathbf{v} + a\mathbf{w}$.
8. **Distributivity over field addition**: $(a + b)\mathbf{v} = a\mathbf{v} + b\mathbf{v}$.

The last two axioms are what tie the operations together: scaling must behave exactly the way repeated addition would lead you to expect.

For $\mathbb{R}^n$ with its usual entrywise operations all eight hold, so $\mathbb{R}^n$ is a vector space over $\mathbb{R}$, the **real vector space**. The point of the axioms is that they can also be met by objects that look nothing like lists of numbers, as the examples below show.

Two small consequences earn their keep immediately. First, the additive inverse is unique. If $\mathbf{v}_1$ and $\mathbf{v}_2$ both cancel $\mathbf{v}$, then

$$
\mathbf{v}_1 = \mathbf{v}_1 + \mathbf{0} = \mathbf{v}_1 + (\mathbf{v} + \mathbf{v}_2) = (\mathbf{v}_1 + \mathbf{v}) + \mathbf{v}_2 = \mathbf{0} + \mathbf{v}_2 = \mathbf{v}_2,
$$

so we may speak of *the* inverse $-\mathbf{v}$.

Second, the zero vector is forced into every vector space, because scaling anything by the scalar $0$ produces it:

:::proof Zero times any vector is the zero vector
By distributivity over field addition,

$$
0\mathbf{v} = (0 + 0)\mathbf{v} = 0\mathbf{v} + 0\mathbf{v} .
$$

Adding the additive inverse $-(0\mathbf{v})$ to both sides leaves $\mathbf{0} = 0\mathbf{v}$.
:::

So a vector space is never empty: it always contains at least $\mathbf{0}$.

A deeper consequence of closure is that a vector space contains every **linear combination** of its vectors, meaning every expression of the form $a_1\mathbf{v}_1 + \cdots + a_k\mathbf{v}_k$.

:::proof A vector space is closed under linear combinations
Let $\mathbf{v}_1, \dots, \mathbf{v}_k \in V$ and $a_1, \dots, a_k \in \mathbb{F}$. We show $\mathbf{w} = a_1\mathbf{v}_1 + \cdots + a_k\mathbf{v}_k$ lies in $V$ by induction on $k$. The base case $k = 1$ is closure under scalar multiplication. Assume the claim for $k$ vectors, and split a combination of $k + 1$ vectors as

$$
\mathbf{w} = \mathbf{u} + a_{k+1}\mathbf{v}_{k+1}, \qquad \mathbf{u} = a_1\mathbf{v}_1 + \cdots + a_k\mathbf{v}_k .
$$

Then $\mathbf{u} \in V$ by the induction hypothesis, $a_{k+1}\mathbf{v}_{k+1} \in V$ by closure under scalar multiplication, and their sum is in $V$ by closure under addition.
:::

You can never leave a vector space by adding and scaling its own vectors. That one fact powers most of what follows.

:::note The abstract-algebra formulation
The first four axioms say that $V$ is an abelian group under addition, and the remaining ones say that scalar multiplication is a compatible action of the field on that group. More concisely still, a vector space is a module over a field. Nothing in this track needs the extra vocabulary, but the names are worth recognizing when they come up elsewhere.
:::

## Examples of vector spaces

The real vector space $\mathbb{R}^n$ is the motivating case. Here are three others, each used later in the track.

:::example Polynomials of degree at most n
Let $P_n$ be the set of real polynomials of degree at most $n$,

$$
P_n = \{\, a_0 + a_1 x + a_2 x^2 + \cdots + a_n x^n \mid a_0, \dots, a_n \in \mathbb{R} \,\},
$$

with the usual pointwise operations, $(p + q)(x) = p(x) + q(x)$ and $(ap)(x) = a\,p(x)$ for $p, q \in P_n$ and $a \in \mathbb{R}$. The sum of two polynomials of degree at most $n$ still has degree at most $n$, as does any scalar multiple, so the operations stay inside $P_n$. The zero polynomial plays the role of $\mathbf{0}$, and every other axiom is inherited from the arithmetic of $\mathbb{R}$. Hence $P_n$ is a vector space over $\mathbb{R}$. Note what the axioms did here: the "vectors" are polynomials, and nothing about them needs to look like an arrow or a list.
:::

:::example Matrices
The set $\mathbb{R}^{m \times n}$ of real $m \times n$ matrices is a vector space under entrywise addition and scalar multiplication, $(\mathbf{A} + \mathbf{B})_{ij} = a_{ij} + b_{ij}$ and $(c\mathbf{A})_{ij} = c\,a_{ij}$, where $a_{ij}$ is the entry of $\mathbf{A}$ in row $i$, column $j$. The zero matrix is the zero vector of this space, and every axiom holds entry by entry, inherited from $\mathbb{R}$. Nothing is new here: stacking the $mn$ entries into one long column identifies this space with $\mathbb{R}^{mn}$. The two differ only in how the entries are arranged, not in their algebraic structure, and the two-dimensional arrangement is kept because it carries meaning.
:::

:::example Spaces of functions
Let $C[a,b]$ be the set of continuous functions $f: [a,b] \to \mathbb{R}$, again with pointwise operations, $(f + g)(x) = f(x) + g(x)$ and $(cf)(x) = c\,f(x)$. Sums and scalar multiples of continuous functions are continuous, so the set is closed under both operations, and the axioms hold pointwise because they hold in $\mathbb{R}$, with the zero function as $\mathbf{0}$. Hence $C[a,b]$ is a vector space. The same argument works for $C^k[a,b]$, the $k$-times continuously differentiable functions, since differentiability is preserved by addition and scaling. Unlike the previous examples these spaces have no finite basis: they are infinite-dimensional, a distinction that becomes precise once dimension is defined below. Infinite dimension also raises a question finite spaces never face, whether the limit of an infinite sequence of vectors stays in the space, which needs a notion of distance and is taken up under [[inner-product#completeness-and-hilbert-spaces|completeness]].
:::

## Subspaces

Inside a vector space, the subsets that matter are the ones that are vector spaces in their own right. A **subspace** of a vector space $V$ is a subset $S \subseteq V$ that is itself a vector space under the same two operations. Checking all eight axioms is unnecessary, since most are inherited from $V$. Everything reduces to a single closure test: a nonempty subset $S$ is a subspace exactly when

$$
\mathbf{u}, \mathbf{w} \in S \ \text{and}\ a, b \in \mathbb{F} \quad\Longrightarrow\quad a\mathbf{u} + b\mathbf{w} \in S .
$$

Every subspace contains $\mathbf{0}$, since $\mathbf{0} = 0\mathbf{v}$ for any $\mathbf{v} \in S$. That is the fastest way to rule a subset out: a set missing the origin is never a subspace.

The containing space $V$ is called the **ambient space** (or parent space) of $S$. For a line through the origin in the plane the ambient space is $\mathbb{R}^2$. For polynomials of degree at most $n$ it is $P_n$. A subspace may also be the whole ambient space.

:::example Lines and planes through the origin
Take a vector $\mathbf{v}$ in the plane and collect all of its multiples: an infinite line through the origin. Adding two points on the line or scaling one of them keeps you on the line, so the line is a one-dimensional subspace of the ambient $\mathbb{R}^2$. A second vector $\mathbf{w}$, not a multiple of $\mathbf{v}$, gives a second line, and the sums $a\mathbf{v} + b\mathbf{w}$ now fill the whole plane, a two-dimensional subspace of $\mathbb{R}^2$, namely all of it. In $\mathbb{R}^3$ the same two vectors span only a plane through the origin, a two-dimensional subspace sitting inside the three-dimensional ambient space.

![Left, two vectors span a plane through the origin, a two-dimensional subspace inside three-dimensional space. Right, all multiples of a single vector form a line through the origin, a one-dimensional subspace.|620](../../../assets/vector-spaces/vector-subspace.png)

Subspaces always pass through the origin, because they must contain $\mathbf{0}$. A line or plane shifted off the origin is not one.
:::

There is also a **zero-dimensional subspace**: $\{\mathbf{0}\}$ on its own. Scaling or adding the zero vector never produces anything else, so the closure test passes trivially, and this is the only subspace consisting of a single point. Subspaces of every dimension from $0$ to $n$ exist inside an $n$-dimensional space, but there are typically infinitely many of them: every line through the origin in $\mathbb{R}^2$ is its own one-dimensional subspace.

## Operations on subspaces

Let $U$ and $W$ be subspaces of a common ambient space $V$ over $\mathbb{F}$. Which set operations produce new subspaces?

Intersection always works: $U \cap W$ is a subspace.

:::proof The intersection of two subspaces is a subspace
$U \cap W$ contains $\mathbf{0}$, since both $U$ and $W$ do. If $\mathbf{u}, \mathbf{w} \in U \cap W$ and $a, b \in \mathbb{F}$, then $a\mathbf{u} + b\mathbf{w} \in U$ because $U$ is a subspace, and likewise $a\mathbf{u} + b\mathbf{w} \in W$. So the combination lies in $U \cap W$.
:::

Union almost never works: $U \cup W$ fails the closure test as soon as each subspace has a vector the other lacks.

:::proof The union of two subspaces is generally not a subspace
In $\mathbb{R}^2$ take the two coordinate axes, $U = \mathrm{span}\{(1,0)\}$ and $W = \mathrm{span}\{(0,1)\}$. Both $(1,0)$ and $(0,1)$ lie in $U \cup W$, but their sum $(1,1)$ lies on neither axis, so it is not in $U \cup W$. The union is not closed under addition.
:::

Set difference never works: $U \setminus W$ excludes $\mathbf{0}$, because the zero vector lies in $W$ and is removed, and every subspace must contain $\mathbf{0}$.

Sum always works. The **sum** of two subspaces is the set of all pairwise sums,

$$
U + W = \{\, \mathbf{u} + \mathbf{w} \mid \mathbf{u} \in U,\ \mathbf{w} \in W \,\} .
$$

:::proof The sum of two subspaces is a subspace
$\mathbf{0} = \mathbf{0} + \mathbf{0} \in U + W$. If $\mathbf{a} = \mathbf{u}_1 + \mathbf{w}_1$ and $\mathbf{b} = \mathbf{u}_2 + \mathbf{w}_2$ with $\mathbf{u}_1, \mathbf{u}_2 \in U$ and $\mathbf{w}_1, \mathbf{w}_2 \in W$, and $c, d \in \mathbb{F}$, then

$$
c\mathbf{a} + d\mathbf{b} = (c\mathbf{u}_1 + d\mathbf{u}_2) + (c\mathbf{w}_1 + d\mathbf{w}_2),
$$

where the first bracket lies in $U$ and the second in $W$ by the closure of each subspace. So $c\mathbf{a} + d\mathbf{b} \in U + W$.
:::

The sum is the smallest subspace containing both $U$ and $W$. When $U \cap W = \{\mathbf{0}\}$ it is called the **direct sum**, written $U \oplus W$, and then every element decomposes uniquely: if $\mathbf{u}_1 + \mathbf{w}_1 = \mathbf{u}_2 + \mathbf{w}_2$ then $\mathbf{u}_1 - \mathbf{u}_2 = \mathbf{w}_2 - \mathbf{w}_1$ lies in both $U$ and $W$, so it is $\mathbf{0}$.

## Span

The **span** of a set of vectors is everything they can build: the set of all their linear combinations,

$$
\mathrm{span}\{\mathbf{v}_1, \mathbf{v}_2, \dots, \mathbf{v}_k\} = \{\, a_1\mathbf{v}_1 + a_2\mathbf{v}_2 + \cdots + a_k\mathbf{v}_k \mid a_1, \dots, a_k \in \mathbb{F} \,\} .
$$

[[vectors]] met this for concrete columns of numbers. The definition here is the same idea over any vector space. Since a subspace is closed under linear combinations, it contains the span of any set inside it, and the span itself passes the closure test: the span of any set is a subspace, in fact the smallest subspace containing the set. This is why one says a subspace is *spanned by* a set of vectors.

![The span of one vector is a line through the origin. Two independent vectors span a plane. Three independent vectors in three-dimensional space span the whole space.|760](../../../assets/vector-spaces/vector-spans.png)

A vector that is already a combination of the others adds nothing to the span.

:::proof Adding a dependent vector does not change the span
Let $S = \{\mathbf{v}_1, \dots, \mathbf{v}_k\}$ and let $\mathbf{w} = a_1\mathbf{v}_1 + \cdots + a_k\mathbf{v}_k$ lie in $\mathrm{span}(S)$. Set $T = S \cup \{\mathbf{w}\}$. Then $\mathrm{span}(S) \subseteq \mathrm{span}(T)$, since any combination of $S$ is a combination of $T$ with coefficient $0$ on $\mathbf{w}$. Conversely, any combination of $T$ rewrites as one of $S$ alone,

$$
b_1\mathbf{v}_1 + \cdots + b_k\mathbf{v}_k + c\mathbf{w} = (b_1 + c a_1)\mathbf{v}_1 + \cdots + (b_k + c a_k)\mathbf{v}_k,
$$

so $\mathrm{span}(T) \subseteq \mathrm{span}(S)$. The two spans are equal.
:::

:::example Spans in two and three dimensions
- $\mathrm{span}\{\mathbf{0}\} = \{\mathbf{0}\}$, the zero-dimensional subspace. This is also the span of the empty set: the only combination of nothing is the empty sum, which is $\mathbf{0}$ by convention.
- $\mathrm{span}\{(1,0),\ (0,1)\} = \mathbb{R}^2$: the two standard directions combine into any point of the plane.
- $\mathrm{span}\{(1,1,1),\ (1,0,0),\ (2,2,2)\}$ is a plane inside $\mathbb{R}^3$, not all of it. The third vector is twice the first, so it contributes no new direction, and $(0,1,0)$ for example is unreachable: every combination $a(1,1,1) + b(1,0,0) = (a + b,\ a,\ a)$ has equal second and third entries.
:::

:::example A span of polynomials
In $P_3$ take $p(x) = x^3 + x$, $q(x) = x^2 + 1$, and $r(x) = x^2 + x + 1$. What does their span look like? Subtracting gives $r(x) - q(x) = x$, and then $p(x) - x = x^3$, so the span contains $x^3$, $x$, and $x^2 + 1$. Every combination has the form

$$
a\,x^3 + b\,(x^2 + 1) + c\,x = a x^3 + b x^2 + c x + b,
$$

a cubic whose $x^2$ coefficient always equals its constant term. The span is exactly that three-dimensional family inside the four-dimensional $P_3$. The monomial $x^2$ itself, for instance, is not in it.
:::

## Linear independence

A set of vectors $\mathbf{v}_1, \dots, \mathbf{v}_k$ in a vector space is **linearly independent** when the only combination of them giving the zero vector is the trivial one:

$$
a_1\mathbf{v}_1 + \cdots + a_k\mathbf{v}_k = \mathbf{0} \quad\Longrightarrow\quad a_1 = \cdots = a_k = 0 .
$$

Otherwise the set is **linearly dependent**, and some vector in it is a combination of the others.

The real payoff of independence is that representations become unique, which is what will make coordinates well-defined below.

:::proof Linear independence means unique representations
Suppose $\sum_i a_i \mathbf{v}_i = \sum_i b_i \mathbf{v}_i$. Then $\sum_i (a_i - b_i)\mathbf{v}_i = \mathbf{0}$, and independence forces $a_i - b_i = 0$ for every $i$, so the two representations coincide. Conversely, if representations are unique, then $\sum_i a_i \mathbf{v}_i = \mathbf{0} = \sum_i 0\,\mathbf{v}_i$ forces every $a_i = 0$, which is independence.
:::

Two readings of one condition: an independent set carries no redundancy, and it addresses its span unambiguously. Both are used constantly below.

## Basis

A **basis** of a space (or subspace) is a set of vectors that is linearly independent and spans it. Spanning says the basis reaches everything. Independence says it wastes nothing, and by the uniqueness result above every vector of the space is then *uniquely* a combination of the basis vectors. That is what makes a basis a usable addressing scheme.

The standard example is the **standard basis** of $\mathbb{R}^n$: the vectors $\mathbf{e}_1, \dots, \mathbf{e}_n$, where $\mathbf{e}_i$ has a $1$ in position $i$ and $0$ elsewhere,

$$
S = \left\{ \begin{bmatrix} 1 \\ 0 \\ \vdots \\ 0 \end{bmatrix},\ \begin{bmatrix} 0 \\ 1 \\ \vdots \\ 0 \end{bmatrix},\ \dots,\ \begin{bmatrix} 0 \\ 0 \\ \vdots \\ 1 \end{bmatrix} \right\} .
$$

A space has many different bases, not just the standard one.

:::example Three bases of the plane
Each of

$$
B_1 = \left\{ \begin{bmatrix} 1 \\ 1 \end{bmatrix}, \begin{bmatrix} 0 \\ 1 \end{bmatrix} \right\}, \qquad
B_2 = \left\{ \begin{bmatrix} 2 \\ 0 \end{bmatrix}, \begin{bmatrix} 0 \\ 2 \end{bmatrix} \right\}, \qquad
B_3 = \left\{ \begin{bmatrix} 1 \\ 1 \end{bmatrix}, \begin{bmatrix} 0 \\ 2 \end{bmatrix} \right\}
$$

is a basis of $\mathbb{R}^2$: each pair is independent, and each spans the plane. The general reason that two independent vectors in a two-dimensional space always span it follows from the exchange lemma below.
:::

All bases of a space turn out to have the same number of vectors. That number is the **dimension** of the space, written $\dim V$. The claim that this number is well-defined needs proof, and the Steinitz exchange lemma at the end of the page supplies it.

:::example The standard basis of polynomials
$\{1, x, x^2, \dots, x^n\}$ is independent and spans $P_n$, so $\dim P_n = n + 1$: the polynomials of degree at most $n$ are a copy of $\mathbb{R}^{n+1}$, one coordinate per coefficient.
:::

:::example The standard basis of matrices
For $\mathbb{R}^{m \times n}$ the standard basis consists of the matrices $\mathbf{E}_{ij}$ with a $1$ in position $(i,j)$ and zeros elsewhere. There are $mn$ of them, so $\dim \mathbb{R}^{m \times n} = mn$, matching the identification with $\mathbb{R}^{mn}$. For example, in $\mathbb{R}^{2 \times 3}$,

$$
\begin{bmatrix} 1 & 2 & 3 \\ 4 & 5 & 6 \end{bmatrix} = 1\,\mathbf{E}_{11} + 2\,\mathbf{E}_{12} + 3\,\mathbf{E}_{13} + 4\,\mathbf{E}_{21} + 5\,\mathbf{E}_{22} + 6\,\mathbf{E}_{23} .
$$
:::

### Orthogonal and orthonormal bases

When the space carries an [[inner-product|inner product]], some bases are better than others. A basis is **orthogonal** when its vectors are pairwise orthogonal, $\mathbf{v}_i^\top \mathbf{v}_j = 0$ for $i \neq j$, and **orthonormal** when additionally every basis vector has unit length, $\mathbf{v}_i^\top \mathbf{v}_i = 1$. The standard basis of $\mathbb{R}^n$ is orthonormal. Such bases make coordinates cheap to compute, since each coefficient falls out of a single inner product.

## Coordinate vectors

Once a basis $B = \{\mathbf{v}_1, \dots, \mathbf{v}_n\}$ is fixed, every vector $\mathbf{v}$ is a unique combination $\mathbf{v} = a_1\mathbf{v}_1 + \cdots + a_n\mathbf{v}_n$, and the coefficients form the **coordinate vector** of $\mathbf{v}$ relative to $B$:

$$
[\mathbf{v}]_B = \begin{bmatrix} a_1 \\ a_2 \\ \vdots \\ a_n \end{bmatrix} .
$$

The vector itself does not change with the basis, only its description does. Relative to the standard basis of $\mathbb{R}^n$ the coordinates are just the components, which is why components and coordinates are usually treated as one thing. The well-definedness of coordinates is exactly the uniqueness of representations proved above.

![The same vector written in two bases. Left, in the standard basis the coordinates are the usual components. Right, in a rotated basis the same arrow receives different coordinates, measured along the new basis vectors.|680](../../../assets/vector-spaces/vector-space-coordinates.png)

:::example One vector, two coordinate vectors
Take $\mathbf{p} = (2, 3)$ in $\mathbb{R}^2$. Relative to the standard basis $S = \{(1,0),\ (0,1)\}$,

$$
\mathbf{p} = 2\begin{bmatrix} 1 \\ 0 \end{bmatrix} + 3\begin{bmatrix} 0 \\ 1 \end{bmatrix}, \qquad
[\mathbf{p}]_S = \begin{bmatrix} 2 \\ 3 \end{bmatrix} .
$$

Relative to the basis $B = \{(1,1),\ (0,2)\}$ the same arrow reads

$$
\mathbf{p} = 2\begin{bmatrix} 1 \\ 1 \end{bmatrix} + \frac{1}{2}\begin{bmatrix} 0 \\ 2 \end{bmatrix}, \qquad
[\mathbf{p}]_B = \begin{bmatrix} 2 \\ \tfrac{1}{2} \end{bmatrix} .
$$
:::

## The Steinitz exchange lemma

Why should every basis have the same size? The **Steinitz exchange lemma** is the result that makes dimension well-defined. It says that independent vectors can be swapped into any spanning set, one for one.

:::theorem Steinitz exchange lemma
Let $V$ be a vector space, let $F = \{\mathbf{f}_1, \dots, \mathbf{f}_k\}$ be linearly independent, and let $G = \{\mathbf{g}_1, \dots, \mathbf{g}_n\}$ span $V$. Then:

1. **Size**: $k \le n$, so no independent set is larger than a spanning set.
2. **Exchange**: there is a subset $E \subseteq G$ of size $k$ such that $F \cup (G \setminus E)$ still spans $V$, so the $k$ independent vectors can be exchanged for $k$ of the spanning vectors without losing the span.
:::

The rough intuition is that the vectors swapped out of $G$ are ones whose directions the $\mathbf{f}_i$ already cover. That picture is only a heuristic. The proof is the real thing.

:::proof Proof of the Steinitz exchange lemma
We show by induction on $j = 0, 1, \dots, k$ that $\mathbf{f}_1, \dots, \mathbf{f}_j$ can be exchanged for $j$ vectors of $G$ while preserving the span. The base case $j = 0$ is trivial. Suppose the claim holds for $j - 1$: after renumbering the remaining $\mathbf{g}$'s, the set

$$
S = \{\mathbf{f}_1, \dots, \mathbf{f}_{j-1}, \mathbf{g}_j, \dots, \mathbf{g}_n\}
$$

spans $V$. Since $S$ spans, $\mathbf{f}_j$ can be written as

$$
\mathbf{f}_j = \sum_{i=1}^{j-1} a_i \mathbf{f}_i + \sum_{i=j}^{n} b_i \mathbf{g}_i .
$$

Not every $b_i$ can be zero, since that would put $\mathbf{f}_j$ in the span of $\mathbf{f}_1, \dots, \mathbf{f}_{j-1}$, contradicting the independence of $F$. Renumber so that $b_j \neq 0$ and solve for $\mathbf{g}_j$:

$$
\mathbf{g}_j = \frac{1}{b_j}\mathbf{f}_j - \sum_{i=1}^{j-1} \frac{a_i}{b_j} \mathbf{f}_i - \sum_{i=j+1}^{n} \frac{b_i}{b_j} \mathbf{g}_i .
$$

So $\mathbf{g}_j$ lies in the span of $S' = \{\mathbf{f}_1, \dots, \mathbf{f}_j, \mathbf{g}_{j+1}, \dots, \mathbf{g}_n\}$, and since $S$ spanned $V$, so does $S'$: any occurrence of $\mathbf{g}_j$ in a combination can be replaced by the expression above. That completes the induction. After $k$ steps, $k$ distinct vectors of $G$ have been swapped out, which requires $G$ to have had at least $k$ vectors, so $k \le n$.
:::

The payoff is immediate. If $B_1$ and $B_2$ are both bases of $V$, then each is independent and each spans, so the size property applies in both directions: $|B_1| \le |B_2|$ and $|B_2| \le |B_1|$, hence $|B_1| = |B_2|$. Every basis of a finite-dimensional space has the same number of vectors, and the definition of dimension given above is sound.

:::example Exchanging vectors in three-dimensional space
Let

$$
F = \left\{ \begin{bmatrix} 1 \\ 0 \\ 0 \end{bmatrix}, \begin{bmatrix} 0 \\ 1 \\ 0 \end{bmatrix} \right\}, \qquad
G = \left\{ \begin{bmatrix} 1 \\ 1 \\ 0 \end{bmatrix}, \begin{bmatrix} 0 \\ 1 \\ 1 \end{bmatrix}, \begin{bmatrix} 1 \\ 0 \\ 1 \end{bmatrix} \right\} .
$$

$F$ is independent and $G$ spans $\mathbb{R}^3$, and indeed $|F| = 2 \le 3 = |G|$. Exchanging the first two vectors of $G$ for the two of $F$ leaves

$$
\left\{ \begin{bmatrix} 1 \\ 0 \\ 0 \end{bmatrix}, \begin{bmatrix} 0 \\ 1 \\ 0 \end{bmatrix}, \begin{bmatrix} 1 \\ 0 \\ 1 \end{bmatrix} \right\},
$$

which still spans $\mathbb{R}^3$: it contains $(0,0,1) = (1,0,1) - (1,0,0)$, so all three standard basis vectors, and therefore everything, are combinations of it.
:::

Subspace, span, basis, dimension: this is the vocabulary the rest of the track speaks. Its most important application is to matrices, because every matrix carries four canonical subspaces that answer the practical questions about linear systems. [[fundamental-subspaces]] takes them up.
