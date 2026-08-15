---
title: Propositional Logic
type: concept
created: 2026-08-10
updated: 2026-08-10
tags: [math, theory]
status: draft
sources: ["src:bdc8c7b128"]
---

# Propositional Logic

A **statement** is a sentence that is either true or false, but not both. "Zürich is in Switzerland" is a statement. A question is not, because it asserts nothing that could be checked. Propositional logic is the study of how statements combine, and of which combinations are forced to be true by their shape alone rather than by what they happen to be about.

A true value is written $T$ or $1$, a false value $F$ or $0$. The numeric form is the more useful of the two here, because it lets a whole family of statements be tabulated at once.

:::example
- "There are more wheels than doors in the world" is a statement. It is either true or false, even though you may not know which.
- "My name is George" is a statement (true).
- "The sky is green" is a statement (false).
- "What time is it?" is not a statement, because a question makes no claim.
- "This statement is false" is not a statement. If it is false then it is true, and if it is true then it is false, so it has no consistent truth value at all.
:::

## Compound statements

Statements combine into **compound statements** using words such as "and", "or" and "not", exactly as in ordinary language. A statement that cannot be broken down any further is an **atomic statement**, or a simple statement. Atomic statements are the leaves, and everything else is built from them.

:::example
Let $p$ be "Zürich is in Switzerland" (true) and $q$ be "Zürich is the capital of Switzerland" (false, it is Bern). These combine into:

- "Zürich is in Switzerland **and** Zürich is the capital of Switzerland", which is false.
- "Zürich is in Switzerland **or** Zürich is the capital of Switzerland", which is true.
- "Zürich is in Switzerland **and** Zürich is **not** the capital of Switzerland", which is true.
:::

## Logical operators

Rather than words, we use symbols. Each **logical operator**, or connective, is defined by a **truth table**: a row for every assignment of truth values to the inputs, and a column giving the resulting output. Since the table lists every possible case, it defines the operator completely, and no appeal to the meaning of the parts is ever needed. These same operators reappear as the logic gates of a circuit and as the boolean operators of a programming language.

### Conjunction

The **conjunction** $p \land q$ is true only when $p$ **and** $q$ are both true. To remember the symbol, read $\land$ as a capital "A" for "AND".

| $p$ | $q$ | $p \land q$ |
| :-: | :-: | :-: |
| $0$ | $0$ | $0$ |
| $0$ | $1$ | $0$ |
| $1$ | $0$ | $0$ |
| $1$ | $1$ | $1$ |

:::example
- $1 \land 1 = 1$
- $1 \land 0 = 0$
- $(0 \land 1 \land 1) \land 1 = 0$
- $(1 \land 1 \land 1) \land (1 \land 1) = 1$

A pattern shows itself: a conjunction is true only if every input is true, and a single false input drags the whole thing to false. Chaining three inputs makes it explicit.

| $p$ | $q$ | $r$ | $p \land q \land r$ |
| :-: | :-: | :-: | :-: |
| $0$ | $0$ | $0$ | $0$ |
| $0$ | $0$ | $1$ | $0$ |
| $0$ | $1$ | $0$ | $0$ |
| $0$ | $1$ | $1$ | $0$ |
| $1$ | $0$ | $0$ | $0$ |
| $1$ | $0$ | $1$ | $0$ |
| $1$ | $1$ | $0$ | $0$ |
| $1$ | $1$ | $1$ | $1$ |
:::

### Disjunction

The **disjunction** $p \lor q$ is true when at least one of $p$ **or** $q$ is true. If $\land$ is the "A" of "AND", then $\lor$ is the other one.

| $p$ | $q$ | $p \lor q$ |
| :-: | :-: | :-: |
| $0$ | $0$ | $0$ |
| $0$ | $1$ | $1$ |
| $1$ | $0$ | $1$ |
| $1$ | $1$ | $1$ |

Note that the bottom row is $1$. This is the **inclusive** or: "$p$ or $q$" allows both. Everyday speech often means the exclusive one ("soup or salad"), which is a different operator, true only when exactly one input is true.

:::example
- $1 \lor 1 = 1$
- $1 \lor 0 = 1$
- $(0 \lor 1 \lor 1) \lor 1 = 1$
- $(1 \lor 1 \lor 1) \lor (0 \lor 0) = 1$

A disjunction is false only when every input is false, which is the mirror image of the conjunction.

