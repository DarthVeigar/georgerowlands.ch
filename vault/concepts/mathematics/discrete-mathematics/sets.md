---
title: Sets
type: concept
created: 2026-08-10
updated: 2026-08-10
tags: [math, theory]
status: draft
sources: ["src:cb2c17939d"]
---

# Sets

A **set** is a collection of distinct objects, written by listing them between curly brackets. The objects are the **elements**, or members, of the set. Two rules follow from the definition and account for most of the surprises:

- the **order of the elements does not matter**,
- an element **appears at most once**, so listing it twice adds nothing.

:::example
- The set of the first three positive numbers is $\{1,2,3\}$.
- Order does not matter, so $\{1,2,3\}$ and $\{3,1,2\}$ are the same set.
- Repetition does not matter, so $\{1,2,2,3\}$ is again the same set as $\{1,2,3\}$.
:::

Elements need not be numbers, and there need not be finitely many of them, which splits sets into **finite** and **infinite** ones. A set may also have no elements at all, the **empty set**, written $\emptyset$. The notations $\{\}$ and $\phi$ appear as well, but $\emptyset$ is used throughout here.

:::example
- The infinite set of all positive integers is $\{1,2,3,\ldots\}$.
- The finite set of colors in the rainbow is $\{\text{red},\allowbreak \text{orange},\allowbreak \text{yellow},\allowbreak \text{green},\allowbreak \text{blue},\allowbreak \text{indigo},\allowbreak \text{violet}\}$.
- The set of the three primary colors is $\{\text{red}, \text{green}, \text{blue}\}$.
:::

Since the elements can be any objects, they can themselves be sets, giving a **nested set**. Nesting matters: $\{1,2\}$ and $\{\{1,2\}\}$ are different, the first having two elements and the second having one element that happens to be a set.

:::example
- A set of sets: $\{\{1,2\},\{3,4\}\}$
- A set of sets of colors: $\{\{\text{red}, \text{green}\},\{\text{blue}, \text{yellow}\}\}$
:::

## Membership

That an element belongs to a set is written with $\in$, and that it does not with $\notin$. This is the primitive relation of set theory, and everything else is defined from it.

:::example
If $A = \{a,b,c\}$ then:

- $a \in A$, equivalently $a \in \{a,b,c\}$,
- $d \notin A$, equivalently $d \notin \{a,b,c\}$.
:::

## Cardinality

The **cardinality** of a set is the number of elements it has, written $|A|$. The empty set has cardinality $0$, a finite set has a natural number, and an infinite set needs the more careful treatment on [[countability]]. Because a set holds distinct elements, repeated listings are not counted twice.

$$
A = \{1,2,3\} \implies |A| = 3
$$

The bars are the same symbol used for [[absolute-value]], and the two have nothing to do with each other beyond notation.

:::example
$$
\begin{align*}
|\emptyset| &= 0 \\
|\{1,2,3\}| &= 3 \\
|\{1,2,2,3\}| &= 3 \\
|\{\{1,2\},\{3,4\}\}| &= 2 \\
|\{\{\}\}| &= 1
\end{align*}
$$

The last line is worth pausing on. The set $\{\{\}\}$ contains one element, and that element is the empty set, so it is not itself empty.
:::

## Equality

A set is characterized by nothing but its elements, so two sets are equal exactly when they have the same ones. Written with the quantifiers from [[predicate-logic]]:

$$
A = B \iff \forall x\, (x \in A \iff x \in B)
$$

Equality forces the cardinalities to agree, though the converse fails, since $\{1,2\}$ and $\{3,4\}$ both have two elements and are different:

$$
A = B \implies |A| = |B|
$$

:::example
- $\{1,2,3\} = \{3,2,1\}$, because order does not matter.
- $\{1,2,3\} \neq \{1,2,3,4\}$, because the second set has an element the first does not.
- $\{1,2,3\} = \{1,2,2,3\}$, because only distinct elements count.
:::

## Venn diagrams

