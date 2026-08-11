---
title: Relations
type: concept
created: 2026-08-10
updated: 2026-08-10
tags: [math, theory]
status: draft
sources: ["src:7c2bd7fb91"]
---

# Relations

Symbols such as $\leq$, $<$, $=$ and $\neq$ all do the same job: given two objects, they say whether those objects stand in some particular relationship. A **relation** is that idea stripped of any specific meaning, so that the general properties can be studied once instead of separately for each symbol.

Since a relation is decided by which pairs it accepts, the pairs are all it is. A relation $R$ on a set $A$ is a set of ordered pairs drawn from the Cartesian product $A \times A$ defined on [[sets]]:

$$
R \subseteq A \times A
$$

The pair $(a,b)$ being in $R$ means "$a$ relates to $b$", and the compact notation for it puts the relation between its arguments, as the familiar symbols do:

$$
(a,b) \in R \iff aRb
$$

When the pair is absent, $a$ does not relate to $b$, written $(a,b) \notin R$. Because both slots are filled from the same set, this is a **homogeneous relation**, from the Greek *homo* for same.

:::example
On $A = \{1,2,3,4\}$, take

$$
R = \{(1,1), (1,3), (3,1), (3,3), (2,2), (2,4), (4,2), (4,4)\} \subseteq A \times A
$$

Reading the pairs, $1$ relates to $1$ and $1$ relates to $3$, and so on. The pattern is that $R$ holds exactly between numbers of the same parity: $1$ and $3$ are both odd, $2$ and $4$ are both even, and no odd number relates to an even one. This relation is "has the same parity as".
:::

## Representing a relation

A relation on a small set can be written three ways, and moving between them is how most questions get answered.

The **relation matrix** puts the elements along both axes and marks each cell $1$ when the pair is in the relation. The **directed graph**, or digraph, draws each element as a node and each pair as an arrow from $a$ to $b$, so a pair $(a,a)$ becomes a loop at $a$. Both say exactly the same thing about the parity relation above.

![One relation, two representations: the matrix answers "is $(a,b)$ in $R$?" cell by cell, and the digraph draws each 1 as an arrow. Same parity relates every number to itself and to the other one of its kind.|680](../../../assets/relations/parity-relation.webp)

Keeping the two side by side is worth the space, because each makes a different question easy. Whether a relation is symmetric is a glance at whether the matrix is mirrored along its diagonal, while whether one element can be reached from another is a walk in the digraph. Every property below is stated once and then read off both pictures.

The third representation is the **set-builder description**, which is the only one that survives when $A$ is infinite. The relation $\leq$ on the reals has no drawable digraph and no finite matrix, but it is perfectly well described as $\{(a,b) \mid b - a \geq 0\}$.

## Two extreme relations

The **empty relation** contains no pairs at all, so nothing relates to anything:

$$
R = \emptyset
\qquad\text{so}\qquad
(a,b) \notin R \text{ for all } a, b \in A
$$

The **universal relation** is the opposite extreme, containing every pair, so everything relates to everything:

$$
R = A \times A
\qquad\text{so}\qquad
(a,b) \in R \text{ for all } a, b \in A
$$

Their matrices are all zeros and all ones. Both are useful mainly as boundary cases for testing whether a definition says what it should.

## Properties of relations

Six properties account for nearly all of the structure a relation can have, and each has a signature that is visible directly in the matrix and in the digraph. Learning to read those two pictures is faster than checking pairs one at a time.

### Reflexive

A relation is **reflexive** when every element relates to itself:

$$
\forall a \in A,\ (a,a) \in R
$$

The relation $\leq$ on the reals is reflexive, since every number is less than or equal to itself. In the matrix the entire diagonal is $1$, and in the digraph every node carries a loop.

![Reflexivity is a claim about the diagonal only: every element must relate to itself, so the diagonal is all 1 and every node loops. What happens between distinct elements is not constrained.|560](../../../assets/relations/reflexive.webp)

### Irreflexive

A relation is **irreflexive** when no element relates to itself:

$$
\forall a \in A,\ (a,a) \notin R
$$

The relation $<$ is irreflexive, since no number is less than itself. The diagonal is all $0$, and no node has a loop.