| $p$ | $q$ | $r$ | $p \lor q \lor r$ |
| :-: | :-: | :-: | :-: |
| $0$ | $0$ | $0$ | $0$ |
| $0$ | $0$ | $1$ | $1$ |
| $0$ | $1$ | $0$ | $1$ |
| $0$ | $1$ | $1$ | $1$ |
| $1$ | $0$ | $0$ | $1$ |
| $1$ | $0$ | $1$ | $1$ |
| $1$ | $1$ | $0$ | $1$ |
| $1$ | $1$ | $1$ | $1$ |

Mixing the two operators:

- $(1 \land 1) \lor (1 \land 0) = 1$
- $(1 \land 1) \land (1 \land 0) = 0$
- $(1 \land 0) \lor (0 \land 1) = 0$
:::

### Negation

The **negation** $\lnot p$ is the only unary operator here, taking one input rather than two. It is true when $p$ is false and false when $p$ is true, so it flips its input. Programming languages usually write it as `!`.

| $p$ | $\lnot p$ |
| :-: | :-: |
| $0$ | $1$ |
| $1$ | $0$ |

:::warning
Negation binds tighter than the other operators, so it is applied first, the way exponents are applied before multiplication in arithmetic.

The expression $\lnot 1 \land 0$ parses as $(\lnot 1) \land 0$, which is $0$. Under the opposite precedence it would parse as $\lnot (1 \land 0)$, which is $1$. Use brackets whenever the intended grouping is not the default one.
:::

### Conditional

The **conditional** $p \implies q$, read "if $p$ then $q$", is the connective that proofs are written in. It is true whenever $p$ is false **or** $q$ is true, which is to say it is false in exactly one case:

$$
p \implies q \equiv \lnot p \lor q
$$

| $p$ | $q$ | $p \implies q$ |
| :-: | :-: | :-: |
| $0$ | $0$ | $1$ |
| $0$ | $1$ | $1$ |
| $1$ | $0$ | $0$ |
| $1$ | $1$ | $1$ |

The one false row is the only one worth memorizing: a true premise with a false conclusion. Everything else is true.

Read "If it is raining, then the ground is wet" as $r \implies w$. The claim is a promise about what follows from rain, and nothing more. If $r$ is true then $w$ must be true. If $r$ is false the promise was never tested, so it stands regardless of whether the ground happens to be wet, which is why both rows with $p = 0$ come out true. A conditional with a false premise is called **vacuously true**.

The operator reads left to right, with the premise on the left. Writing it backwards is the same statement:

$$
p \implies q \equiv q \impliedby p
$$

Swapping the two operands is not. The statement $q \implies p$ is the **converse** of $p \implies q$, and it is a genuinely different claim: rain implies wet ground, but wet ground does not imply rain.

$$
p \implies q \not\equiv q \implies p
$$

:::example
The conditional composes with the other operators as any connective does.

| $p$ | $q$ | $r$ | $(p \implies q) \land r$ |
| :-: | :-: | :-: | :-: |
| $0$ | $0$ | $0$ | $0$ |
| $0$ | $0$ | $1$ | $1$ |
| $0$ | $1$ | $0$ | $0$ |
| $0$ | $1$ | $1$ | $1$ |
| $1$ | $0$ | $0$ | $0$ |
| $1$ | $0$ | $1$ | $0$ |
| $1$ | $1$ | $0$ | $0$ |
| $1$ | $1$ | $1$ | $1$ |
:::

### Biconditional

The **biconditional** $p \iff q$, read "$p$ if and only if $q$", is true when $p$ and $q$ have the same truth value, both true or both false.

| $p$ | $q$ | $p \iff q$ |
| :-: | :-: | :-: |
| $0$ | $0$ | $1$ |
| $0$ | $1$ | $0$ |
| $1$ | $0$ | $0$ |
| $1$ | $1$ | $1$ |

The "bi" means two, and the name is accurate: a biconditional is exactly two conditionals, one in each direction.

$$
p \iff q \equiv (p \implies q) \land (q \implies p)
$$

:::proof
Tabulate both sides and compare the final columns.

| $p$ | $q$ | $p \implies q$ | $q \implies p$ | $(p \implies q) \land (q \implies p)$ | $p \iff q$ |
| :-: | :-: | :-: | :-: | :-: | :-: |
| $0$ | $0$ | $1$ | $1$ | $1$ | $1$ |
| $0$ | $1$ | $1$ | $0$ | $0$ | $0$ |
| $1$ | $0$ | $0$ | $1$ | $0$ | $0$ |
| $1$ | $1$ | $1$ | $1$ | $1$ | $1$ |

The two columns agree in every row, so the statements are equivalent. This is what makes an "if and only if" provable in practice: prove the forward direction, then prove the converse, and the two together give the biconditional.
:::

### Logical equivalence