Sets are drawn as overlapping circles in a **Venn diagram**, with each region standing for a combination of memberships. Diagrams are the fastest way to guess whether a set identity holds, and the fastest way to find a counterexample when it does not.

![Membership is the only thing a set knows, and three sets sort everything into seven kinds of member: in one set, in two, or in all three, shaded deeper the more of $A$, $B$ and $C$ share a region.|460](../../../assets/sets/venn-diagram.webp)

## Subsets and supersets

$A$ is a **subset** of $B$ when every element of $A$ is also an element of $B$, and $B$ is then the **superset** of $A$:

$$
A \subseteq B \iff \forall x\,(x \in A \implies x \in B)
\qquad\qquad
B \supseteq A \iff A \subseteq B
$$

Failures are written $C \nsubseteq D$ and $D \nsupseteq C$. Note that the definition is a conditional, so it is satisfied vacuously when $A$ has no elements, and the empty set is therefore a subset of every set.

:::example
- $\{1,2\} \subseteq \{1,2,3\}$, since both elements of the first set are in the second.
- $\{1,2,3\} \subseteq \{1,2,3\}$, since a set contains all of its own elements.
- $\{1,2,3\} \nsubseteq \{1,2\}$, since $3$ is missing on the right.
- $\{1,2,3\} \supseteq \{1,2\}$, the same statement read the other way.
:::

Counting elements, a subset can be no larger than its superset:

$$
A \subseteq B \implies |A| \leq |B|
$$

The bar underneath $\subseteq$ allows the two sets to be equal, exactly as the bar under $\leq$ does for numbers. When $A$ is a subset of $B$ and is not equal to it, $A$ is a **proper subset**, written $A \subset B$, and $B$ is a proper superset of $A$. A set is never a proper subset of itself.

$$
A \subset B \iff A \subseteq B \land A \neq B
$$

![The difference between $\subseteq$ and $\subset$ is only whether anything is left over: a subset may fill its superset entirely, while a proper subset must leave some of $B$ uncovered.|560](../../../assets/sets/subset-and-proper-subset.webp)

:::example
- $\{1,2\} \subset \{1,2,3\}$, since the containment holds and the sets differ.
- $\{1,2,3\} \not\subset \{1,2,3\}$, since the sets are equal, so this is a subset but not a proper one.
- $\{1,2,3\} \not\subset \{1,2\}$, since it is not even a subset.
- $\{1,2,3\} \supset \{1,2\}$, a proper superset.
:::

The cardinality statement sharpens for proper subsets:

$$
A \subset B \implies |A| < |B|
$$

For finite sets this is immediate, because equal cardinalities together with containment would force the sets to be equal. For infinite sets it fails badly, and that failure is the entire subject of [[countability]]: the even numbers are a proper subset of the integers and there are exactly as many of them.

:::info
Because the empty set has no elements, it is a subset of every set, including itself:

- $\emptyset \subset \{1,2,3\}$
- $\emptyset \subseteq \{1,2,3\}$
- $\emptyset \subseteq \emptyset$
- $\emptyset \not\subset \emptyset$, since the two sets are equal.
:::

## Defining a set

Three notations are in common use, and they differ in how much is spelled out.

### Roster notation

**Roster notation**, also called enumeration, lists the elements between curly brackets, separated by commas. Every example so far has used it.

:::example
- The set of the first three positive numbers is $\{1,2,3\}$.
- The set of the first three positive even numbers is $\{2,4,6\}$.
:::

### Semantic definition

A **semantic definition** describes the set in words. It is the least preferred of the three, since prose is easy to read two ways.

:::example
Let $A$ be the first three positive odd integers, so $A = \{1,3,5\}$.

Let $B$ be the set of colors of the French flag, so $B = \{\text{blue}, \text{white}, \text{red}\}$.
:::

### Set-builder notation

**Set-builder notation** carves a set out of a larger one by a condition, and it is the notation everything later is written in:

$$
\{x \mid P(x)\}
$$