![Irreflexivity forbids the diagonal outright: no element relates to itself, so no node loops. That is a stronger statement than merely failing to be reflexive, which one missing loop would already achieve.|560](../../../assets/relations/irreflexive.webp)

:::warning
Irreflexive is not the negation of reflexive. Reflexive demands every loop present and irreflexive demands every loop absent, so a relation with some loops and not others is neither. On $\{1,2\}$, the relation $\{(1,1)\}$ is an example.
:::

### Symmetric

A relation is **symmetric** when every pair has its reverse:

$$
\forall a,b \in A,\ (a,b) \in R \implies (b,a) \in R
$$

Equality is symmetric, since $a = b$ gives $b = a$. The matrix is mirrored along the diagonal, which is exactly what makes a matrix symmetric in the sense used on [[matrices]], and in the digraph every arrow between distinct nodes is matched by one going back.

![Symmetry couples the cells mirrored across the diagonal: $(a,b)$ in the relation forces $(b,a)$ in as well, so an arrow between distinct nodes can never run one way only.|560](../../../assets/relations/symmetric.webp)

### Antisymmetric

A relation is **antisymmetric** when the only way for a pair and its reverse to both be present is for the two elements to be equal:

$$
\forall a,b \in A,\ \big[(a,b) \in R \land (b,a) \in R\big] \implies a = b
$$

The relation $\geq$ is antisymmetric, since $a \geq b$ and $b \geq a$ force $a = b$. Off the diagonal, at most one of each mirrored pair of cells is $1$. On the diagonal there is no restriction, so loops are allowed.

![Antisymmetry permits at most one direction between distinct elements, so no two-way arrows occur. Loops stay legal, because the condition only bites when $a \neq b$.|560](../../../assets/relations/antisymmetric.webp)

### Asymmetric

A relation is **asymmetric** when a pair rules out its reverse without exception, including the case $a = b$:

$$
\forall a,b \in A,\ (a,b) \in R \implies (b,a) \notin R
$$

The relation $<$ is asymmetric, since $a < b$ makes $b < a$ impossible. This is the strict version of antisymmetry, and the two differ precisely on the diagonal: taking $a = b$ in the definition says $(a,a) \in R$ implies $(a,a) \notin R$, which forces every loop to be absent. So a relation is asymmetric exactly when it is both antisymmetric and irreflexive.

![Asymmetry is antisymmetry with the diagonal forbidden as well: at most one direction between distinct elements, and no loops at all, which is why it equals antisymmetric plus irreflexive.|560](../../../assets/relations/asymmetric.webp)

### Transitive

A relation is **transitive** when any two-step chain can be short-circuited into one step:

$$
\forall a,b,c \in A,\ \big[(a,b) \in R \land (b,c) \in R\big] \implies (a,c) \in R
$$

The relation $\leq$ is transitive, since $a \leq b$ and $b \leq c$ give $a \leq c$. In the digraph, wherever a path of length two exists there must also be a direct arrow.

![Transitivity closes short cuts: wherever the two-step chain $1 \to 2 \to 3$ exists, the direct arrow $1 \to 3$ must exist too. The accents mark exactly that chain and the arrow it forces.|560](../../../assets/relations/transitive.webp)

:::info
Transitivity forces loops in a place that is easy to miss. If $(a,b) \in R$ and $(b,a) \in R$, then taking $c = a$ in the definition gives $(a,a) \in R$, and taking the chain the other way gives $(b,b) \in R$. So a relation containing a two-way pair must contain both of the corresponding loops to be transitive. Checking a digraph for transitivity means checking these along with the obvious triangles.
:::

## Relations between two sets

Nothing forces both slots to come from the same set. A **heterogeneous relation**, from the Greek *hetero* for different, is a subset of a product of two different sets:

$$
R \subseteq A \times B
$$

The first set $A$ is the **domain** and the second set $B$ is the **codomain**, so the relation assigns elements of the domain to elements of the codomain. The natural picture is two columns of nodes with arrows crossing between them.

![Nothing requires the two slots of a relation to draw on one set: here numbers relate to letters. Reflexivity and its relatives lose their meaning in this setting, since a pair $(a,a)$ cannot even be formed.|440](../../../assets/relations/heterogeneous-relation.webp)