Two statements are **logically equivalent**, written $p \equiv q$, when they have the same truth value under every assignment to their atomic parts. The rewrites above were all of this kind:

$$
\begin{align*}
p \implies q &\equiv \lnot p \lor q \\
p \iff q &\equiv (p \implies q) \land (q \implies p)
\end{align*}
$$

The symbols $\equiv$ and $\iff$ are close enough to be confused, and they sit at different levels. The biconditional $p \iff q$ is itself a statement, built out of $p$ and $q$, whose truth value changes as the inputs change. The equivalence $p \equiv q$ is a claim *about* those two statements, asserting that their columns match in every row. The two are tied together in one direction:

$$
p \equiv q \quad\text{exactly when}\quad p \iff q \text{ is true in every row.}
$$

So $\equiv$ says that the biconditional is a tautology. In practice, use $\iff$ when the "if and only if" is part of the statement being manipulated, and $\equiv$ when you are stating that one expression may be substituted for another.

## Tautologies and contradictions

A **tautology** is a statement that is true under every assignment, no matter what its parts mean. Shakespeare's "to be or not to be" is one, as is "it will rain or it will not rain":

$$
p \lor \lnot p
$$

| $p$ | $\lnot p$ | $p \lor \lnot p$ |
| :-: | :-: | :-: |
| $0$ | $1$ | $1$ |
| $1$ | $0$ | $1$ |

A **contradiction** is the opposite, false under every assignment. "The world is round and the world is not round" is one, because the two halves cannot hold together:

$$
p \land \lnot p
$$

| $p$ | $\lnot p$ | $p \land \lnot p$ |
| :-: | :-: | :-: |
| $0$ | $1$ | $0$ |
| $1$ | $0$ | $0$ |

Everything else, true in some rows and false in others, is a **contingency**. Checking which of the three a statement is takes nothing more than building its table and reading the last column.

:::example
Is $(p \lor q) \lor (\lnot p \land \lnot q)$ a tautology or a contradiction?

| $p$ | $q$ | $\lnot p$ | $\lnot q$ | $p \lor q$ | $\lnot p \land \lnot q$ | $(p \lor q) \lor (\lnot p \land \lnot q)$ |
| :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| $0$ | $0$ | $1$ | $1$ | $0$ | $1$ | $1$ |
| $0$ | $1$ | $1$ | $0$ | $1$ | $0$ | $1$ |
| $1$ | $0$ | $0$ | $1$ | $1$ | $0$ | $1$ |
| $1$ | $1$ | $0$ | $0$ | $1$ | $0$ | $1$ |

The last column is all ones, so it is a tautology. The reason is visible in the two middle columns: $\lnot p \land \lnot q$ covers exactly the row that $p \lor q$ misses.
:::

## Laws of logic

Certain equivalences come up so often that they are named and used as rewrite rules, the way $a(b+c) = ab+ac$ is used in algebra. Every one of them could be verified by building a truth table, but a table only confirms that a law holds. Where the reason is short, it is given instead, because the reason is what makes the law usable without looking it up.

### Commutative and associative laws

Both binary operators are **commutative**, so the order of the operands does not matter:

$$
p \land q \equiv q \land p
\qquad\qquad
p \lor q \equiv q \lor p
$$

No table is needed. The conjunction is true exactly when *both* inputs are true, and "both" makes no reference to which came first. The disjunction is true exactly when *at least one* input is true, and counting how many are true is again order-blind.

The same observation gives the **associative** laws, so the grouping does not matter either:

$$
(p \land q) \land r \equiv p \land (q \land r)
\qquad\qquad
(p \lor q) \lor r \equiv p \lor (q \lor r)
$$

Each side of the first law is true exactly when all three of $p, q, r$ are true, and each side of the second exactly when at least one of them is. Both descriptions treat the three inputs alike, so the brackets do no work. This is what justifies writing $p \land q \land r$ with no brackets at all, as the three-input tables above already did.

:::warning
The conditional is neither commutative nor associative, which is why its brackets are never optional. Commutativity fails because $q \implies p$ is the converse, a different statement. Associativity fails too: take $p = q = 0$ and $r = 0$. Then $(p \implies q) \implies r$ is $1 \implies 0$, which is false, while $p \implies (q \implies r)$ has a false premise and is vacuously true.
:::

### Distributive laws

Each operator distributes over the other:

$$
\begin{align*}
p \land (q \lor r) &\equiv (p \land q) \lor (p \land r) \\
p \lor (q \land r) &\equiv (p \lor q) \land (p \lor r)
\end{align*}
$$