Here $x$ is the variable and $P(x)$ is a predicate, in the sense of [[predicate-logic]], that $x$ must satisfy. The vertical bar is read "such that", so the whole expression reads "the set of all $x$ such that $P(x)$ holds". A colon is sometimes used in place of the bar.

:::example
Taking $\mathbb{Z}$ as the set of all integers, the integers from $0$ to $5$ are

$$
F = \{a \mid a \in \mathbb{Z} \text{ and } 0 \leq a \leq 5\} = \{0,1,2,3,4,5\}
$$

and the even integers are

$$
E = \{x \mid x \in \mathbb{Z} \text{ and } x \text{ is even}\} = \{0,2,-2,4,-4,6,-6,\ldots\}
$$

The condition "is even" can be made formal by saying what an even number is, which turns the description into pure symbols:

$$
E = \{x \mid x \in \mathbb{Z} \text{ and } \exists k \in \mathbb{Z} \text{ such that } x = 2k\}
$$
:::

## Set operations

Sets combine into new sets, the way numbers combine under addition and subtraction. Each operation below comes with a Venn diagram, a set-builder definition, a statement about cardinality, and the algebraic laws it obeys.

Notice as they go by that every definition is a logical connective applied to the two membership conditions. Intersection is $\land$, union is $\lor$, difference is $\land \lnot$, and complement is $\lnot$. Set theory and [[propositional-logic]] are the same algebra seen twice, which is why the laws carry the same names, and why every one of them is proved the same way: take an arbitrary element, write out what membership on each side means, and apply the matching law of logic.

### Intersection

The **intersection** $A \cap B$ collects the elements the two sets have in common:

$$
A \cap B = \{x \mid x \in A \land x \in B\}
$$

![An element enters $A \cap B$ only by belonging to both sets at once, so the intersection is the overlap and nothing else.|420](../../../assets/sets/intersection.webp)

:::example
$$
\begin{align*}
\{1,2\} \cap \{1,2\} &= \{1,2\} \\
\{1,2\} \cap \{2,3\} &= \{2\} \\
\{1,2\} \cap \{3,4\} &= \emptyset
\end{align*}
$$
:::

The intersection is contained in both sets, so it can be no larger than the smaller one:

$$
|A \cap B| \leq \min(|A|,|B|)
$$

Intersection is **commutative** and **associative**:

$$
A \cap B = B \cap A
\qquad\qquad
(A \cap B) \cap C = A \cap (B \cap C)
$$

Neither needs a calculation. Membership in $A \cap B$ asks whether an element is in *both* sets, and "both" says nothing about which set was written first. Likewise, an element belongs to either side of the second identity exactly when it belongs to all three of $A$, $B$ and $C$, a condition that treats them alike and ignores the brackets. Associativity is what licenses writing $A \cap B \cap C$ with no brackets at all.

Intersecting a set with itself changes nothing, since asking twice is asking once. Intersecting with a set that contains everything under discussion also changes nothing, while intersecting with the empty set destroys everything, since no element can be in a set with no elements:

$$
A \cap A = A
\qquad\qquad
A \cap U = A
\qquad\qquad
A \cap \emptyset = \emptyset
$$

Intersection also detects containment. Since $A \cap B \subseteq A$ always, the intersection reaches all of $A$ only when $A$ was inside $B$ to begin with:

$$
A \subseteq B \iff A \cap B = A
$$

#### Disjoint sets

When the intersection is empty the two sets are **disjoint**, meaning they share nothing:

$$
A \cap B = \emptyset \iff |A \cap B| = 0
$$

![Disjoint means the intersection is empty: no element belongs to both $A$ and $B$, so there is nothing to shade.|420](../../../assets/sets/disjoint.webp)

Disjointness is the condition under which counting becomes easy, and it is worth watching for. Every cardinality formula below simplifies when it holds, the blocks of a partition are required to satisfy it, and the additivity axiom of a probability measure assumes it.

