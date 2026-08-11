---
title: Functions
type: concept
created: 2026-08-10
updated: 2026-08-10
tags: [math, theory]
status: draft
sources: ["src:5cf4724fee"]
---

# Functions

A function describes how one thing depends on another. The cost of a purchase is a function of how many items are bought, and the distance travelled is a function of speed and time. In each case something goes in and exactly one thing comes out.

![A function is a rule with a guarantee: feed it any $x$ from its domain and exactly one $f(x)$ comes out, the same one every time.|380](../../../assets/functions/input-output.webp)

Made precise, a **function** is a [[relations|relation]] between two [[sets]] with one extra requirement. It consists of an input set $A$, the **domain**, an output set $B$, the **codomain**, and a rule assigning to each element of the domain **exactly one** element of the codomain:

$$
f: A \to B, \quad x \mapsto f(x)
$$

The two arrows are different and both are needed. The single arrow $\to$ names the sets, and the bar arrow $\mapsto$ names the rule that acts on an individual element. A concrete example:

$$
f: \mathbb{R} \to \mathbb{R}, \quad x \mapsto 2x + 1
$$

which maps each real number to twice itself plus one.

:::warning
Not every relation is a function. The requirement is that each element of the domain is assigned to exactly one element of the codomain, which rules out two failures at once.

![Exactly one output per input is the entire definition, and there are two ways to break it: an input that hedges with two outputs, and inputs that give none. The right panel commits both, and either alone disqualifies it.|600](../../../assets/functions/function-or-not.webp)

The right-hand diagram fails twice. The element $2$ has two outputs, which would make $f(2)$ ambiguous, and the elements $3$ and $4$ have none, which would leave $f(3)$ undefined.

What is allowed is the other direction: several inputs may share an output. The function $f: \mathbb{R} \to \mathbb{R},\ x \mapsto x^2$ sends both $-2$ and $2$ to $4$, and that is a perfectly good function.
:::

The same function is written many ways, and in practice the domain and codomain are often left implicit and assumed to be $\mathbb{R}$:

$$
y = 2x+1
\qquad
f(x) = 2x+1
\qquad
y = f(x) = 2x + 1
$$

:::warning
Leaving the domain implicit is only safe when the rule really is defined everywhere. The rule $f(x) = \tfrac{1}{x}$ has no value at $x = 0$, so writing $f : \mathbb{R} \to \mathbb{R}$ would be false. The domain must be stated as $\mathbb{R} \setminus \{0\}$, and shrinking the domain to the set where a rule makes sense is a routine part of defining a function.
:::

## Visualizing functions

### Value tables

A **value table** lists inputs alongside their outputs. It is the most direct representation and the only one available when the rule is given by data rather than by a formula.

:::example
For $f(x) = 2x+1$:

| $x$ | $-2$ | $-1$ | $0$ | $1$ | $2$ | $3$ |
| :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| $f(x)$ | $-3$ | $-1$ | $1$ | $3$ | $5$ | $7$ |

Reading across, each step of $1$ in $x$ raises $f(x)$ by $2$, and the output at $x = 0$ is $1$. Those two numbers are the slope and the intercept, and for a linear rule they determine the whole table. The geometry behind them is on [[linear-equations]].
:::

### Graphs

The **graph** of $f: A \to B$ is the set of input-output pairs:

$$
G = \{(x, f(x)) \mid x \in A\}
$$

so it is a subset of the Cartesian product $A \times B$. This is worth taking literally: the graph is not a picture of the function, it *is* the function, since knowing every pair is knowing every value.

That also means the table and the picture hold the same information. Each column of the table is one pair, and one pair is one point:

![The table and the graph hold the same pairs, so each column lands as one point. Only the final line goes beyond the table: it asserts a value for every real $x$, not just the five listed.|700](../../../assets/functions/value-table-to-graph.webp)

A table can only ever list finitely many pairs, while the graph of $f: \mathbb{R} \to \mathbb{R}$ has one point for every real number. Drawing the line through the plotted points is a claim about the rule rather than something the table established.

The number of entries in each tuple is the number of dimensions needed to draw it. A function $f: \mathbb{R} \to \mathbb{R}$ has pairs and lives in the plane, while $f: \mathbb{R}^2 \to \mathbb{R}$ has triples $(x_1, x_2, f(x_1,x_2))$ and needs three dimensions, appearing as a surface.

The single-output requirement has a visual form here, the **vertical line test**: any vertical line meets the graph at most once. A line meeting it twice would be an input with two outputs.

## Functions versus equations

An **equation** is a statement that two expressions are equal, and it is either true or false once its variables have values. A function is not a statement at all but an assignment, a machine that returns an output for every input.