The first reads naturally: "$p$, together with either $q$ or $r$" is the same as "either $p$ with $q$, or $p$ with $r$". It is the exact analogue of $a(b+c) = ab + ac$, with $\land$ playing multiplication and $\lor$ playing addition.

The second law is where the analogy with arithmetic breaks, and in logic's favor. Addition does *not* distribute over multiplication, since $a + bc \neq (a+b)(a+c)$, but $\lor$ does distribute over $\land$. The two operators are on equal footing, and any law stated for one holds for the other with the symbols exchanged. That symmetry is called duality, and it is why these laws always come in pairs.

:::proof
The first law, by table. Eight rows, since there are three inputs.

| $p$ | $q$ | $r$ | $q \lor r$ | $p \land (q \lor r)$ | $p \land q$ | $p \land r$ | $(p \land q) \lor (p \land r)$ |
| :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| $0$ | $0$ | $0$ | $0$ | $0$ | $0$ | $0$ | $0$ |
| $0$ | $0$ | $1$ | $1$ | $0$ | $0$ | $0$ | $0$ |
| $0$ | $1$ | $0$ | $1$ | $0$ | $0$ | $0$ | $0$ |
| $0$ | $1$ | $1$ | $1$ | $0$ | $0$ | $0$ | $0$ |
| $1$ | $0$ | $0$ | $0$ | $0$ | $0$ | $0$ | $0$ |
| $1$ | $0$ | $1$ | $1$ | $1$ | $0$ | $1$ | $1$ |
| $1$ | $1$ | $0$ | $1$ | $1$ | $1$ | $0$ | $1$ |
| $1$ | $1$ | $1$ | $1$ | $1$ | $1$ | $1$ | $1$ |

Columns five and eight agree in every row. The table also shows *why*: the top half is all zeros on both sides, because a false $p$ kills every conjunction it appears in, so the only rows that can distinguish the two sides are the four with $p = 1$, and there both sides reduce to $q \lor r$.

The second law follows from the first by duality, or directly by the same eight-row table with $\land$ and $\lor$ exchanged.
:::

### De Morgan's laws

$$
\begin{align*}
\lnot (p \land q) &\equiv \lnot p \lor \lnot q \\
\lnot (p \lor q) &\equiv \lnot p \land \lnot q
\end{align*}
$$

In words, a negation pushed through a connective flips that connective. To deny that both hold is to claim at least one fails. To deny that either holds is to claim both fail. The rule is worth internalizing in that verbal form, because negating a complicated statement correctly is the first step of most contrapositive and contradiction [[proofs]].

:::proof
The first law, by table:

| $p$ | $q$ | $p \land q$ | $\lnot(p \land q)$ | $\lnot p$ | $\lnot q$ | $\lnot p \lor \lnot q$ |
| :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| $0$ | $0$ | $0$ | $1$ | $1$ | $1$ | $1$ |
| $0$ | $1$ | $0$ | $1$ | $1$ | $0$ | $1$ |
| $1$ | $0$ | $0$ | $1$ | $0$ | $1$ | $1$ |
| $1$ | $1$ | $1$ | $0$ | $0$ | $0$ | $0$ |

Columns four and seven match. The second law follows by substituting $\lnot p$ for $p$ and $\lnot q$ for $q$ in the first, negating both sides, and cancelling the double negations.
:::

The same two laws hold for quantifiers, where they say that "not for all" means "there exists a counterexample", and for sets, where they say that the complement of an intersection is the union of the complements. Those versions are on [[predicate-logic]] and [[sets]].

### The contrapositive law

The **contrapositive** of $p \implies q$ is $\lnot q \implies \lnot p$, and the two are equivalent:

$$
p \implies q \equiv \lnot q \implies \lnot p
$$

The cleanest derivation needs no table at all, only the rewrite $p \implies q \equiv \lnot p \lor q$ applied to the right-hand side:

$$
\lnot q \implies \lnot p \equiv \lnot(\lnot q) \lor \lnot p \equiv q \lor \lnot p \equiv \lnot p \lor q \equiv p \implies q
$$

The steps are double negation, then commutativity of $\lor$. Intuitively, a promise that rain forces wet ground is the same promise as one that dry ground rules out rain, because both forbid exactly one situation: rain with dry ground.

:::warning
The contrapositive is not the converse. The converse $q \implies p$ swaps the two statements and changes the meaning. The contrapositive negates *and* swaps, and preserves it. Confusing the two is the single most common error in elementary reasoning, and it is what makes proof by contraposition, on [[proofs]], valid where an argument from the converse would not be.
:::

### Simplification laws

The remaining named laws all collapse an expression into something shorter. Write $\mathbf{T}$ for any tautology and $\mathbf{F}$ for any contradiction.