:::example
- $\{1,2\} \cap \{3,4\} = \emptyset$, so these sets are disjoint.
- $\{1,2\} \cap \{2,3\} = \{2\}$, so these are not.
- $\{1,2\} \cap \emptyset = \emptyset$, so every set is disjoint from the empty set.
:::

### Union

The **union** $A \cup B$ collects everything in either set, or in both. To keep the symbols apart, read $\cup$ as the "U" of union.

$$
A \cup B = \{x \mid x \in A \lor x \in B\}
$$

![For $A \cup B$ one membership is enough, so the union covers both sets whole, and an element in the overlap is counted once rather than twice.|420](../../../assets/sets/union.webp)

:::example
$$
\begin{align*}
\{1,2\} \cup \{1,2\} &= \{1,2\} \\
\{1,2\} \cup \{2,3\} &= \{1,2,3\} \\
\{1,2,3\} \cup \{3,4,5\} &= \{1,2,3,4,5\}
\end{align*}
$$
:::

The union contains both sets, so it is at least as large as the bigger one:

$$
|A \cup B| \geq \max(|A|,|B|)
$$

Its exact size needs a correction. Adding $|A|$ and $|B|$ counts everything in the overlap twice, once from each set, so subtracting the overlap once restores the count:

$$
|A \cup B| = |A| + |B| - |A \cap B|
$$

This is the two-set case of the inclusion-exclusion principle from [[combinatorics]]. For disjoint sets the correction vanishes and the sizes simply add:

$$
A \cap B = \emptyset \iff |A \cup B| = |A| + |B|
$$

Union is **commutative** and **associative** for the mirror-image reason that intersection is. Membership in a union asks whether an element is in *at least one* of the sets, and counting how many contain it depends on neither the order nor the bracketing:

$$
A \cup B = B \cup A
\qquad\qquad
(A \cup B) \cup C = A \cup (B \cup C)
$$

Uniting a set with itself adds nothing new, and uniting with the empty set contributes no elements. Uniting with the universal set, on the other hand, already sweeps in everything:

$$
A \cup A = A
\qquad\qquad
A \cup \emptyset = A
\qquad\qquad
A \cup U = U
$$

Union detects containment from the other side. Since $A \subseteq A \cup B$ always, the union stays as small as $B$ only when $A$ contributed nothing beyond it:

$$
A \subseteq B \iff A \cup B = B
$$

### Distributive laws

Union and intersection distribute over each other:

$$
\begin{align*}
A \cap (B \cup C) &= (A \cap B) \cup (A \cap C) \\
A \cup (B \cap C) &= (A \cup B) \cap (A \cup C)
\end{align*}
$$

The first reads naturally: being in $A$ together with being in $B$ or $C$ is the same as being in $A$-with-$B$ or in $A$-with-$C$. It is the exact analogue of $a(b+c) = ab + ac$, with $\cap$ playing multiplication and $\cup$ playing addition.

The second law is where the analogy with arithmetic breaks, in set theory's favor. Addition does not distribute over multiplication, since $a + bc \neq (a+b)(a+c)$, but union does distribute over intersection. The two operators are on equal footing, so any law stated for one holds for the other with the symbols exchanged, which is why these identities always arrive in pairs.

Brackets matter exactly here. Each operator on its own is associative and needs none, but a mixed expression does: $A \cap (B \cup C)$ and $(A \cap B) \cup C$ are different sets, as a Venn diagram shows at a glance.

:::proof
The first law, one element at a time. Take any $x$ and ask what it means for $x$ to lie in each side.

$$
\begin{align*}
x \in A \cap (B \cup C)
&\iff x \in A \land (x \in B \lor x \in C) \\
&\iff (x \in A \land x \in B) \lor (x \in A \land x \in C) \\
&\iff x \in (A \cap B) \lor x \in (A \cap C) \\
&\iff x \in (A \cap B) \cup (A \cap C)
\end{align*}
$$