The distinction is easiest to see in what each is for. Given the equation $2x + 1 = 7$, the question is which $x$ make it true, and the answer is the single value $x = 3$. Given the function $f(x) = 2x+1$, no question has been asked yet, and the object exists for every $x$ at once.

The two connect through the graph. Solving $f(x) = c$ means finding the inputs whose output is $c$, which is asking where a horizontal line crosses the graph. So an equation picks out a slice of a function, and a function packages the answers to a whole family of equations. When the rule is linear in several variables at once, that family becomes a system of [[linear-equations]].

## Image and preimage

Four words describe the sets involved, and two of them are frequently confused.

- The **domain** is the set of allowed inputs, $A$.
- The **codomain** is the set the outputs are declared to live in, $B$. It is part of the definition and is chosen, not computed.
- The **image**, also called the range, is the set of outputs that actually occur:

  $$
  f(A) = \{f(x) \mid x \in A\} \subseteq B
  $$

- The **preimage** of a subset $S \subseteq B$ is the set of inputs landing in it:

  $$
  f^{-1}(S) = \{x \in A \mid f(x) \in S\} \subseteq A
  $$

![Domain and codomain are chosen when the function is declared; the image is what the arrows actually reach. The gap between promise and truth is $d$, declared as a possible output but never produced.|520](../../../assets/functions/domain-codomain-image.webp)

Three of the four are visible at once there. Domain and codomain are the two sets the function was declared with, and the image is the part of the codomain the arrows actually reach, which here leaves $d$ out.

The codomain and image differ because the codomain is a promise about where outputs live and the image is the truth about where they are. For $f: \mathbb{R} \to \mathbb{R},\ x \mapsto x^2$, the codomain is $\mathbb{R}$ because that is how the function was declared, while the image is only $[0,\infty)$, since no square is negative. Declaring the same rule as $f: \mathbb{R} \to [0,\infty)$ gives a different function in the formal sense, with the same rule and the same values.

The preimage runs backwards from a set of outputs to a set of inputs, and it works for **any** function, whether or not it can be inverted.

![The preimage collects every input landing in $S$, and it exists for any function whatsoever. Nothing reaches $d$, so that part of $S$ contributes nothing, which is how $f^{-1}(S)$ comes out smaller than $S$.|520](../../../assets/functions/preimage.webp)

Reading the same diagram backwards from $S = \{c, d\}$ gives $f^{-1}(S) = \{4\}$. The preimage is smaller than the set it came from, because nothing maps to $d$ at all, and a set with no preimage at all contributes the empty set rather than breaking the operation. For $x \mapsto x^2$, the preimage of $\{4\}$ is $\{-2, 2\}$, the preimage of $\{-1\}$ is $\emptyset$, and neither answer requires $f$ to have an inverse. The notation $f^{-1}$ is doing double duty here, once for this set-to-set operation and once for the inverse function below, and only the second needs $f$ to be bijective.

## Properties of functions

Three properties describe how a function distributes its outputs, and everything about invertibility follows from them.

### Injective

A function is **injective**, or one-to-one, when distinct inputs always give distinct outputs, so no output is reused:

$$
\forall x, y \in A,\ f(x) = f(y) \implies x = y
$$

The contrapositive is the more intuitive reading, and it says the same thing:

$$
\forall x, y \in A,\ x \neq y \implies f(x) \neq f(y)
$$

On the graph this is the **horizontal line test**: no horizontal line meets the graph more than once, since two points at the same height would be two inputs sharing an output. For finite sets it forces $|A| \leq |B|$, since each input consumes an output of its own.

![Injectivity fails at a collision: once two inputs share the output $a$, knowing the output no longer pins down the input, and that is precisely the information an inverse would need.|600](../../../assets/functions/injective.webp)

### Surjective

A function is **surjective**, or onto, when every element of the codomain is hit by at least one input, so the image fills the codomain:

$$
\forall y \in B,\ \exists x \in A,\ f(x) = y
$$

Equivalently $f(A) = B$. On the graph, every horizontal line at a height in $B$ meets it at least once. For finite sets it forces $|A| \geq |B|$, since the inputs have to cover every output.

![Surjectivity is a claim about the codomain being covered: every element of $B$ is hit. On the right one element is missed, so the image falls short of what the function promised.|600](../../../assets/functions/surjective.webp)

Note that surjectivity depends on the declared codomain, not on the rule alone. The rule $x \mapsto x^2$ is not surjective as a map $\mathbb{R} \to \mathbb{R}$ and is surjective as a map $\mathbb{R} \to [0,\infty)$. Any function becomes surjective by shrinking the codomain to the image.

### Bijective

A function is **bijective** when it is both injective and surjective, so every element of the codomain is hit exactly once:

$$
\begin{align*}
\forall x, y \in A,\ f(x) = f(y) &\implies x = y \\
\forall y \in B,\ \exists x \in A,\ f(x) &= y
\end{align*}
$$

The two conditions are "at most once" and "at least once", and together they pair the two sets off perfectly. For finite sets this forces $|A| = |B|$.

![A bijection pairs the two sets off exactly: one arrow out of every input and one arrow into every output, which is the property that makes a function reversible. The right panel fails on both counts at once.|600](../../../assets/functions/bijective.webp)

A bijection is what makes two sets interchangeable, and taking that as the *definition* of having the same size is what allows infinite sets to be compared at all, which is the subject of [[countability]].

## Composition of functions

Two functions chain when the codomain of the first is the domain of the second. Given $g: A \to B$ and $f: B \to C$, the **composition** $f \circ g$ is the function $A \to C$ that applies $g$ and then $f$:

$$
(f \circ g)(x) = f\big(g(x)\big)
$$

The notation reads right to left, which follows from the way $f(g(x))$ is written: the inner function acts first. This is the convention the composition of [[relations]] was matched to.

![$f \circ g$ is g first, then f: each element crosses $B$ in two hops, and the composite underneath records only where it ends up. The middle set is scaffolding the composite no longer mentions.|560](../../../assets/functions/composition.webp)

:::example
Take $g(x) = x + 1$ and $f(x) = x^2$, both from $\mathbb{R}$ to $\mathbb{R}$. Then

$$
(f \circ g)(x) = f(x+1) = (x+1)^2
\qquad\text{while}\qquad
(g \circ f)(x) = g(x^2) = x^2 + 1
$$

At $x = 3$ the first gives $16$ and the second gives $10$, so composition is **not commutative**. Which function acts first genuinely changes the result.
:::

Composition is associative, since $(f \circ g) \circ h$ and $f \circ (g \circ h)$ both send $x$ to $f(g(h(x)))$, and the **identity function** $\mathrm{id}_A(x) = x$ leaves any composition unchanged. A set of functions from a set to itself, under composition, therefore forms a monoid, which is one of the [[algebraic-structures]].

Injectivity and surjectivity survive composition: a composition of injections is injective, a composition of surjections is surjective, and hence a composition of bijections is a bijection.

## Inverse functions

If $f: A \to B$ is bijective, every $y \in B$ comes from exactly one $x \in A$, so sending $y$ back to that $x$ is itself a function. This is the **inverse function** $f^{-1}: B \to A$, characterized by

$$
f^{-1}(y) = x \iff f(x) = y
$$

or equivalently by the two composition identities

$$
f^{-1} \circ f = \mathrm{id}_A
\qquad\qquad
f \circ f^{-1} = \mathrm{id}_B
$$

Bijectivity is exactly what is needed, and each half handles one failure. Without injectivity some $y$ would come from two different inputs, and $f^{-1}(y)$ would be ambiguous. Without surjectivity some $y$ would come from none, and $f^{-1}(y)$ would be undefined. Those are the same two failures that stop a relation from being a function, now applied to the reversed arrows.

![Only a bijection survives being read backwards: because exactly one arrow enters each element of $B$, reversing all of them still gives one output per input, and $f^{-1}$ undoes $f$.|620](../../../assets/functions/inverse.webp)

Since the inverse swaps inputs and outputs, its graph is the graph of $f$ with the coordinates exchanged, which is a reflection in the line $y = x$.

![Inverting a function swaps the roles of input and output, and on the graph that swap is the reflection in $y = x$: every pair $(x, y)$ of $f$ reappears as $(y, x)$ of $f^{-1}$.|400](../../../assets/functions/inverse-graph.webp)

:::example
Invert $f: \mathbb{R} \to \mathbb{R},\ x \mapsto 2x+1$.

Setting $y = 2x+1$ and solving for $x$ gives $x = \tfrac{y-1}{2}$, so

$$
f^{-1}: \mathbb{R} \to \mathbb{R}, \quad y \mapsto \frac{y-1}{2}
$$

Checking one composition confirms it, since $f^{-1}(f(x)) = \tfrac{(2x+1)-1}{2} = x$.

Now try the same with $f(x) = x^2$ on $\mathbb{R}$. Solving $y = x^2$ gives $x = \pm\sqrt{y}$, which is two answers, and negative $y$ gives none. The rule has no inverse as stated, and it acquires one only after the domain is restricted to $[0,\infty)$ and the codomain to $[0,\infty)$, making it bijective. This restriction is what the symbol $\sqrt{\phantom{x}}$ silently assumes.
:::

A function whose domain and codomain carry extra structure, and which preserves that structure, is called a homomorphism, and an invertible one is an isomorphism. The [[linear-transformations]] are the case where the structure is that of a vector space, and the general pattern is on [[algebraic-structures]].