The **identity** laws say that combining a statement with the neutral value of an operator changes nothing, since $p \land \mathbf{T}$ needs $p$ to be true and $p \lor \mathbf{F}$ needs $p$ to be true:

$$
p \land \mathbf{T} \equiv p
\qquad\qquad
p \lor \mathbf{F} \equiv p
$$

The **domination** laws are the opposite case, where the constant decides the outcome by itself:

$$
p \lor \mathbf{T} \equiv \mathbf{T}
\qquad\qquad
p \land \mathbf{F} \equiv \mathbf{F}
$$

The **idempotent** laws say that repeating a statement adds nothing, because "$p$ and $p$" and "$p$ or $p$" both just ask whether $p$ holds:

$$
p \land p \equiv p
\qquad\qquad
p \lor p \equiv p
$$

**Double negation** undoes itself, since flipping a two-valued truth value twice returns it:

$$
\lnot \lnot p \equiv p
$$

The **negation** laws are the tautology and contradiction from the previous section, restated as rewrite rules:

$$
p \lor \lnot p \equiv \mathbf{T}
\qquad\qquad
p \land \lnot p \equiv \mathbf{F}
$$

The **absorption** laws are the least obvious of the group, and they say that a nested copy of $p$ swallows whatever it is bracketed with:

$$
p \lor (p \land q) \equiv p
\qquad\qquad
p \land (p \lor q) \equiv p
$$

:::proof
Take the first law and split on $p$, which is quicker than a four-row table.

If $p$ is true, the left side is $1 \lor (\ldots)$, which is true by domination, and the right side is $p$, also true.

If $p$ is false, then $p \land q$ is false as well, so the left side is $0 \lor 0$, which is false, and the right side is $p$, also false.

The two sides agree in both cases, and the value of $q$ never entered the argument, which is exactly the claim. The second law follows by duality.
:::

Chaining these rules is how a compound statement gets simplified without ever drawing a table, which matters once there are enough inputs that a table has too many rows to be practical. With $n$ atomic statements the table has $2^n$ rows, so ten inputs already means over a thousand.

## Logical inference and arguments

Suppose $p \implies q$ is known to be true. On its own this says nothing about whether $p$ or $q$ hold, only that the first cannot hold without the second. Add the knowledge that $p$ is true, and $q$ follows. That step is a **logical inference**, and the whole package is a **logical argument**: a list of **premises** above the line, and a **conclusion** below it, often introduced by $\therefore$ ("therefore").

$$
\begin{array}{c}
p \implies q \\
p \\
\hline
\therefore\, q
\end{array}
$$

An argument is **valid** when the conclusion is true in every assignment that makes all the premises true, which is a claim about shape and not about content. Validity is checked by table: find every row where all premises are $1$, and confirm the conclusion is $1$ there too. A valid argument whose premises happen to be true as well is called **sound**, and only a sound argument tells you anything about the world.

The pattern above is **modus ponens**, the workhorse of the direct proof. Three more appear constantly.

**Modus tollens** runs the implication backwards through the contrapositive. If the consequence failed, the premise cannot have held:

$$
\begin{array}{c}
p \implies q \\
\lnot q \\
\hline
\therefore\, \lnot p
\end{array}
$$

**Disjunctive syllogism**, or the elimination rule, reads a disjunction as a menu of two options and rules one out:

$$
\begin{array}{c}
p \lor q \\
\lnot p \\
\hline
\therefore\, q
\end{array}
$$

**Hypothetical syllogism** chains implications, which is why a proof can be a long sequence of small steps:

$$
\begin{array}{c}
p \implies q \\
q \implies r \\
\hline
\therefore\, p \implies r
\end{array}
$$

:::warning
Two invalid patterns imitate these closely enough that naming them is the best defense.

Affirming the consequent takes $p \implies q$ and $q$, and concludes $p$. It fails on the row $p = 0$, $q = 1$: both premises are true and the conclusion is false. Wet ground does not prove it rained.

Denying the antecedent takes $p \implies q$ and $\lnot p$, and concludes $\lnot q$. It fails on the same row. No rain does not dry the ground.

Both mistakes come from silently replacing the conditional with its converse.
:::

The two-valued algebra of $\{0, 1\}$ under $\land$, $\lor$ and $\lnot$, taking the commutative, associative, distributive, identity, negation and absorption laws above as its axioms, is the smallest example of a Boolean algebra, one of the [[algebraic-structures]]. That is the accurate form of the loose claim that logic "is" boolean algebra: the connectives satisfy the axioms of a particular structure, which is why they obey laws that look so much like the ones arithmetic obeys.