The first and last steps are the definitions of $\cap$ and $\cup$. The middle step is the distributive law for $\land$ over $\lor$ from [[propositional-logic]]. Since an arbitrary $x$ belongs to one side exactly when it belongs to the other, the two sets have the same elements and are therefore equal.

The second law follows from the same argument with the two connectives exchanged.
:::

### Difference

The **difference** $A \setminus B$, also called the relative complement of $B$ in $A$, keeps the elements of $A$ that are not in $B$:

$$
A \setminus B = \{x \mid x \in A \land x \notin B\}
$$

![$A \setminus B$ keeps what belongs to $A$ alone: membership in $B$ is the one way out, so the shared part is removed along with the rest of $B$.|420](../../../assets/sets/difference.webp)

:::example
$$
\begin{align*}
\{1,2,3\} \setminus \{2,3,4\} &= \{1\} \\
\{2,3,4\} \setminus \{1,2,3\} &= \{4\} \\
\{1,2,3\} \setminus \{1,2,3,4\} &= \emptyset
\end{align*}
$$
:::

The first two lines of that example already settle the algebra: difference is **not commutative**, since $A \setminus B$ and $B \setminus A$ are the two opposite crescents of the diagram and share no elements at all. It is **not associative** either. Take $A = \{1\}$, $B = \emptyset$ and $C = \{1\}$: then $(A \setminus B) \setminus C = \{1\} \setminus \{1\} = \emptyset$, while $A \setminus (B \setminus C) = \{1\} \setminus \emptyset = \{1\}$. So unlike union and intersection, difference must always be bracketed.

Difference removes elements and never adds any, so

$$
|A \setminus B| \leq |A|
$$

and what it removes is exactly the overlap, which gives the exact count:

$$
|A \setminus B| = |A| - |A \cap B|
$$

Setting the overlap to zero recovers the disjoint case, where subtracting $B$ does nothing at all:

$$
A \cap B = \emptyset \iff |A \setminus B| = |A|
$$

#### Symmetric difference

The **symmetric difference** $A \ominus B$, also written $A \triangle B$ and called the disjunctive union, keeps what lies in either set but not in both. It is the exclusive or of the two membership conditions, and both of these descriptions define it:

$$
A \ominus B = (A \cup B) \setminus (A \cap B) = (A \setminus B) \cup (B \setminus A)
$$

![The symmetric difference keeps the elements the two sets disagree on: everything in exactly one of $A$ and $B$, which is the union with the intersection cut back out.|420](../../../assets/sets/symmetric-difference.webp)

:::example
$$
\begin{align*}
\{1,2,3,4\} \ominus \{3,4,5,6\} &= \{1,2,5,6\} \\
\{7,8,9,10\} \ominus \{9,10,11,12\} &= \{7,8,11,12\} \\
\{1,2,3,4\} \ominus \{1,2,3,4\} &= \emptyset
\end{align*}
$$
:::

Unlike plain difference this operation *is* commutative, which the name announces and the second definition makes obvious, since swapping $A$ and $B$ swaps the two crescents being united. The last line of the example shows that every set is its own inverse under it, meaning $A \ominus A = \emptyset$.

Its size follows from the union count with the overlap removed a second time, once for having been counted in each set:

$$
|A \ominus B| = |A| + |B| - 2|A \cap B|
$$

### Complement

The **absolute complement** of $A$, written $A^c$, is everything not in $A$. For that to mean anything there has to be a fixed **universal set** $U$ holding all objects under discussion, and the complement is the difference from it:

$$
A^c = U \setminus A
$$

![The complement is everything else, which only means something once "everything" is fixed: $\overline{A}$ is what the universe $U$ holds outside $A$, and changing $U$ changes the complement.|440](../../../assets/sets/complement.webp)

The universal set is often left implicit, being obvious from context, but it is never optional. "Everything that is not a prime number" means one thing among the integers and another among the reals.

:::example
With the universal set $U = \{1,2,3,4,5,6\}$:

$$
\begin{align*}
\{1,2,3\}^c &= \{4,5,6\} \\
\{4,5,6\}^c &= \{1,2,3\} \\
\{1,2,3,4,5,6\}^c &= \emptyset
\end{align*}
$$
:::

Every element is either in $A$ or outside it, and no element is both, so a set and its complement cover the universe and never overlap. Complementing twice returns the original set, since being not-not-in $A$ is being in $A$:

$$
A \cup A^c = U
\qquad\qquad
A \cap A^c = \emptyset
\qquad\qquad
(A^c)^c = A
$$

The middle identity says a set and its complement are disjoint, and together with the first it says the pair $\{A, A^c\}$ partitions the universe. Complement also absorbs difference, which is why difference is not usually treated as a basic operation: removing $B$ from $A$ is keeping what is in $A$ and outside $B$.

$$
A \setminus B = A \cap B^c
$$

#### De Morgan's laws

Complement turns each operator into the other:

$$
\begin{align*}
(A \cap B)^c &= A^c \cup B^c \\
(A \cup B)^c &= A^c \cap B^c
\end{align*}
$$

The Venn reading is direct. To be outside the overlap is to be missing from at least one of the two sets, and to be outside the union is to be missing from both.

:::proof
The first law, by the same membership argument used for distributivity, with De Morgan for $\land$ in the middle step:

$$
\begin{align*}
x \in (A \cap B)^c
&\iff \lnot(x \in A \land x \in B) \\
&\iff \lnot(x \in A) \lor \lnot(x \in B) \\
&\iff x \in A^c \lor x \in B^c \\
&\iff x \in A^c \cup B^c
\end{align*}
$$
:::

These are the most heavily used identities in probability, where complementing often converts an intractable event into a tractable one. The probability that at least one of several things happens is usually computed as one minus the probability that none of them does, and that step is De Morgan's first law applied to the events. The same rewrite appears in [[probability-spaces]] and again in the union bound.

### Cartesian product

The **Cartesian product** $A \times B$ is the set of all **ordered pairs** $(a,b)$ with $a$ from $A$ and $b$ from $B$. Unlike the elements of a set, the two entries of a pair are in a fixed order, so $(a,b)$ and $(b,a)$ are different unless $a = b$.

$$
A \times B = \{(a,b) \mid a \in A \land b \in B\}
$$

Building the product means walking the first set and pairing each of its elements with every element of the second.

![The multiplication principle in motion: each element of $A$ contributes one pair per element of $B$, so the product fills a grid and $|A \times B| = |A| \cdot |B|$.|460](../../../assets/sets/cartesian-product.webp)

:::example
$$
\begin{align*}
\{1,2\} \times \{3,4\} &= \{(1,3), (1,4), (2,3), (2,4)\} \\
\{\text{red},\text{green}\} \times \{\text{blue},\text{yellow}\} &= \{(\text{red},\text{blue}), (\text{red},\text{yellow}), (\text{green},\text{blue}), (\text{green},\text{yellow})\}
\end{align*}
$$

For two dice, taking $A = \{1,2,3,4,5,6\}$ and forming $A \times A$ gives all $36$ outcomes of a roll, each recorded as which die showed what.
:::

The grid picture gives the count directly, as the area of a rectangle:

$$
|A \times B| = |A| \cdot |B|
$$

Because the pairs are ordered, the product is **not commutative**: $\{1\} \times \{2\}$ is $\{(1,2)\}$ and $\{2\} \times \{1\}$ is $\{(2,1)\}$, two different sets of the same size. It is not associative on the nose either, since $(a,(b,c))$ and $((a,b),c)$ are differently shaped objects, though both are routinely identified with the triple $(a,b,c)$. What the product does respect is the other two operations, distributing over both:

$$
A \times (B \cup C) = (A \times B) \cup (A \times C)
\qquad\qquad
A \times (B \cap C) = (A \times B) \cap (A \times C)
$$

Read on the grid, this says that widening the column set widens the grid by exactly the new columns.