Not every element of the codomain need be hit. The subset that is actually reached is the **range** of the relation. In the figure the domain is $\{1,2,5,7\}$, the codomain is $\{a,c,m,n\}$, and the range is $\{a,c,n\}$, since $m$ has no incoming arrow.

The properties in the previous section do not apply here. Reflexivity asks whether $(a,a) \in R$, and that pair is not even well formed when the two sets are different.

:::info
Order matters when the two sets differ. A relation from $A$ to $B$ is a set of pairs $(a,b)$, and the pairs $(b,a)$ belong to a relation from $B$ to $A$, which is a different object living in a different product.
:::

## Identity relation

The **identity relation** on a set $A$ relates every element to itself and to nothing else:

$$
I_A = \{(a,a) \mid a \in A\}
$$

Its matrix is the identity matrix and its digraph is a loop at every node with no other arrows. It is reflexive, symmetric, antisymmetric and transitive at once, which makes it the smallest reflexive relation and a useful test case. It is defined only for homogeneous relations, since it needs both slots to hold the same element.

## Inverse relation

The **inverse** of $R$ reverses every pair, undoing the direction in which the relation was read:

$$
R^{-1} = \{(b,a) \mid (a,b) \in R\}
$$

Domain and codomain swap roles, and in the digraph every arrow is simply turned around.

![Inverting a relation costs nothing and loses nothing: $R^{-1}$ holds exactly the pairs of $R$ read backwards, so its diagram is the same diagram with every arrow reversed.|620](../../../assets/relations/inverse-relation.webp)

Inverting twice returns the original, so $(R^{-1})^{-1} = R$, and a relation is symmetric exactly when it equals its own inverse. In matrix terms the inverse is the transpose, which makes that last statement the same one as "the matrix is symmetric".

## Composition of relations

Relations chain. If $R$ runs from $A$ to $B$ and $S$ runs from $B$ to $C$, following an arrow of $R$ and then an arrow of $S$ produces a relation from $A$ to $C$, written $S \circ R$:

$$
S \circ R = \{(a,c) \mid \exists b \in B,\ (a,b) \in R \land (b,c) \in S\}
$$

So $a$ relates to $c$ in the composite when there is at least one **intermediate** element $b$ that $a$ reaches and that reaches $c$. In the digraph the composite is read by following paths of length two from the left column to the right one.

![The composite $S \circ R$ relates an element of $A$ to an element of $C$ exactly when an arrow of $R$ and then an arrow of $S$ carry it across $B$. A path that stalls in the middle contributes nothing.|500](../../../assets/relations/composition.webp)

:::warning
Composition notation is genuinely inconsistent across sources, and it is worth checking which convention a text uses before trusting a formula.

The order used here matches [[functions]], where $f \circ g$ means "apply $g$, then $f$", so the operation applied first is written on the right. Other texts write the same composite left to right, as $R \circ S$ or $R\,;S$, to match the direction the arrows are drawn in.

The composite relation is the same object either way. Only the name changes.
:::

Composition is associative, since both bracketings amount to following a path of length three, but it is not commutative: $S \circ R$ and $R \circ S$ need not even be relations on the same sets, and when they are, they generally differ.

Two earlier ideas come out of this operation cleanly. Transitivity says that following two arrows never leaves the relation, which is exactly

$$
R \circ R \subseteq R
$$

and if the relations are written as matrices of zeros and ones, composition is [[matrix-multiplication]] with $\lor$ in place of addition and $\land$ in place of multiplication. The entry at $(a,c)$ asks whether there is some $b$ with a $1$ in position $(a,b)$ of one matrix and a $1$ in position $(b,c)$ of the other, which is the definition of the composite. Squaring the matrix of a relation therefore finds all two-step paths, and this is the calculation behind reachability algorithms on graphs.

Two special cases of relation are important enough to get their own treatment. Requiring reflexive, symmetric and transitive gives the [[equivalence-relations]], which behave like equality and cut a set into classes. Requiring reflexive, antisymmetric and transitive gives the [[order-relations]], which behave like $\leq$. Requiring instead that each element of the domain relate to exactly one element of the codomain gives the [[functions]].