#### Cartesian power

Multiplying a set by itself gives the **Cartesian power**. Taking $A \times A$ gives $A^2$, and in general

$$
A^n = \underbrace{A \times A \times \cdots \times A}_{n \text{ times}} = \{(a_1, a_2, \ldots, a_n) \mid a_1, a_2, \ldots, a_n \in A\}
$$

whose elements are ordered $n$-tuples. This is where coordinates come from. The points of the plane are $\mathbb{R}^2$, with the first entry of each pair read as the $x$ coordinate and the second as the $y$ coordinate, three-dimensional space is $\mathbb{R}^3$, and the same construction gives the space $\mathbb{R}^n$ that [[vectors]] live in.

![$\mathbb{R}^2 = \mathbb{R} \times \mathbb{R}$ is the Cartesian product made geometric: a point of the plane is an ordered pair, and its two coordinates are the pair read back off the axes.|420](../../../assets/sets/cartesian-plane.webp)

## Power set

The **power set** of $A$ is the set of all subsets of $A$, including $\emptyset$ and $A$ itself, since both are subsets. It is written $\mathcal{P}(A)$ here, and elsewhere as $P(A)$, $\mathscr{P}(A)$ or $2^A$:

$$
\mathcal{P}(A) = \{X \mid X \subseteq A\}
$$

Its elements are sets, which is the main thing to keep straight: $1 \in A$ but $\{1\} \in \mathcal{P}(A)$.

Building it as a tree makes the count obvious. Walk the elements of $A$ one at a time, and for each one branch on a single yes-or-no question: is it in this subset? Every root-to-leaf path is one subset, and every subset is one path.

![A subset is nothing more than one yes-or-no answer per element. Walking one path of answers assembles $\{1,3\}$, and the other seven paths give the other subsets, which is why a $3$-element set has $2^3$ of them.|760](../../../assets/sets/power-set-tree.webp)

With $n$ elements there are $n$ independent binary choices, so the tree has $2^n$ leaves:

$$
|\mathcal{P}(A)| = 2^{|A|}
$$

Counting the leaves by level gives the same number a second way. The subsets with exactly $k$ elements number $\binom{n}{k}$, and summing over $k$ gives $\sum_{k=0}^{n} \binom{n}{k} = 2^n$, which is the [[binomial-coefficient]] identity read as a statement about subsets.

The same information can be drawn as a Hasse diagram, with the empty set at the bottom, $A$ at the top, and an edge whenever one subset sits directly inside another. That layout is about the subset relation being an ordering, which is the subject of [[order-relations]].

![The same eight subsets ordered by inclusion, from $\emptyset$ up to the whole set: a rising path means the lower subset is contained in the upper, and subsets on one level are incomparable.|420](../../../assets/sets/power-set-hasse.webp)

:::example
$$
\begin{align*}
\mathcal{P}(\{1,2\}) &= \{\emptyset, \{1\}, \{2\}, \{1,2\}\} \\
\mathcal{P}(\{1,2,3\}) &= \{\emptyset, \{1\}, \{2\}, \{3\}, \{1,2\}, \{1,3\}, \{2,3\}, \{1,2,3\}\} \\
\mathcal{P}(\emptyset) &= \{\emptyset\}
\end{align*}
$$

The last line follows the rule rather than breaking it. The empty set has one subset, itself, so $|\mathcal{P}(\emptyset)| = 2^0 = 1$, not $0$.
:::

:::info
The power set of an infinite set is where things get strange. $\mathcal{P}(\mathbb{R}^2)$ is the set of all subsets of the plane, so a single element of it is an arbitrary region: a point, a line, a circle, a filled square, the graph of a function, or a shape with no description at all. The count $2^{|A|}$ still holds in the sense that matters, and it implies that the power set of an infinite set is strictly larger than the set, as shown on [[countability]].
:::

## Partitions

A **partition** $P$ of a set $A$ is a set of non-empty subsets of $A$, called blocks, such that every element of $A$ lies in exactly one of them. Spelled out, that is three conditions:

- $P$ does not contain the empty set, so $\emptyset \notin P$,
- the blocks cover $A$, so $\bigcup_{X \in P} X = A$,
- the blocks are pairwise disjoint, so $X \cap Y = \emptyset$ for all distinct $X, Y \in P$.

Cutting a set into non-overlapping pieces that use it up is one of the most reusable ideas in the subject. It is how a sum gets split into cases, how [[equivalence-relations]] organize a set into classes, and how the law of total probability decomposes an event.

![A partition asks exactly two things of its blocks: they are disjoint, and together they use up all of $A$. Nothing requires them to be equal or tidy, so these deliberately are not.|420](../../../assets/sets/partition.webp)

:::example
The set $\{1,2,3\}$ has exactly five partitions:

- $\{\{1\},\{2\},\{3\}\}$
- $\{\{1,2\},\{3\}\}$
- $\{\{1,3\},\{2\}\}$
- $\{\{1\},\{2,3\}\}$
- $\{\{1,2,3\}\}$

The following are not partitions of $\{1,2,3\}$:

- $\{\emptyset,\{1,3\},\{2\}\}$, because one block is empty.
- $\{\{1,2\},\{2,3\}\}$, because $2$ appears in two blocks.
- $\{\{1\},\{2\}\}$, because no block contains $3$.
:::

## Indexed families

Union and intersection have been binary so far, and associativity extends them to any finite number of sets. Infinitely many needs notation. An **indexed family** is a collection of sets $A_i$ labeled by an **index set** $I$, written $\{A_i\}_{i \in I}$, and the two operations generalize by replacing the connective with a quantifier:

$$
\bigcup_{i \in I} A_i = \{x \mid \exists i \in I,\ x \in A_i\}
\qquad\qquad
\bigcap_{i \in I} A_i = \{x \mid \forall i \in I,\ x \in A_i\}
$$

An element joins the union if it is in at least one member of the family, and the intersection if it is in every member. The index set may be finite, or $\mathbb{N}$, or the reals, and nothing in the definitions changes.

:::example
Take $A_n = \left[0, \tfrac{1}{n}\right]$ for $n \in \mathbb{N}^+$, a shrinking family of [[intervals]].

The union is $A_1 = [0,1]$, since every later set is contained in the first.

The intersection is $\{0\}$. Zero is in every $A_n$, so it survives. Any $x > 0$ is excluded as soon as $\tfrac{1}{n} < x$, and by the Archimedean property on [[real-numbers]] such an $n$ always exists. So an infinite intersection of intervals, each of positive length, can collapse to a single point.
:::

De Morgan's laws generalize the same way, using the quantifier negations from [[predicate-logic]] in place of the propositional ones:

$$
\left(\bigcup_{i \in I} A_i\right)^{c} = \bigcap_{i \in I} A_i^{c}
\qquad\qquad
\left(\bigcap_{i \in I} A_i\right)^{c} = \bigcup_{i \in I} A_i^{c}
$$

Countable unions and intersections are exactly the operations a sigma-algebra is required to be closed under, which is the point at which this notation stops being convenience and starts being the definition.

## Multisets and bags

A **multiset**, or **bag**, drops the distinctness requirement and lets an element appear several times, while still ignoring order. What it records for each object is a multiplicity rather than a yes or no, so $\{1,1,2\}$ and $\{1,2\}$ are different multisets and the same set.

![Membership in a set is a yes-or-no affair, so a set holds one copy of each element. A multiset also remembers how often each value occurs, which is the extra information a bag of $1, 1, 2, 3, 3$ carries.|620](../../../assets/sets/multiset.webp)

Multisets are rare in mathematics and common in computing, where a collection of items with repeats and no meaningful order comes up constantly. The bag-of-words representation used in [[sparse-retrieval]] is exactly this: a document reduced to how many times each term occurs, with the ordering thrown away.
